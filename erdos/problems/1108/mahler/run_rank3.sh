#!/usr/bin/env bash
# For the 15 irreducible L = 8 patterns with dim Sel^2 = 3 (= genus): find 3 classes with independent x - theta images
# (divsearch_red.py, empty base, exact square tests in L) => rank J(Q) = 3 = genus exactly: classical Chabauty-Coleman does not apply.
cd "$(dirname "$0")"
PY=/root/workspace/projects/agent-lab/.venv/bin/python
for pat in 10000011 10010101 10010111 10011101 10100011 10101001 10110101 10111111 11000101 11000111 11010011 11100101 11111011 11101111 11110111; do
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1').replace('X^0','1'))")
  $PY divsearch_red.py "$F" 4 need=3 > L8/out_rank3_$pat.txt 2>&1
  echo "$pat ($F): $(grep '^=>' L8/out_rank3_$pat.txt || echo 'fewer than 3 found')"
done
