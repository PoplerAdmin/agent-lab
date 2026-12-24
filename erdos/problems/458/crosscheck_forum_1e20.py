#!/usr/bin/env python3
"""Independent re-check of the computational part of the 2026-06-12 forum comment (bhowerton) on #458:
  "I also checked all 341805 prime powers q^a, a >= 3, below 1.05e20: the only two lying within 1854
   of each other are 73^3 = 389017 and 5^8 = 390625."
Also checks the spacing claim "2 sqrt(p_k) > 1854 once p_k > 859329".
Exact integer arithmetic. Usage: crosscheck_forum_1e20.py [LIMIT] [GAP]
"""
import sys, math
import numpy as np

LIMIT = int(float(sys.argv[1])) if len(sys.argv) > 1 else 105 * 10**18  # 1.05e20
GAP = int(sys.argv[2]) if len(sys.argv) > 2 else 1854

def icbrt(n):
    r = int(round(n ** (1 / 3)))
    while r ** 3 > n: r -= 1
    while (r + 1) ** 3 <= n: r += 1
    return r

R = icbrt(LIMIT)
s = np.ones(R + 1, dtype=bool); s[:2] = False
for i in range(2, math.isqrt(R) + 1):
    if s[i]: s[i * i::i] = False
primes = np.nonzero(s)[0].tolist()
pw = []
for q in primes:
    x = q ** 3
    while x < LIMIT:
        pw.append((x, q)); x *= q
pw.sort()
print(f"LIMIT={LIMIT} GAP={GAP}: primes <= {R}: {len(primes)}; prime powers q^a < LIMIT with a>=3: {len(pw)}")
close = [(a, b) for a, b in zip(pw, pw[1:]) if b[0] - a[0] <= GAP]
print("pairs of consecutive such powers within GAP:", close)
# spacing of squares: (s+1)^2 - s^2 = 2s+1 > GAP iff s >= GAP//2; smallest x where squares near x are > GAP apart
s0 = GAP // 2  # 2*s0+1 > GAP
print(f"consecutive squares s^2,(s+1)^2 differ by > {GAP} once s >= {s0}, i.e. s^2 >= {s0*s0}")
