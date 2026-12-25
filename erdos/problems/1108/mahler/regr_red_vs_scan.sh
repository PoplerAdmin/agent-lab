#!/usr/bin/env bash
# Regression: red_descent.py (odd q via residue quadratic character, torsion unit bnf.tu) vs the session-20 scan
# (L8/l8_scan.py -> erdos/problems/686/cp_descent.py, ideallog at all q) on all irreducible L = 8 patterns in L8/out_l8_scan_p*.txt.
cd "$(dirname "$0")"
PY=/root/workspace/projects/agent-lab/.venv/bin/python
n=0; bad=0
while read -r pat dim; do
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1').replace('X^0','1'))")
  r=$($PY red_descent.py "$F" 1 50 2>&1 | grep '^=>' | sed 's/.*dim Sel^2 = \([0-9]*\),.*/\1/')
  n=$((n+1)); ok=OK; [ "$r" = "$dim" ] || { ok=MISMATCH; bad=$((bad+1)); }
  echo "$pat scan=$dim red_descent=$r $ok"
done < <(grep -h "factor degrees \[7\]; dim Sel" L8/out_l8_scan_p*.txt | awk '{print $2, $9}' | tr -d ':;' | sort -u)
echo "=> $n irreducible patterns compared, mismatches: $bad"
