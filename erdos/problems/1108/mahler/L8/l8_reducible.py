#!/usr/bin/env python3
"""Mahler variant of #1108, L = 8: the reducible patterns whose factorisation contains a sub-product of degree 3
(factor degrees [3,4], [1,2,4], [2,2,3]; see l8_scan.py). Same argument as ../L6/l6_reducible.py:
For an integer k >= 5 with f_a(k) = y^2 and f_a = A*B, A, B coprime in Z[x], every factor is positive at k (Cauchy
bound: roots of f have |r| <= 2), and gcd(A(k), B(k)) | Res(A, B). So A(k) = d a^2 with d squarefree, d > 0, every prime of d dividing
Res(A, B). With A monic cubic x^3 + c2 x^2 + c1 x + c0: d a^2 = A(x) <=> Y^2 = X^3 + c2 d X^2 + c1 d^2 X + c0 d^3 with
X = d x, Y = d^2 a, an integral point. Integral points via Sage (passagemath; mwrank basis, integral_points with
proof=True as in ../../../677/sage_intpts.py). Every candidate k = X/d >= 5 is re-tested against f_a(k) = square directly.
Usage: l8_reducible.py [pattern ...]
"""
import itertools
import sys
from math import isqrt
from sage.all__sagemath_schemes import EllipticCurve, PolynomialRing, ZZ
import sage.symbolic.constants  # noqa: F401  (needed by integral_points)

R = PolynomialRing(ZZ, "x")
x = R.gen()


def fpat(pat):
    return sum(int(c) * x ** (len(pat) - 1 - i) for i, c in enumerate(pat))


def is_sq(n):
    return n >= 0 and isqrt(n) ** 2 == n


def squarefree_divisors(n):
    ps = [p for p, e in ZZ(abs(n)).factor()]
    out = []
    for r in range(len(ps) + 1):
        for sub in itertools.combinations(ps, r):
            d = 1
            for p in sub:
                d *= p
            out.append(d)
    return sorted(out)


pats = sys.argv[1:] or ["".join("1" + "".join(map(str, a)) + "1") for a in itertools.product([0, 1], repeat=6)]
summary = {}
for pat in pats:
    f = fpat(pat)
    fac = [(g, e) for g, e in f.factor()]
    if any(e > 1 for g, e in fac) or len(fac) == 1:
        continue
    gs = [g for g, e in fac]
    A = None
    for r in range(1, len(gs) + 1):
        for sub in itertools.combinations(range(len(gs)), r):
            cand = R.prod(gs[i] for i in sub)
            if cand.degree() == 3:
                A = cand
                break
        if A is not None:
            break
    if A is None:
        continue
    B = f // A
    assert A * B == f and A.is_monic() and B.is_monic()
    res = A.resultant(B)
    assert res != 0
    # Cauchy: every complex root of the monic 0/1 polynomial f has |r| <= 1 + max|coef| = 2, so every (monic) factor
    # of f is positive at every integer k >= 3; in particular A(k) > 0 and d > 0 for k >= 5.
    assert max(abs(c) for c in f.list()) == 1
    c0, c1, c2 = A[0], A[1], A[2]
    found = []
    lines = []
    for d in squarefree_divisors(res):
        E = EllipticCurve([0, c2 * d, 0, c1 * d * d, c0 * d ** 3])
        pts = E.integral_points()
        xs = sorted(set(int(P[0]) for P in pts))
        cand = [X // d for X in xs if X % d == 0 and X // d >= 5]
        hits = [k for k in cand if is_sq(int(f(k)))]
        lines.append(f"  d = {d}: E = {E.ainvs()}, conductor {E.conductor()}, rank {E.rank()}, integral X: {xs}; k = X/d >= 5: {cand}; "
                     f"f(k) square: {hits}")
        found += hits
    print(f"pattern {pat}: f = {f.factor()}; A = {A}, B = {B}, Res(A, B) = {res}")
    print("\n".join(lines), flush=True)
    summary[pat] = found
print(f"=> patterns treated: {sorted(summary)}; with a square f(k), k >= 5: {[p for p in summary if summary[p]]}")
