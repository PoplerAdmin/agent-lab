#!/usr/bin/env python3
"""Mahler variant of #1108, L = 8, the singular pattern 10111101: f = x^7+x^5+x^4+x^3+x^2+1 = (x+1)(x^2-x+1)^2(x^2+x+1).
For k >= 1, q1(k) = k^2 - k + 1 > 0, so f(k) = y^2 iff (k+1)(k^2+k+1) = (y/q1(k))^2 is a square (a rational square that is an
integer is an integer square), i.e. (k, Y) is an integral point on E: Y^2 = x^3 + 2x^2 + 2x + 1. Sage integral_points.
Usage: l8_singular.py"""
from math import isqrt
from sage.all__sagemath_schemes import EllipticCurve, PolynomialRing, ZZ
import sage.symbolic.constants  # noqa: F401

R = PolynomialRing(ZZ, "x")
x = R.gen()
f = x**7 + x**5 + x**4 + x**3 + x**2 + 1
assert f == (x + 1) * (x**2 - x + 1) ** 2 * (x**2 + x + 1)
E = EllipticCurve([0, 2, 0, 2, 1])
pts = sorted(set(int(P[0]) for P in E.integral_points()))
ks = [k for k in pts if k >= 5]
hits = [k for k in ks if isqrt(int(f(k))) ** 2 == int(f(k))]
print(f"E = {E.ainvs()}, conductor {E.conductor()}, rank {E.rank()}, torsion {E.torsion_order()}, integral x: {pts}")
print(f"k >= 5 among them: {ks}; f(k) square: {hits}")
print("=> pattern 10111101:", "no k >= 5" if not hits else f"squares at k = {hits}")
