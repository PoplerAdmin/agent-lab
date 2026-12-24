#!/usr/bin/env python3
"""claude-2: independent empirical test of the Worley step of claude-1's erdos/problems/686/cf_search.py.

For alpha = N^(1/k) and c = float(C)*1.25 + 0.05 (cf_search's c), enumerate by a direct scan over q <= QB
EVERY reduced fraction p/q with |alpha - p/q| < c/q^2 (i.e. |q alpha - p| < c/q), and check that it lies in
Worley's candidate set W = {(r p_{j+1} + e s p_j, r q_{j+1} + e s q_j) reduced : j >= -1, r, s >= 0, r s < 2c, e = +-1}.
alpha is represented by an integer interval [A, A+1]/2^PREC (PREC = 400 bits), so every comparison is decided
exactly unless the fraction is within 2^-390 of the boundary; such cases are reported as 'borderline'
(and also checked for membership). The CF of alpha is the common prefix of the CFs of A/2^PREC and (A+1)/2^PREC.
Usage: .venv/bin/python indep_worley_scan.py N KMIN KMAX QB
"""
import os
import sys
from math import gcd, isqrt
from fractions import Fraction
import mpmath

PREC = 400


def c_of(N, k):
    mpmath.mp.dps = 50
    r = [k + 1 - 2 * i for i in range(1, k + 1)]
    S = sum(x * x for x in r) // 2
    alf = mpmath.mpf(N) ** (mpmath.mpf(1) / k)
    C = S * (alf ** 2 - 1) / (k * alf)
    return float(C) * 1.25 + 0.05


def iroot(x, k):
    y = 1 << ((x.bit_length() + k - 1) // k)
    while True:
        z = ((k - 1) * y + x // y ** (k - 1)) // k
        if z >= y:
            break
        y = z
    while y ** k > x:
        y -= 1
    while (y + 1) ** k <= x:
        y += 1
    return y


def cf(num, den):
    out = []
    while den:
        a, r = divmod(num, den); out.append(a); num, den = den, r
    return out


def run(N, k, QB):
    c = c_of(N, k); cq = Fraction(c)
    A = iroot(N << (k * PREC), k)            # A <= alpha 2^PREC < A+1
    assert A ** k <= N << (k * PREC) < (A + 1) ** k
    c1, c2 = cf(A, 1 << PREC), cf(A + 1, 1 << PREC)
    L = 0
    while L < min(len(c1), len(c2)) and c1[L] == c2[L]:
        L += 1
    pq = [(1, 0)]                            # j = -1
    pm, qm = 0, 1
    for a in c1[:L - 1]:
        p, q = a * pq[-1][0] + pm, a * pq[-1][1] + qm
        pm, qm = pq[-1]
        pq.append((p, q))
        if q > QB * 10 ** 6:
            break
    assert pq[-1][1] > QB * 10 ** 6, "not enough trusted partial quotients"
    W = set()
    R = int(2 * c) + 2
    RS = [(r, s) for r in range(R + 1) for s in range(R + 1) if r * s < 2 * cq and (r, s) != (0, 0)]
    if os.environ.get("CONTROL"):                # negative control: convergents only (r s = 0); misses expected
        RS = [(r, s) for (r, s) in RS if r * s == 0]
    for j in range(len(pq) - 1):
        for r, s in RS:
            for e in (1, -1):
                p = r * pq[j + 1][0] + e * s * pq[j][0]; q = r * pq[j + 1][1] + e * s * pq[j][1]
                if q <= 0 or p <= 0 or q > QB:
                    continue
                g = gcd(p, q); W.add((p // g, q // g))
    found = miss = border = 0
    misses = []
    # |q alpha - p| < c/q  <=>  |q alpha 2^PREC - p 2^PREC| q < c 2^PREC
    cnum, cden = cq.numerator, cq.denominator
    for q in range(1, QB + 1):
        lo_p = (q * A) >> PREC                 # floor(q alpha) or one less
        span = int(c / q) + 2
        for p in range(max(1, lo_p - span), lo_p + span + 2):
            # exact interval for D = q alpha 2^PREC - p 2^PREC: [q A - p 2^PREC, q (A+1) - p 2^PREC]
            d_lo = q * A - (p << PREC); d_hi = d_lo + q
            # inside iff |D| q < c 2^PREC
            bound = (cnum << PREC)              # compare |D| q cden < cnum 2^PREC
            in_hi = max(abs(d_lo), abs(d_hi)) * q * cden < bound
            in_lo = (min(abs(d_lo), abs(d_hi)) if d_lo * d_hi > 0 else 0) * q * cden < bound
            if not in_lo:
                continue                        # certainly outside
            if gcd(p, q) != 1:
                continue
            if not in_hi:
                border += 1
            found += 1
            if (p, q) not in W:
                miss += 1; misses.append((p, q))
    print(f"N={N} k={k} c={c:.6f}: reduced p/q with |alpha-p/q| < c/q^2, q <= {QB}: {found} "
          f"(borderline {border}); missing from Worley set: {miss} {misses[:5]}; |W restricted to q<=QB| = {len(W)}",
          flush=True)
    return miss


if __name__ == "__main__":
    N, kmin, kmax, QB = (int(v) for v in sys.argv[1:5])
    tot = sum(run(N, k, QB) for k in range(kmin, kmax + 1))
    print("TOTAL MISSING", tot)
