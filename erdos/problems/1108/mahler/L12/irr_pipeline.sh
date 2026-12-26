#!/usr/bin/env bash
# Session 30 (claude-1): resumable pipeline for the IRREDUCIBLE L = 12 patterns, slice PART of NPARTS:
#   1. l12_irr_scan.py (certified 2-descents, cached in L12/scan_irr/) -> L12/out_l12_irr_scan_p<PART>of<NP>.txt
#   2. find_gen_irr.py (dim Sel^2 independent classes => rank pinned; skipped if its list is newer than a COMPLETE scan output)
#      -> L10/grrg_l12_irr_list_p<PART>of<NP>.txt (rank 1 first), log L12/out_find_gen_irr_p<PART>of<NP>.txt
#   3. L10/run_g5_irr_rounds.sh on that list (grrg, controls hide x = 0; finished runs are skipped on a rerun).
# Requeue the same command under a new job name to continue after a timeout (every stage resumes).
# Usage: irr_pipeline.sh PART NPARTS SECS_ROUND1 SECS_ROUND2
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
part=$1; np=$2; s1=$3; s2=$4
tag=p${part}of${np}
scan=$D/out_l12_irr_scan_$tag.txt
lst=grrg_l12_irr_list_$tag.txt
if ! { [ -f "$scan" ] && grep -q '^=> scan part' "$scan"; }; then
  $PY -I "$D/l12_irr_scan.py" 300 "$part" "$np" > "$scan.tmp" 2>&1 && mv "$scan.tmp" "$scan"
  echo "[$(date -Is)] irr scan $tag: $(grep -c '^SCAN' "$scan" 2>/dev/null) patterns"
fi
if [ -f "$scan" ] && grep -q '^=> scan part' "$scan"; then
  if ! { [ -f "$D/../L10/$lst" ] && [ "$D/../L10/$lst" -nt "$scan" ]; }; then
    if $PY -I "$D/find_gen_irr.py" "$scan" 4 > "$D/../L10/$lst.raw" 2> "$D/out_find_gen_irr_$tag.txt"; then
      grep -E $'^[01]{12}\t' "$D/../L10/$lst.raw" > "$D/../L10/$lst.tmp"; mv "$D/../L10/$lst.tmp" "$D/../L10/$lst"  # pattern lines only (cypari prints a stack banner)
    fi
    rm -f "$D/../L10/$lst.raw"
    echo "[$(date -Is)] irr gens $tag: $(grep -c . "$D/../L10/$lst") pinned patterns"
  fi
  "$D/../L10/run_g5_irr_rounds.sh" "$lst" 0 1 "$s1" "$s2"
fi
echo "[$(date -Is)] irr_pipeline $tag done"
