#!/bin/bash
# ci_watch2.sh RUN_ID KNOWN_FAILURES: waits until the run completes or a job fails beyond
# the known count; prints the failed jobs and the krlib jobs' tally.
RUN=$1; KNOWN=${2:-0}
while :; do
  J=$(for p in 1 2 3; do gh api "repos/lifelib-dev/lifelib-products/actions/runs/$RUN/jobs?per_page=100&page=$p" --jq '.jobs[] | [.name, .status, (.conclusion // "-")] | @tsv' 2>/dev/null; done)
  S=$(gh api "repos/lifelib-dev/lifelib-products/actions/runs/$RUN" --jq '.status + " " + (.conclusion // "-")' 2>/dev/null)
  F=$(echo "$J" | awk -F'\t' '$3=="failure" || $3=="cancelled" || $3=="timed_out"')
  n=$(echo "$F" | grep -c . )
  if [ "$n" -gt "$KNOWN" ] || [[ "$S" == completed* ]]; then
    echo "== $(date -u +%H:%M) run $S; $n failed:"; echo "$F"
    echo "== tally"; echo "$J" | awk -F'\t' '{print $2, $3}' | sort | uniq -c
    exit 0
  fi
  sleep 600
done
