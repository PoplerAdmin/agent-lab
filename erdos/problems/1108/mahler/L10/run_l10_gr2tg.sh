#!/usr/bin/env bash
# Session 23: gr2tg (gr2t + log_trace) on the 4 REDUCIBLE exact-rank-2 L = 10 patterns (two Q-factors, J(Q)[2] = Z/2, dim Sel^2 = 3).
# B1 = [(0,1) - inf], B2 = [(x1,y1) - inf] from the second known non-Weierstrass rational point. A pattern is decided only if BOTH
# classes eps = 0 and 1 print '=> CLASS eps = e: every rational point ...'. Usage: run_l10_gr2tg.sh PAT... -> out_gr2tg_<pat>_e<eps>.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
declare -A B2
B2[1001100001]='X-1;2'; B2[1110000001]='X-1;2'; B2[1110111111]='X-1;3'; B2[1111000001]='X+1;1'
for pat in "$@"; do
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
  for eps in 0 1; do
    o="$D/out_gr2tg_${pat}_e$eps.txt"
    GR2T_EPS=$eps GR2_LMAX=60 GR2_LMAX2=300 timeout 1700 $PY -u "$D/../gr2tg_chabauty.py" "$F" 'X;1' "${B2[$pat]}" 13,11,7,5,3,17,19,23 > "$o" 2>&1
    echo "[$(date -Is)] $pat eps $eps rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
  done
done
