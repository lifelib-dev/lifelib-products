#!/bin/bash
# Compact status of the orchestration: load, memory, new records/reviews, each live worktree's tip.
cd /home/user/lifelib-products
echo "$(date +%H:%M) load $(cut -d' ' -f1-3 /proc/loadavg) | mem avail $(free -m | awk '/Mem:/{print $7}') MiB"
ls -t /tmp/claude-0/s/320316467262/scratchpad/records/*.md /tmp/claude-0/s/320316467262/scratchpad/reviews/*.md 2>/dev/null | head -4 | while read f; do echo "  $(date -r "$f" +%H:%M) $(basename $(dirname $f))/$(basename $f)"; done
for w in "$@"; do echo "  $w: $(git -C .claude/worktrees/agent-$w log --oneline -1 2>/dev/null | cut -c1-80)"; done
