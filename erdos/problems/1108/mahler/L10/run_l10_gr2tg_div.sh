#!/usr/bin/env bash
# Session 24 (claude-1): gr2tg on the 6 two-factor L = 10 patterns with 1 <= rank <= 2 (dim Sel^2 = 3) for which divsearch2 found
# a degree-2 divisor (L10/out_divsearch2_B40.txt). B1 = [(0,1) - inf], B2 = that divisor; gr2tg itself checks that B1, B2, T
# are independent in J(Q)/2J(Q) (then rank J(Q) = 2 exactly). Decided only if BOTH eps classes print '=> CLASS eps = e: every
# rational point ...'. Usage: run_l10_gr2tg_div.sh PAT... -> out_gr2tg_<pat>_e<eps>.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
declare -A B2
B2[1000111101]='X^2 - X - 1;-5*X - 2'
B2[1010101001]='X^2 + 1;-1'
B2[1011010011]='X^2 + X + 1;-X - 2'
B2[1011101001]='X^2 - X + 1;-1'
B2[1100101101]='X^2 + X + 1;-X + 1'
B2[1111100001]='X^2 - X + 2;-3*X + 3'
for pat in "$@"; do
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
  for eps in 0 1; do
    o="$D/out_gr2tg_${pat}_e$eps.txt"
    GR2T_EPS=$eps GR2_LMAX=60 GR2_LMAX2=300 timeout 1700 $PY -u "$D/../gr2tg_chabauty.py" "$F" 'X;1' "${B2[$pat]}" 13,11,7,5,3,17,19,23 > "$o" 2>&1
    echo "[$(date -Is)] $pat eps $eps rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
  done
done
