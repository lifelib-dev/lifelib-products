#!/bin/bash
# heavy.sh [--big] command [args...]
# Runs a memory-heavy command in machine-wide slots: krlib's suite or the conventions module
# with --big (slots 1 and 2 together), any other heavy run (a full grid, a compiled shard, a
# build, an SEC module run of more than 2 GB) in one of three slots, slot 3 first. So at most
# one big run and one other, or three others, share the machine. Big runs and other runs wait
# in two lines, each first come first served, so a big run waiting for its two slots does not
# hold the others back while slot 3 is free. Wrap one test command in each call, not a
# pipeline of several: a slot held through a long sequence keeps everyone behind it waiting.
L=/tmp/claude-0/s/320316467262/scratchpad/locks
mkdir -p "$L"
if [ "$1" = "--big" ]; then
  shift
  exec 7>"$L/bqueue"; flock 7
  exec 8>"$L/slot1"; flock 8
  exec 9>"$L/slot2"; flock 9
  exec 7>&-
else
  exec 7>"$L/nqueue"; flock 7
  got=
  while [ -z "$got" ]; do
    for s in slot3 slot2 slot1; do
      exec 8>"$L/$s"
      if flock -n 8; then got=$s; break; fi
      exec 8>&-
    done
    [ -z "$got" ] && sleep 5
  done
  exec 7>&-
fi
"$@"
