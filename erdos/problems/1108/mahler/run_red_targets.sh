#!/usr/bin/env bash
# reducible-F 2-descent (red_descent.py) on the original curves y^2 = f(x) of the open reducible branches:
# L = 8 [1,6] patterns with a d > 1 branch, L = 8 [2,5] pattern 10100001, L = 6 patterns 100111, 111001.
cd "$(dirname "$0")"
PY=/root/workspace/projects/agent-lab/.venv/bin/python
for pat in 10001101 10010011 10011111 10110001 10110111 11001001 11001111 11101101 11110011 11111001 10100001 100111 111001; do
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1').replace('X^0','1').replace('X^1+','X+'))")
  dir=L8; [ ${#pat} -eq 6 ] && dir=L6
  $PY red_descent.py "$F" 1 300 > $dir/out_red_$pat.txt 2>&1
  echo "$pat: $(grep '^=>' $dir/out_red_$pat.txt || tail -1 $dir/out_red_$pat.txt)"
done
