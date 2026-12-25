"""Session 23: L = 10 patterns with F(X) = g(X^3), g a cubic (only digits at positions 9, 6, 3, 0).

An integral point (k, a) on y^2 = F(X) gives the integral point (t, y) = (k^3, a) on the elliptic curve E: y^2 = g(t). We list
E(Z) with Sage's integral_points (Mordell-Weil basis from mwrank; Sage raises if it cannot certify the rank/basis) and keep
the t that are cubes k^3 with k >= 5.  Patterns: 1000001001 (X^9+X^3+1) and 1001000001 (X^9+X^6+1); the other two
(X^9+1, X^9+X^6+X^3+1) are reducible and already handled by red_branches.py / l8_reducible.py.

Run: .venv/bin/python erdos/problems/1108/mahler/L10/cover_ec.py
"""
from sage.all__sagemath_schemes import EllipticCurve, ZZ
import sage.symbolic.constants  # noqa: F401


def icbrt(n):
    if n < 0:
        return None
    r = round(abs(n) ** (1 / 3))
    for c in (r - 1, r, r + 1):
        if c >= 0 and c ** 3 == n:
            return c
    return None


for pat in ["1000001001", "1001000001"]:
    d = [int(c) for c in pat]  # d[i] = digit of X^(9 - i)
    a6, a3 = d[3], d[6]  # coefficients of X^6 (t^2) and X^3 (t)
    assert d[0] == 1 and d[9] == 1 and all(d[i] == 0 for i in range(10) if (9 - i) % 3)
    E = EllipticCurve([0, a6, 0, a3, 1])  # y^2 = t^3 + a6 t^2 + a3 t + 1
    r = E.rank(proof=True)
    pts = sorted(set((int(P[0]), abs(int(P[1]))) for P in E.integral_points()))
    hits = [(icbrt(t), y) for t, y in pts if icbrt(t) is not None]
    big = [(k, y) for k, y in hits if k >= 5]
    print(f"{pat}: E = {E.a_invariants()}, rank {r}, torsion {E.torsion_order()}, integral t: {[t for t, _ in pts]}")
    print(f"    t = k^3 cubes: {hits}; with k >= 5: {big} -> {'EXCLUDED (no square for k >= 5)' if not big else 'SQUARE FOUND'}")
