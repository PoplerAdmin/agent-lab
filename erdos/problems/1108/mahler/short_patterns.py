#!/usr/bin/env python3
"""Mahler's question: ALL primitive squares N (digits 0/1 in base k, last digit 1, N > 1) with at most 5 base-k
digits, for EVERY base k >= 2.  claude-1, 2026-12-25.  Run: .venv/bin/python erdos/problems/1108/mahler/short_patterns.py

Patterns (digits from the top, leading 1, last digit 1):
  2 digits '11'    : N = k + 1: square iff k = y^2 - 1 (the trivial infinite family; excluded from Mahler's count).
  3 digits '1a1'   : k^2 < k^2 + a k + 1 < (k+1)^2 for k >= 2: never a square.
  4 digits '1ba1'  : y^2 = k^3 + b k^2 + a k + 1, an elliptic curve in Weierstrass form for each (a, b) in {0,1}^2.
                     All integral points by Sage's integral_points (mwrank generators with proof=True).
  5 digits '1cba1' : y^2 = f(k) = k^4 + c k^3 + b k^2 + a k + 1. Runge: with Q = 8k^2 + 4ck + (4b - c^2) (integer)
                     we have 64 f = Q^2 + L(k), L linear with integer coefficients and L != 0 identically. If
                     -2Q + 1 < L < 2Q + 1 and L != 0, then (Q-1)^2 < 64 f < (Q+1)^2 and 64 f != Q^2, so 64 f (hence f)
                     is not a square.  We compute an explicit k0 beyond which the inequality holds and check
                     2 <= k < k0 exhaustively with exact integer square roots.
"""
import math
from fractions import Fraction as Fr

out = []
# ---------- 5 digits: Runge ----------
for c in (0, 1):
    for b in (0, 1):
        for a in (0, 1):
            beta = Fr(b, 2) - Fr(c * c, 8)
            # 64 f - Q^2 with Q = 8k^2 + 4ck + 8 beta
            assert (8 * beta).denominator == 1
            L1 = 64 * (a - c * beta)          # coefficient of k
            L0 = 64 * (1 - beta * beta)       # constant
            assert L1.denominator == 1 and L0.denominator == 1
            L1, L0 = int(L1), int(L0)
            assert (L1, L0) != (0, 0)
            # symbolic identity check: 64 f(k) == Q(k)^2 + L1 k + L0 for several k (polynomials of degree 4)
            for k in range(-3, 4):
                Q = 8 * k * k + 4 * c * k + int(8 * beta)
                assert 64 * (k**4 + c * k**3 + b * k * k + a * k + 1) == Q * Q + L1 * k + L0
            # sufficient: 16k^2 - |L1| k - (|L0| + 1 + 16|beta| + 8c k?)... use 2Q - 1 >= 16k^2 + 8ck + 16beta - 1
            # >= 16 k^2 - 1 - 16|beta| (k >= 0). Need 16k^2 - |L1|k - |L0| - 1 - 16|beta| > 0.
            C = abs(L0) + 1 + 16 * abs(beta)
            k0 = 2
            while not (16 * k0 * k0 - abs(L1) * k0 - C > 0):
                k0 += 1
            # monotone for k >= k0 since derivative 32k - |L1| > 0 there (checked):
            assert 32 * k0 - abs(L1) > 0
            sols = []
            for k in range(2, max(k0, 2) + 1000):   # check well beyond k0 for safety
                f = k**4 + c * k**3 + b * k * k + a * k + 1
                s = math.isqrt(f)
                if s * s == f:
                    sols.append((k, s))
            # also assert the Runge inequality really holds on [k0, k0+1000)
            for k in range(k0, k0 + 1000):
                Q = 8 * k * k + 4 * c * k + int(8 * beta)
                L = L1 * k + L0
                assert -2 * Q + 1 < L < 2 * Q + 1 and L != 0
            print(f"5-digit pattern 1{c}{b}{a}1: 64f = Q^2 + ({L1})k + ({L0}); Runge for k >= {k0}; "
                  f"solutions k>=2: {sols}")
            out += [(k, s, (1, c, b, a, 1)) for k, s in sols]

# ---------- 4 digits: elliptic curves ----------
from sage.all__sagemath_schemes import EllipticCurve
import sage.symbolic.constants  # noqa: F401
for b in (0, 1):
    for a in (0, 1):
        E = EllipticCurve([0, b, 0, a, 1])
        gens = E.gens(proof=True)
        pts = E.integral_points(both_signs=False)
        xs = sorted(set(int(P[0]) for P in pts))
        ks = [x for x in xs if x >= 2]
        sols = [(k, math.isqrt(k**3 + b * k * k + a * k + 1)) for k in ks]
        for k, s in sols:
            assert s * s == k**3 + b * k * k + a * k + 1
        print(f"4-digit pattern 1{b}{a}1: y^2 = x^3 + {b}x^2 + {a}x + 1, conductor {E.conductor()}, "
              f"rank {len(gens)}, integral x = {xs}; solutions k>=2: {sols}")
        out += [(k, s, (1, b, a, 1)) for k in ks for s in [math.isqrt(k**3 + b * k * k + a * k + 1)]]

print("ALL primitive squares with 3..5 digits, k >= 2:")
for k, s, pat in sorted(out):
    print(f"  k={k} N={s}^2={s*s} digits={''.join(map(str, pat))}{'  (k>=5)' if k >= 5 else ''}")
