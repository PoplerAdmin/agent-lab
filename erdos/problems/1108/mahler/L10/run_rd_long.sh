#!/usr/bin/env bash
# Session 29 (claude-1): redo, with a long time limit, the branch-curve descents that timed out inside branch_rank0.py (120 s each).
# Reads the 'descent failed / timed out' BR lines of out_branch_rank0_L<L>_d*.txt, reruns red_descent.py (RD_SCALE=4, as branch_rank0)
# with SECS each, and replaces the cache file brc/rd_<hash>.txt ONLY if the new run printed its '=> F = ...' summary (atomic mv).
# branch_rank0.py then reuses the cache on its next run (rerun it to harvest). Usage: run_rd_long.sh SECS [L ...]
D=$(cd "$(dirname "$0")" && pwd); PY=/root/workspace/projects/agent-lab/.venv/bin/python
secs=${1:-1500}; shift; Ls=${*:-10 12}
for L in $Ls; do
  grep -h "descent failed / timed out" $D/out_branch_rank0_L${L}_d*.txt* 2>/dev/null | awk -F' [|] ' '{print $5 "\t" $6}' | sort -u |
  while IFS=$'\t' read -r M rest; do
    M=${M#M = }; fn=$(echo "$rest" | grep -o 'rd_[0-9a-f]*\.txt'); [ -n "$fn" ] || continue
    grep -q '^=> F = ' "$D/brc/$fn" 2>/dev/null && continue
    echo "[$(date -Is)] L=$L descent $M ($fn), limit $secs s"
    t=$D/brc/$fn.long.tmp
    RD_SCALE=4 timeout "$secs" $PY -I $D/../red_descent.py "$M" 1 300 > "$t" 2>&1; rc=$?
    echo "## attempt finished rc=$rc (run_rd_long.sh, limit $secs s)" >> "$t"
    if grep -q '^=> F = ' "$t"; then mv "$t" "$D/brc/$fn"; echo "   -> $(grep '^=> F = ' "$D/brc/$fn" | sed 's/^=> F = [^:]*://' | cut -c1-120)"
    else echo "   -> no result (rc=$rc); cache unchanged"; mv "$t" "$D/brc/$fn.long_failed.txt"; fi
  done
done
echo "[$(date -Is)] run_rd_long done"
