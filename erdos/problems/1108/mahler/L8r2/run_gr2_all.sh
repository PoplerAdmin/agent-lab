#!/usr/bin/env bash
# Rank-2 Chabauty + MW sieve for the 12 rank-2 8-digit Mahler patterns (dim Sel^2 = 2 in ../L8/out_l8_scan_*.txt).
# Generators B1, B2 from divsearch.py (independent images in L*/L*^2). Output: out_gr2_<pattern>.txt
# Usage (from the lab root): erdos/problems/1108/mahler/L8r2/run_gr2_all.sh [pattern ...]
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
declare -A F B1 B2
F[10001001]='X^7+X^3+1';             B1[10001001]='X;1';   B2[10001001]='X^2-X-1;-3*X-1'
F[10001011]='X^7+X^3+X+1';           B1[10001011]='X;1';   B2[10001011]='X-1;2'
F[10010001]='X^7+X^4+1';             B1[10010001]='X+1;1'; B2[10010001]='X;1'
F[10101011]='X^7+X^5+X^3+X+1';       B1[10101011]='X;1';   B2[10101011]='X^2+1;1'
F[10110011]='X^7+X^5+X^4+X+1';       B1[10110011]='X;1';   B2[10110011]='X^3-X-1;-X^2-X-1'
F[11001011]='X^7+X^6+X^3+X+1';       B1[11001011]='X;1';   B2[11001011]='X^3-2*X-3;-2*X^2-2*X-1'
F[11001101]='X^7+X^6+X^3+X^2+1';     B1[11001101]='X+1;1'; B2[11001101]='X;1'
F[11010001]='X^7+X^6+X^4+1';         B1[11010001]='X;1';   B2[11010001]='X-1;2'
F[11011111]='X^7+X^6+X^4+X^3+X^2+X+1'; B1[11011111]='X+1;1'; B2[11011111]='X;1'
F[11101001]='X^7+X^6+X^5+X^3+1';     B1[11101001]='X;1';   B2[11101001]='X^2+X+2;3'
F[11110001]='X^7+X^6+X^5+X^4+1';     B1[11110001]='X+1;1'; B2[11110001]='X;1'
F[11111101]='X^7+X^6+X^5+X^4+X^3+X^2+1'; B1[11111101]='X+1;1'; B2[11111101]='X;1'
pats=("$@"); [ ${#pats[@]} -eq 0 ] && pats=(10001011 10001001 10010001 10101011 10110011 11001011 11001101 11010001 11011111 11101001 11110001 11111101)
for pat in "${pats[@]}"; do
  echo "[$(date -Is)] pattern $pat"
  GR2_LMAX=60 GR2_LMAX2=300 timeout 2400 $PY -u "$D/gr2_chabauty.py" "${F[$pat]}" "${B1[$pat]}" "${B2[$pat]}" 13,11,7,5,3,17,19,23 > "$D/out_gr2_$pat.txt" 2>&1
  echo "[$(date -Is)] pattern $pat rc=$? : $(grep '^=>' "$D/out_gr2_$pat.txt" | tail -1)"
done
# negative controls (hidden known points; must print NOT decided)
if [ ${#@} -eq 0 ] || [ "$NEGCTL" = 1 ]; then
  GR2_DROP_X=1 GR2_LMAX=60 GR2_LMAX2=300 timeout 2400 $PY -u "$D/gr2_chabauty.py" "${F[10001011]}" "${B1[10001011]}" "${B2[10001011]}" 13,11,7,5,3,17,19,23 > "$D/out_gr2_negctl_10001011_drop1.txt" 2>&1
  GR2_DROP_X=4 GR2_LMAX=60 GR2_LMAX2=300 timeout 2400 $PY -u "$D/gr2_chabauty.py" "${F[10010001]}" "${B1[10010001]}" "${B2[10010001]}" 13,11,7,5,3,17,19,23 > "$D/out_gr2_negctl_10010001_drop4.txt" 2>&1
  echo "[$(date -Is)] negative controls: $(grep -h '^=>' "$D"/out_gr2_negctl_*.txt | tr '\n' ' ')"
fi
