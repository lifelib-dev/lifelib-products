#!/bin/bash
# bench_chain.sh <product>:<mdir> ...: runs bench_one.sh on each in turn, under a deadline
# 7,000 s from now, so that no attempt is cut off by the 2-hour limit on background jobs.
# Stops at the first product that does not finish; its valid runs are kept.
SP=/tmp/claude-0/s/320316467262/scratchpad
export BENCH_DEADLINE=$(( $(date +%s) + 7000 ))
for pm in "$@"; do
  P=${pm%%:*}; M=${pm##*:}
  $SP/bin/bench_one.sh $P $M >> $SP/$M/bench/driver.log 2>&1
  rc=$?
  tail -1 $SP/$M/bench/driver.log
  [ $rc = 0 ] || { echo "chain stopped at $P (exit $rc)"; exit $rc; }
done
echo "chain done"
