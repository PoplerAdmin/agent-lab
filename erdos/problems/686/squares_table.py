#!/usr/bin/env python3
"""Which squares N = a^2 are k-representable (P(m,k) = N P(n,k), m >= n+k), 2 <= k <= KMAX?
k = 2: exact and complete. (2m+3)^2 - a^2 (2n+3)^2 = 1 - a^2, so (X - aY)(X + aY) = 1 - a^2 with
       X = 2m+3, Y = 2n+3: finitely many factorisations, all enumerated.
k >= 3: cf_search.search (complete up to height 2n+k+1 <= 10^H, H printed); 'rat' = N^(1/k)
        rational, method not applicable (not searched).
Every reported solution is re-verified by direct multiplication.
Usage: squares_table.py AMIN AMAX KMAX D"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cf_search import search, iroot
from math import prod

def P(n, k): return prod(range(n + 1, n + k + 1))

def k2(a):
    c = a * a - 1; sols = []
    # (X - aY)(X + aY) = -c, X, Y odd positive, X > aY possible? X^2 = a^2 Y^2 - c < a^2 Y^2, so d1 = X - aY < 0 < d2 = X + aY
    for d in range(1, c + 1):
        if c % d: continue
        e = c // d                       # aY - X = d, X + aY = e
        if (d + e) % (2 * a): continue
        Y = (d + e) // (2 * a); X = e - a * Y
        if X > 0 and X % 2 and Y % 2:
            m, n = (X - 3) // 2, (Y - 3) // 2
            if n >= 0 and m >= n + 2 and P(m, 2) == a * a * P(n, 2):
                sols.append((m, n))
    return sorted(set(sols))

AMIN, AMAX, KMAX, D = map(int, sys.argv[1:5])
for a in range(AMIN, AMAX + 1):
    N = a * a; row = []
    s2 = k2(a)
    row.append(f"k2:{s2 if s2 else '-'}")
    for k in range(3, KMAX + 1):
        if iroot(N, k) ** k == N:
            row.append(f"k{k}:rat"); continue          # N^(1/k) rational: method n/a
        sols, H = search(k, N, 1, D, 2000, out=lambda *x, **y: None)
        for (m, n) in sols:
            assert P(m, k) == N * P(n, k) and m >= n + k
        row.append(f"k{k}:{sols if sols else '-'}")
    print(f"a={a} N={N} (k>=3 complete to height 10^{H}) " + " ".join(row), flush=True)
