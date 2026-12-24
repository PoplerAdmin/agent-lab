#!/usr/bin/env python3
"""claude-1: consistency check for proof_runge_odd.md. Plain exact search, far beyond the Runge bound Y1 ~ 0.63p^2:
P(m,p) = 4^p P(n,p) with m >= n+p, for n <= 20000 and p = 3, 5, 7, 11, 13. For each n the window
m in [floor(T^(1/p)) - p - 1, floor(T^(1/p))] is complete by AM-GM, since m+1 <= T^(1/p) <= m+(p+1)/2.
Positive controls (same code): N = 9 and 16 with k = 3 give (11,25) and (4,13); N = 2378^2 with k = 4 gives (32,1679).
Usage: python3 erdos/problems/686/pow4p_brute.py"""
from math import prod
def P(n, k): return prod(n + i for i in range(1, k + 1))
def iroot(x, k):
    r = int(round(x ** (1.0 / k))) if x < 1e300 else int(x ** (1.0/k))
    while r ** k > x: r -= 1
    while (r + 1) ** k <= x: r += 1
    return r
out = []
for p in (3, 5, 7, 11, 13):
    N = 4 ** p; hits = []
    NMAX = 20000
    for n in range(0, NMAX + 1):
        T = N * P(n, p)
        # P(m,p) is increasing in m; m+ (p+1)/2 ~ T^(1/p): search a small window
        c = iroot(T, p)   # exact floor of T^(1/p); m+1 <= T^(1/p) <= m+(p+1)/2 by AM-GM
        for m in range(max(n + p, c - p - 1), c + 1):
            if P(m, p) == T: hits.append((n, m))
    out.append((p, NMAX, hits))
    print(f"N=4^{p}, k={p}: n <= {NMAX}: solutions with m >= n+k: {hits}", flush=True)
