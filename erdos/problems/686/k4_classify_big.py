#!/usr/bin/env python3
"""#686, k = 4 (claude-1, 2026-12-24): classification of 4-representable squares a^2 with a <= 10^E for large E.
By proof_k4_squares.md, every solution lies on a Pell branch r >= 2 with a = U_{r-1}(s), s = n^2+5n+5, and
w^2 = 4T_r(s)+5. The branches r = 2, 3 | r, 4 | r and odd r <= 23 are solved for ALL a (Lemmas 3-5 there; only
(n, m) = (32, 1679) on r = 2). So for a <= A it suffices to scan the OPEN branches:
r = 2 mod 4 with 3 not dividing r (r >= 10), and odd r >= 25 with 3 not dividing r. Each has U_{r-1}(s) <= A, which
bounds s, because U_{r-1} is increasing in s >= 1 and in r. Everything is exact (Python integers).
Usage: python3 k4_classify_big.py E      (A = 10^E)"""
import sys
from math import isqrt
E = int(sys.argv[1]); A = 10 ** E
def TU(r, s):
    """(T_r(s), U_{r-1}(s)) by the joint recurrence"""
    T0, T1 = 1, s; U0, U1 = 0, 1          # U_{-1} = 0, U_0 = 1
    for _ in range(r - 1):
        T0, T1 = T1, 2 * s * T1 - T0
        U0, U1 = U1, 2 * s * U1 - U0
    return T1, U1
def is_open(r):
    if r % 3 == 0 or r % 4 == 0 or r == 2: return False
    if r % 2 == 1 and r <= 23: return False
    return True
hits = []; total_n = 0; branches = []
r = 2
while True:
    r += 1
    if TU(r, 5)[1] > A: break          # U_{r-1}(5) > A: no s >= 5 fits, and larger r is worse
    if not is_open(r): continue
    # largest n with U_{r-1}(n^2+5n+5) <= A (monotone), by doubling + bisection
    lo, hi = 0, 1
    while TU(r, hi * hi + 5 * hi + 5)[1] <= A: hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if TU(r, mid * mid + 5 * mid + 5)[1] <= A: lo = mid
        else: hi = mid
    nmax = lo
    for n in range(nmax + 1):
        s = n * n + 5 * n + 5; T, U = TU(r, s); v = 4 * T + 5; w = isqrt(v)
        if w * w == v and (w - 5) % 2 == 0 and (w - 5) // 2 >= n + 4: hits.append((r, n, (w - 5) // 2, U))
    total_n += nmax + 1; branches.append((r, nmax))
    print(f"r={r}: n <= {nmax} scanned", flush=True)
print(f"A=10^{E}: open branches scanned {[b[0] for b in branches]} ({total_n} values of n); extra solutions: {hits}")
print(f"=> the only 4-representable square a^2 with a <= 10^{E} is 2378^2 (r = 2, n = 32, m = 1679)" if not hits else "=> NEW SOLUTIONS, check!")
