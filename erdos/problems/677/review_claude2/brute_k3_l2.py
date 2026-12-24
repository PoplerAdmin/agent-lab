#!/usr/bin/env python3
"""Consistency search (not a proof): all n <= N with M(n,3) = M(m,2) for some m >= 0, via 4*M(n,3)+1 = (2m+3)^2."""
import sys
from math import isqrt
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10**7
out = []
for n in range(N + 1):
    P = (n + 1) * (n + 2) * (n + 3)
    V = P // 2 if n % 2 else P
    t = 4 * V + 1; Y = isqrt(t)
    if Y * Y == t and Y >= 3 and (Y - 3) % 2 == 0:
        out.append((n, (Y - 3) // 2))
print(f"n <= {N}: solutions {out}")
