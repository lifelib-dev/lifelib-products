#!/bin/bash
# bench_one.sh <product> <mdir>: C6 for one krlib _SEC model on the main checkout's tree.
# Builds the model once with build_sec_cy.py into <mdir>/bench_build (through heavy.sh's
# slot), then runs tools/bench_sec_cy.py on that build until three runs have every
# engine's run start below a 1-minute load of 2, one bench at a time on the machine, as
# each step's own bench_driver.sh does.  Writes run_<n>.json, run_<n>.md, run_<n>.err and
# valid_<n> into <mdir>/bench/.  Resumes where it stopped: valid runs are kept.
set -u
P=$1; M=$2
SP=/tmp/claude-0/s/320316467262/scratchpad
W=/home/user/lifelib-products
D=$SP/$M/bench
BUILD=$SP/$M/bench_build
mkdir -p "$D"
echo "$(date +%T) $P on $(git -C $W rev-parse --short HEAD)"
if [ ! -f "$D/built_at" ] || [ "$(cat $D/built_at)" != "$(git -C $W rev-parse HEAD)" ]; then
  rm -rf "$BUILD"
  echo "$(date +%T) building into $BUILD"
  (cd $W/lifelib/libraries/krlib && $SP/bin/heavy.sh python build_sec_cy.py $P --out $BUILD) \
      > "$D/build.log" 2>&1 || { echo "the build failed: $D/build.log"; exit 1; }
  git -C $W rev-parse HEAD > "$D/built_at"
fi
valid=$(ls $D/valid_* 2>/dev/null | wc -l)
attempt=$(ls $D/run_*.json 2>/dev/null | wc -l)
while [ "$valid" -lt 3 ]; do
  until awk '{exit !($1 < 2.0)}' /proc/loadavg && ! pgrep -f "tools/bench_sec_cy.py" > /dev/null; do
    sleep 15
  done
  # BENCH_DEADLINE (epoch seconds): start no attempt that would not end before it.  An
  # attempt is taken to last as long as this product's last one, plus a sixth; the
  # first attempt of a product is given 45 minutes.
  if [ -n "${BENCH_DEADLINE:-}" ]; then
    need=$(( ${last_secs:-2700} * 7 / 6 + 60 ))
    if [ $(( $(date +%s) + need )) -gt "$BENCH_DEADLINE" ]; then
      echo "$(date +%T) stopping before the deadline: the next attempt needs about $need s"
      exit 3
    fi
  fi
  attempt=$((attempt + 1))
  echo "$(date +%T) attempt $attempt starts at load $(cut -d' ' -f1-3 /proc/loadavg)"
  t0=$(date +%s)
  (cd $W && python tools/bench_sec_cy.py krlib/$P --build $BUILD \
      --json $D/run_$attempt.json > $D/run_$attempt.md 2> $D/run_$attempt.err)
  rc=$?
  last_secs=$(( $(date +%s) - t0 ))
  max=$(python -c "import json; d=json.load(open('$D/run_$attempt.json')); print(max(r['load'] for runs in d.values() for r in runs))" 2>/dev/null)
  echo "$(date +%T) attempt $attempt exit $rc, the highest start load $max"
  if [ "$rc" = "0" ] && python -c "import sys; sys.exit(0 if float('$max') < 2.0 else 1)"; then
    valid=$((valid + 1)); touch $D/valid_$attempt
    echo "  valid ($valid of 3)"
  fi
done
echo "$(date +%T) done: three valid runs of $P"
