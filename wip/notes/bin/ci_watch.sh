#!/bin/bash
# ci_watch.sh RUN_ID: waits until the run completes or a krlib job fails; prints the krlib jobs.
RUN=$1
seen_fail=""
while :; do
  J=$(gh api "repos/lifelib-dev/lifelib-products/actions/runs/$RUN/jobs?per_page=100&page=1" --jq '.jobs[] | [.name, .status, (.conclusion // "-")] | @tsv' 2>/dev/null
      gh api "repos/lifelib-dev/lifelib-products/actions/runs/$RUN/jobs?per_page=100&page=2" --jq '.jobs[] | [.name, .status, (.conclusion // "-")] | @tsv' 2>/dev/null
      gh api "repos/lifelib-dev/lifelib-products/actions/runs/$RUN/jobs?per_page=100&page=3" --jq '.jobs[] | [.name, .status, (.conclusion // "-")] | @tsv' 2>/dev/null)
  S=$(gh api "repos/lifelib-dev/lifelib-products/actions/runs/$RUN" --jq '.status + " " + (.conclusion // "-")' 2>/dev/null)
  F=$(echo "$J" | awk -F'\t' '$3=="failure" || $3=="cancelled" || $3=="timed_out"' )
  if [ -n "$F" ] && [ "$F" != "$seen_fail" ]; then
    echo "== $(date -u +%H:%M) run $S; failed or cancelled jobs:"; echo "$F"; seen_fail="$F"; exit 0
  fi
  case "$S" in completed*) echo "== $(date -u +%H:%M) run $S"; echo "$J" | grep -i 'krlib\|Test Python' ; exit 0;; esac
  sleep 600
done
