#!/usr/bin/env bash
# Session 23: retry (current gr1g with F_(p^f) x-coordinates, default LMAX 110, 1700 s cap) for L = 10 patterns that timed out.
# Usage: run_l10_gr1g_retry.sh PAT... -> out_gr1g_<pattern>.txt (the earlier timed-out output is kept as out_gr1g_<pattern>_old.txt)
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
for pat in "$@"; do
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
  [ -f "$D/out_gr1g_$pat.txt" ] && mv "$D/out_gr1g_$pat.txt" "$D/out_gr1g_${pat}_old.txt"
  timeout 1700 $PY -u "$D/../gr1g_chabauty.py" "$F" 3,5,7,11,13,17,19 > "$D/out_gr1g_$pat.txt" 2>&1
  echo "[$(date -Is)] $pat rc=$?: $(grep '^=>' "$D/out_gr1g_$pat.txt" | tail -1 | cut -c1-120)"
done
