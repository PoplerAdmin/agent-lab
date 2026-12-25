#!/usr/bin/env bash
# Session 24 (claude-1): gr1t2g_chabauty.py (rank 1, J(Q)[2] = (Z/2)^2, three Q-factors) on the [1, 4, 4] L = 10 pattern
# 1110111101 (scan: dim Sel^2 = 3), plus negative controls hiding the known points (each must end '=> NOT decided').
# Usage: run_l10_gr1t2g.sh [pos|neg|all]  -> L10/out_gr1t2g_1110111101.txt, L10/out_negctl_gr1t2g_1110111101_drop<x>.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
F='X^9+X^8+X^7+X^5+X^4+X^3+X^2+1'
mode=${1:-all}
if [ "$mode" != neg ]; then
  GR1G_LMAX=40 timeout 1200 $PY -u "$D/../gr1t2g_chabauty.py" "$F" 3,5,7,11,13 > "$D/out_gr1t2g_1110111101.txt" 2>&1
  echo "[$(date -Is)] pos rc=$?: $(grep '^=>' "$D/out_gr1t2g_1110111101.txt" | tail -1)"
fi
if [ "$mode" != pos ]; then
  for d in 0 -1 0,-1; do
    tag=${d//,/_}
    GR1T_DROP_X=$d GR1G_LMAX=40 timeout 1000 $PY -u "$D/../gr1t2g_chabauty.py" "$F" 3,5,7,11,13 > "$D/out_negctl_gr1t2g_1110111101_drop$tag.txt" 2>&1
    echo "[$(date -Is)] negctl drop $d rc=$?: $(grep '^=>' "$D/out_negctl_gr1t2g_1110111101_drop$tag.txt" | tail -1)"
  done
fi
