#!/usr/bin/env python3
"""claude-1: independent exact check of h(k) for given k (Erdős #942 / A119242), written separately from pw942.c.
Lists every powerful m with k^2 < m < (k+1)^2 as m = x^2 y^3 (y squarefree >= 2), using only integer arithmetic:
for each squarefree y <= (k+1)^(2/3), the only candidate is x = smallest integer with x^2 y^3 > k^2, and it counts
iff x^2 y^3 < (k+1)^2. Squarefreeness of y is checked by trial division of y by d^2. Every m = x^2 y^3 is powerful by
construction; the representation with y squarefree is unique, and the script asserts that the listed m are distinct
and strictly inside (k^2, (k+1)^2). (Docstring corrected in session 11: an earlier version wrongly claimed an extra
factoring re-check; the code never did one, and none is needed.)
Usage: python3 -I verify_hit942.py k [k ...]"""
import sys
from math import isqrt
def squarefree(y):
    d = 2
    while d * d <= y:
        if y % (d * d) == 0: return False
        d += 1
    return True
def h(k):
    lo, hi = k * k, (k + 1) * (k + 1)
    out = []
    y = 2
    while y ** 3 < hi:
        y3 = y ** 3
        x = isqrt(lo // y3)
        while x * x * y3 <= lo: x += 1
        if x * x * y3 < hi and squarefree(y):
            out.append((x, y, x * x * y3))
        y += 1
    return out
for a in sys.argv[1:]:
    k = int(a); L = h(k)
    assert all(k * k < m < (k + 1) ** 2 for _, _, m in L) and len({m for _, _, m in L}) == len(L)
    print(f'k={k}: h={len(L)} (strictly between k^2 and (k+1)^2; Erdős h = {len(L)+1})')
    for x, y, m in L: print(f'   m = {x}^2 * {y}^3 = {m}')
