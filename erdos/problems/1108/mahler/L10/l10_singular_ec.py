#!/usr/bin/env python3
"""L = 10 singular pattern 1101111011 (session 23): f = (x+1)^3 (x^2-x+1) A, A = x^4-x^3+x^2-x+1, so for k >= 5 f(k) is a square iff
r(k) = (k^3+1) A(k) is (h = x+1 nonzero). gcd(k^3+1, A(k)) | Res(x^3+1, A); both factors are positive, so k^3 + 1 = d a^2 with d
squarefree, d | Res: an integral point (X, Y) = (d k, d^2 a) on E_d: Y^2 = X^3 + d^3 (Sage integral_points, proof as in
../L8/l8_reducible.py). Every candidate k = X/d >= 5 is re-tested against f(k) = square."""
from math import isqrt
from sage.all__sagemath_schemes import EllipticCurve, PolynomialRing, ZZ
import sage.symbolic.constants  # noqa: F401
R = PolynomialRing(ZZ, "x"); x = R.gen()
pat = "1101111011"
f = sum(int(c) * x ** (9 - i) for i, c in enumerate(pat))
A = x**4 - x**3 + x**2 - x + 1
assert f == (x + 1)**3 * (x**2 - x + 1) * A
res = (x**3 + 1).resultant(A)
ds = [d for d in ZZ(abs(res)).divisors() if d.is_squarefree()]
print(f"pattern {pat}: f = {f.factor()}; Res(x^3+1, A) = {res}; d in {ds}")
hits = []
for d in ds:
    E = EllipticCurve([0, 0, 0, 0, d**3])
    xs = sorted(set(int(P[0]) for P in E.integral_points()))
    cand = [X // d for X in xs if X % d == 0 and X // d >= 5]
    h = [k for k in cand if isqrt(int(f(k)))**2 == int(f(k))]
    hits += h
    print(f"  d = {d}: E = {E.ainvs()}, rank {E.rank()}, integral X {xs}; k = X/d >= 5: {cand}; f(k) square: {h}")
print(f"=> {pat}: {'EXCLUDED (no k >= 5)' if not hits else 'SOLUTIONS ' + str(hits)}")
