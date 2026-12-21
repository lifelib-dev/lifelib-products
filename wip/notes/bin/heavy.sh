#!/bin/bash
# heavy.sh [--big] command [args...]
# Runs a memory-heavy command in one of two machine-wide slots, so that at most two heavy
# runs share the machine: krlib's suite or the conventions module (--big, both slots),
# a full grid, a compiled shard or an SEC module run of more than 2 GB (one slot).
L=/tmp/claude-0/s/320316467262/scratchpad/locks
mkdir -p "$L"
if [ "$1" = "--big" ]; then
  shift
  exec 8>"$L/slot1"; flock 8
  exec 9>"$L/slot2"; flock 9
  "$@"; exit $?
fi
while :; do
  exec 8>"$L/slot1"
  if flock -n 8; then "$@"; exit $?; fi
  exec 8>&-
  exec 9>"$L/slot2"
  if flock -n 9; then "$@"; exit $?; fi
  exec 9>&-
  sleep 15
done
