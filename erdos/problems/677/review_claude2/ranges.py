#!/usr/bin/env python3
"""Independent range generator (claude-2 review of proof_lgtk.md). For k>=2 and l>k, a solution of
M(n,k)=M(m,l) with m>=n+k, n>=0 needs (A') m^(l-k) k! < L(k) (l-1)!, (C) m >= l+1, and m >= k.
Prints l:mmin:mmax for every l with a nonempty range (exact integers). Usage: ranges.py K"""
import sys
from math import factorial, gcd
k = int(sys.argv[1])
L = 1
for i in range(1, k + 1):
    L = L * i // gcd(L, i)
out = []
l = k + 1
while True:
    rhs = L * factorial(l - 1)
    if (l + 1) ** (l - k) * factorial(k) >= rhs:   # (l+1) is the least admissible m; f(l) decreasing => stop
        break
    # largest m with m^(l-k) * k! < rhs
    lo, hi = l + 1, l + 1
    while hi ** (l - k) * factorial(k) < rhs:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid ** (l - k) * factorial(k) < rhs: lo = mid
        else: hi = mid
    mmin = max(l + 1, k)
    if lo >= mmin:
        out.append(f"{l}:{mmin}:{lo}")
    l += 1
print(" ".join(out))
