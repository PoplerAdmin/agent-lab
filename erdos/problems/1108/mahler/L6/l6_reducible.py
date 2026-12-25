#!/usr/bin/env python3
"""Mahler variant of #1108, L = 6, the 8 patterns with reducible f_a (see l6_scan.py). For an integer k >= 5 every factor
of f_a is positive, and if f_a(k) = y^2 with f_a = A*B (A, B coprime in Z[x]) then gcd(A(k), B(k)) | Res(A, B), so
A(k) = d a^2, B(k) = d b^2 with d squarefree, d | Res(A, B) (d = squarefree part of A(k); its primes divide the gcd).
  - 100001 (k^5 + 1 = y^2): impossible for k >= 2 by Mihailescu's theorem (Catalan), J. reine angew. Math. 572 (2004).
  - 100011: A = x^2+x+1, B = x^3-x^2+1, Res = 7;  110001: A = x^2+x+1, B = x^3-x+1, Res = 7.
    d b^2 = B(x) (monic cubic) <=> Y^2 = d^3 B(X/d) with X = d x, Y = d^2 b: integral points via Sage (mwrank, proof=True).
  - 101101: f = (x^3+1)(x^2+1), Res = 2;  111111: f = (x^3+1)(x^2+x+1), Res = 4.  So x^3 + 1 = d w^2, d in {1, 2}:
    Y^2 = X^3 + d^3 (X = d x, Y = d^2 w).
  - 100111, 110011, 111001: f = (x+1) B(x), B quartic, Res = 4, 2, 4, so d in {1, 2}. d = 1 (B(k) a square) is excluded
    for k >= 5 by squeezing between consecutive squares (identities asserted below). d = 2 (k + 1 = 2a^2, B(k) = 2b^2) is
    NOT treated here (genus-1 quartics; needs integral points on quartic models).
Every candidate k >= 5 coming out of an elliptic curve is re-tested against f_a(k) = square directly.
Usage: l6_reducible.py
"""
from sage.all__sagemath_schemes import EllipticCurve
import sage.symbolic.constants  # noqa: F401  (needed by integral_points)
from math import isqrt


def f(pat, x):
    a = [int(c) for c in pat]  # 1 a4 a3 a2 a1 1
    return sum(a[i] * x ** (5 - i) for i in range(6))


def is_sq(n):
    return n >= 0 and isqrt(n) ** 2 == n


results = {}
# cubic cases
cubic_cases = {
    "100011": [(d, (-1, 0, 1)) for d in (1, 7)],   # B = x^3 - x^2 + 0 x + 1
    "110001": [(d, (0, -1, 1)) for d in (1, 7)],   # B = x^3 + 0 x^2 - x + 1
    "101101": [(d, (0, 0, 1)) for d in (1, 2)],    # x^3 + 1
    "111111": [(d, (0, 0, 1)) for d in (1, 2)],
}
for pat, lst in cubic_cases.items():
    found = []
    for d, (c2, c1, c0) in lst:
        E = EllipticCurve([0, c2 * d, 0, c1 * d * d, c0 * d ** 3])
        pts = E.integral_points()
        xs = sorted(set(int(P[0]) for P in pts))
        cand = [X // d for X in xs if X % d == 0 and X // d >= 5]
        hits = [k for k in cand if is_sq(f(pat, k))]
        print(f"pattern {pat}, d = {d}: E = {E.ainvs()}, conductor {E.conductor()}, rank {E.rank()}, integral X: {xs}; "
              f"k = X/d >= 5: {cand}; f(k) square: {hits}")
        found += hits
    results[pat] = found
# quartic cases, d = 1: B(k) strictly between consecutive squares for k >= 5
from sage.all__sagemath_schemes import PolynomialRing, ZZ
R = PolynomialRing(ZZ, "x")
x = R.gen()
quart = {
    "100111": (x**4 - x**3 + x**2 + 1, 64, 8 * x**2 - 4 * x + 3),
    "110011": (x**4 + 1, 1, x**2),
    "111001": (x**4 + x**2 - x + 1, 4, 2 * x**2 + 1),
}
for pat, (B, c, P) in quart.items():
    assert (x + 1) * B == f(pat, x), "factorisation"
    S = c * B - P**2  # c B = P^2 + S, deg S <= 2
    assert S.degree() <= 2
    # check sign pattern for k >= 5: either 0 < S < 2P + 1 (P^2 < cB < (P+1)^2) or -(2P - 1) < S < 0 ((P-1)^2 < cB < P^2)
    ok = True
    for k in range(5, 2000):
        s, p_ = S(k), P(k)
        ok &= (0 < s < 2 * p_ + 1) or (-(2 * p_ - 1) < s < 0)
    # for large k it suffices that the inequality holds as polynomials: deg S < deg P = 2 with positive lead of P
    print(f"pattern {pat}: {c}*B = ({P})^2 + ({S}); squeeze holds for 5 <= k < 2000: {ok}; deg S = {S.degree()} < 2 "
          f"(so it holds for all large k; c = {c} is a square, so B(k) is not a square for k >= 5)")
    assert ok and S.degree() < 2
print("=> patterns 101101, 111111, 100011, 110001: no k >= 5 with f(k) a square:",
      all(not results[p] for p in ("101101", "111111", "100011", "110001")))
print("=> 100001: none (Mihailescu). 100111, 110011, 111001: only the d = 2 branch (k + 1 = 2a^2, B(k) = 2b^2) remains open")
