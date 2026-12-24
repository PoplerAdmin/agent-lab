#!/usr/bin/env python3
"""Empirical sanity check of the Worley-theorem candidate set used in cf_search.py:
every coprime (p,q), q <= QB, with |alpha - p/q| < c/q^2 must be of the form
(r p_{j+1} +- s p_j, r q_{j+1} +- s q_j)/common factor with r s < 2c.
Exact arithmetic (alpha^k = N tested via integer comparisons).  Usage: worley_check.py k N c QB"""
import sys
from fractions import Fraction
from math import gcd

k, N, c, QB = int(sys.argv[1]), int(sys.argv[2]), Fraction(sys.argv[3]), int(sys.argv[4])

def less_alpha(x):          # x < alpha  <=>  x^k < N  (x > 0 rational)
    return x ** k < N

def near(p, q):             # |alpha - p/q| < c/q^2 exactly
    lo = Fraction(p, q) - c / q ** 2; hi = Fraction(p, q) + c / q ** 2
    return (lo <= 0 or less_alpha(lo)) and not less_alpha(hi)

# exact continued fraction of alpha by bisection-free method: floor via integer root on scaled values
D = 60
scale = 10 ** D
def iroot(x, k):          # exact floor(x^(1/k)), Newton from above
    y = 1 << ((x.bit_length() + k - 1) // k)
    while True:
        z = ((k - 1) * y + x // y ** (k - 1)) // k
        if z >= y: break
        y = z
    while y ** k > x: y -= 1
    while (y + 1) ** k <= x: y += 1
    return y
lo = iroot(N * scale ** k, k); hi = lo + 1
def cff(a, b):
    out = []
    while b:
        q, r = divmod(a, b); out.append(q); a, b = b, r
    return out
c1, c2 = cff(lo, scale), cff(hi, scale)
L = 0
while c1[L] == c2[L]: L += 1
cf = c1[:L]
P, Q = [1], [0]; pm, qm = 0, 1
for a in cf:
    pn, qn = a * P[-1] + pm, a * Q[-1] + qm
    pm, qm = P[-1], Q[-1]; P.append(pn); Q.append(qn)
assert Q[-1] > QB
cands = set()
lim = int(2 * c) + 2
for j in range(len(P) - 1):
    for r in range(lim):
        for s in range(lim):
            if r * s >= 2 * c or (r, s) == (0, 0): continue
            for sg in (1, -1):
                p = r * P[j + 1] + sg * s * P[j]; q = r * Q[j + 1] + sg * s * Q[j]
                if p > 0 and q > 0:
                    g = gcd(p, q); cands.add((p // g, q // g))
alpha_f = float(N) ** (1.0 / k)
found = 0; missing = []
for q in range(1, QB + 1):
    p0 = round(alpha_f * q)
    for p in range(p0 - int(c) - 2, p0 + int(c) + 3):
        x = abs(alpha_f * q - p) * q
        if x > float(c) * 1.001 + 1e-6:
            continue                      # clearly outside (float error ~1e-10 here)
        if p > 0 and gcd(p, q) == 1 and near(p, q):
            found += 1
            if (p, q) not in cands: missing.append((p, q))
print(f"k={k} N={N} c={c} q<={QB}: {found} fractions with |alpha-p/q|<c/q^2, missing from Worley set: {missing[:10]} (count {len(missing)})")
