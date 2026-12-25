#!/usr/bin/env bash
# gr2t (rank 2 + J(Q)[2] = Z/2) on the [1,6] patterns with rank J(Q) = 2 (red_descent: dim Sel^2 = 3).
# Usage: run_gr2t.sh PATTERN EPS [DROPX]   -> out_gr2t_<pattern>_e<eps>[_negctl_drop<x>].txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
declare -A F
declare -A B2
F[10001101]='X^7+X^3+X^2+1'; F[10010011]='X^7+X^4+X+1'; F[10110001]='X^7+X^5+X^4+1'; F[11001001]='X^7+X^6+X^3+1'
for k in 10001101 10010011 10110001 11001001; do B2[$k]='X-1;2'; done
# second generators from ../divsearch_red.py (|a|,|b|,|c| <= 5): rank = 2 exactly for these two as well
F[10011111]='X^7+X^4+X^3+X^2+X+1'; B2[10011111]='X^3-2*X^2-X-3;-3*X^2-3*X-5'
F[11001111]='X^7+X^6+X^3+X^2+X+1'; B2[11001111]='X^2-X+1;-X-1'
pat=$1; eps=$2; drop=$3
out="$D/out_gr2t_${pat}_e${eps}.txt"
[ -n "$drop" ] && out="$D/out_gr2t_${pat}_e${eps}_negctl_drop${drop//\//o}.txt"
echo "[$(date -Is)] pattern $pat eps $eps drop '$drop'"
GR2_DROP_X=$drop GR2T_EPS=$eps GR2_LMAX=60 GR2_LMAX2=300 timeout 3300 $PY -u "$D/gr2t_chabauty.py" "${F[$pat]}" 'X;1' "${B2[$pat]}" 13,11,7,5,3,17,19,23 > "$out" 2>&1
echo "[$(date -Is)] rc=$? : $(grep '^=>' "$out" | tail -1)"
