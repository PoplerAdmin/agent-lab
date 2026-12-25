#!/usr/bin/env bash
# L = 8 reducible patterns with factor degrees [2,5]: f = q r, Res(q, r) = 13, so r(k) = d b^2, d in {1, 13}, i.e. a rational
# point (X, Y) = (d k, d^3 b) on the genus-2 curve Y^2 = d^5 r(X/d). For each: certified 2-descent (cp_descent.py poly) and,
# if dim Sel^2 = 1, rank-1 Chabauty + sieve (gr1_chabauty.py). Outputs out_25_<pattern>_d<d>_{desc,gr1}.txt.
# Usage (from the lab root): erdos/problems/1108/mahler/L8/run_l8_25.sh
D=erdos/problems/1108/mahler/L8; PY=.venv/bin/python
while read pat d F; do
  o=$D/out_25_${pat}_d${d}
  timeout 1500 $PY erdos/problems/686/cp_descent.py poly "$F" 1 > ${o}_desc.txt 2>&1
  sel=$(grep '^=>' ${o}_desc.txt | sed 's/.*dim Sel^2 = \([0-9]*\).*/\1/')
  echo "[$(date -Is)] $pat d=$d F=$F: $(grep '^=>' ${o}_desc.txt)"
  if [ "$sel" = "1" ]; then
    timeout 1500 $PY -u erdos/problems/1108/mahler/gr1_chabauty.py "$F" > ${o}_gr1.txt 2>&1
    echo "[$(date -Is)]   gr1: $(grep '^=>' ${o}_gr1.txt)"
  fi
done <<'LIST'
10100001 1 X^5-X^4+X^3-X+1
10100001 13 X^5-13*X^4+169*X^3-28561*X+371293
11101011 1 X^5+X^4-X^2+X+1
11101011 13 X^5+13*X^4-2197*X^2+28561*X+371293
10000101 1 X^5-X^4+X^2-X+1
10000101 13 X^5-13*X^4+2197*X^2-28561*X+371293
11010111 1 X^5+X^4-X^3+X+1
11010111 13 X^5+13*X^4-169*X^3+28561*X+371293
LIST
