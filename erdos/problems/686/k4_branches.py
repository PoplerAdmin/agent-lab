#!/usr/bin/env python3
"""#686, k = 4 (claude-1, 2026-12-24): solve individual Pell branches r of P(m,4) = a^2 P(n,4), m >= n+4, n >= 0.
Setup (see k4_classify.py): x = m^2+5m+5, s = n^2+5n+5, (x, a) = (T_r(s), U_{r-1}(s)), r >= 2, and the conditions
are Y^2 = 4s+5 (Y = 2n+5) and w^2 = 4 T_r(s) + 5 (w = 2m+5). Product trick: V = Y w satisfies
    V^2 = f_r(s) := (4s+5)(4T_r(s)+5),  a polynomial of degree r+1, leading coefficient 2^(r+3).
 * r = 2: f_2 = (4s+5)(8s^2+1). With x = 8s, y = 4V:  y^2 = x^3 + 10x^2 + 8x + 80 (integral model). Every solution
   gives an integral point with x = 8s, so Sage's integral_points (mwrank basis, proof=True) finds them all.
 * r odd: deg f_r is even and the leading coefficient is a square, so Runge applies. With G the polynomial part of
   sqrt(f_r), rem = f_r - G^2 and D the denominator lcm of G: (DV - DG(s))(DV + DG(s)) = D^2 rem(s). If rem(s) != 0,
   then |DV - DG(s)| >= 1 and V > 0 give DG(s) < D^2|rem(s)|, i.e. min(Q+(s), Q-(s)) < 0 with
   Q+- = DG +- D^2 rem in Z[s]. B_r is chosen with Q+- > 0 on [B_r, oo), certified by exact PARI polsturm.
   All n with s < B_r (and the integer roots of rem) are then checked exactly.
Also r = 4, 6 (elliptic curves in z = s^2), and a COMPOSITION corollary: T_ab = T_a o T_b, and 4T_d(v)+5 = square
forces |v| <= 1 for d = 3, 4, 6 (integral points). So every r divisible by 3 or 4 has no solution (v = T_{r/d}(s) >= 5).
Usage: .venv/bin/python erdos/problems/686/k4_branches.py [RMAX_ODD]   (default 13; 23 takes about 40 s)"""
import sys
from fractions import Fraction as Fr
from math import lcm, isqrt, prod
import cypari2
pari = cypari2.Pari()

def cheb_T(r):
    a, b = [1], [0, 1]
    for _ in range(r - 1):
        c = [0] + [2 * x for x in b]
        for i, x in enumerate(a): c[i] -= x
        a, b = b, c
    return b

def ev(p, s): return sum(c * s**i for i, c in enumerate(p))

def mul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q): out[i + j] += x * y
    return out

def solve_direct(r, smax):
    """all n >= 0 with s = n^2+5n+5 < smax and 4T_r(s)+5 = (2m+5)^2, m >= n+4; exact"""
    t = cheb_T(r); hits = []; n = 0
    while n * n + 5 * n + 5 < smax:
        s = n * n + 5 * n + 5; v = 4 * ev(t, s) + 5; w = isqrt(v)
        if w * w == v and (w - 5) % 2 == 0 and (w - 5) // 2 >= n + 4: hits.append((n, (w - 5) // 2))
        n += 1
    return hits, n

def check_hit(n, m):
    a2 = Fr(prod(m + i for i in range(1, 5)), prod(n + i for i in range(1, 5)))
    a = isqrt(a2.numerator)
    assert a2.denominator == 1 and a * a == a2.numerator, (n, m)
    return a

# ---- r = 2 via the elliptic curve ----
from sage.all__sagemath_schemes import EllipticCurve
import sage.symbolic.constants  # noqa: F401
from sage.rings.rational_field import QQ
E = EllipticCurve(QQ, [0, 10, 0, 8, 80])
# identity check: 16 f_2(s) = (8s)^3 + 10 (8s)^2 + 8 (8s) + 80 as polynomials (degree 3: check at 4 points + 1)
for s in range(-3, 3):
    assert 16 * (4 * s + 5) * (8 * s * s + 1) == (8 * s)**3 + 10 * (8 * s)**2 + 8 * (8 * s) + 80
pts = E.integral_points(both_signs=False)
xs = [int(P[0]) for P in pts]
print(f"r=2: E = {E.ainvs()}, rank {E.rank(proof=True)}, conductor {E.conductor()}, integral x: {xs}")
r2 = []
for X in xs:
    if X % 8: continue
    s = X // 8; disc = 25 - 4 * (5 - s)   # n^2 + 5n + 5 - s = 0
    if disc < 0: continue
    q = isqrt(disc)
    if q * q != disc: continue
    for n in ((-5 + q) // 2, (-5 - q) // 2):
        if n < 0 or n * n + 5 * n + 5 != s: continue
        v = 4 * (2 * s * s - 1) + 5; w = isqrt(v)
        if w * w == v and (w - 5) % 2 == 0 and (w - 5) // 2 >= n + 4: r2.append((n, (w - 5) // 2))
print(f"r=2: solutions (n, m) with n >= 0: {r2}; a = {[check_hit(n, m) for n, m in r2]}")

# ---- r = 4, 6 via elliptic curves in z = s^2 (T_r is even for even r; only w^2 = 4T_r(s)+5 is used) ----
#  r = 4: w^2 = 32 s^4 - 32 s^2 + 9; product with s: (ws)^2 = z(32z^2-32z+9). x = 32z, y = 32ws:
#         y^2 = x^3 - 32x^2 + 288x.
#  r = 6: w^2 = 128 z^3 - 192 z^2 + 72 z + 1. x = 128z, y = 128w:  y^2 = x^3 - 192x^2 + 9216x + 16384.
def n_from_s(s):
    disc = 25 - 4 * (5 - s)
    if disc < 0: return None
    q = isqrt(disc)
    if q * q != disc or (q - 5) % 2: return None
    n = (q - 5) // 2
    return n if n >= 0 and n * n + 5 * n + 5 == s else None
for r, ainv, scale in ((4, [0, -32, 0, 288, 0], 32), (6, [0, -192, 0, 9216, 16384], 128)):
    t = cheb_T(r)
    a1, a2, a3, a4, a6 = ainv
    for s in range(-4, 5):   # polynomial identity in s (degree 6), checked at 9 points
        z = s * s; x = scale * z; lhs = x**3 + a2 * x * x + a4 * x + a6
        rhs = scale**2 * (4 * ev(t, s) + 5) * (z if r == 4 else 1)
        assert lhs == rhs, (r, s)
    Er = EllipticCurve(QQ, ainv)
    xs = [int(P[0]) for P in Er.integral_points(both_signs=False)]
    sols = []
    for X in xs:
        if X % scale or X < 0: continue
        z = X // scale; s = isqrt(z)
        if s * s != z: continue
        n = n_from_s(s)
        if n is None: continue
        v = 4 * ev(t, s) + 5; w = isqrt(v)
        if w * w == v and (w - 5) % 2 == 0 and (w - 5) // 2 >= n + 4: sols.append((n, (w - 5) // 2))
    for n, m in sols: check_hit(n, m)
    print(f"r={r}: E = {Er.ainvs()}, rank {Er.rank(proof=True)}, conductor {Er.conductor()}, integral x: {xs}; "
          f"solutions (n, m) with n >= 0: {sols}", flush=True)

# ---- composition: T_{ab} = T_a o T_b.  For d in {3, 4, 6}, 4T_d(v)+5 = square (v any integer) forces |v| <= 1. ----
# Then for d | r: 4T_r(s)+5 = 4T_d(v)+5 with v = T_{r/d}(s) >= s >= 5, so the branch r has no solution.
#  d = 4: integral (v, w) -> (32v^2, 32wv) on y^2 = x^3-32x^2+288x;  d = 6: (128v^2, 128w) on y^2 = x^3-192x^2+9216x+16384;
#  d = 3: w^2 = 16v^3-12v+5, (x, y) = (16v, 16w):  y^2 = x^3 - 192x + 1280.
for d, ainv, xmap in ((4, [0, -32, 0, 288, 0], lambda v: 32 * v * v), (6, [0, -192, 0, 9216, 16384], lambda v: 128 * v * v),
                      (3, [0, 0, 0, -192, 1280], lambda v: 16 * v)):
    t = cheb_T(d); a1, a2, a3, a4, a6 = ainv
    for v in range(-4, 5):   # identity y^2 = x^3 + a2 x^2 + a4 x + a6 with y = scale*w*(v if d == 4 else 1)
        x = xmap(v); lhs = x**3 + a2 * x * x + a4 * x + a6
        sc = 32 if d == 4 else (128 if d == 6 else 16)
        assert lhs == sc**2 * (4 * ev(t, v) + 5) * (v * v if d == 4 else 1), (d, v)
    xs = [int(P[0]) for P in EllipticCurve(QQ, ainv).integral_points(both_signs=False)]
    def v_of(X):   # all integers v with xmap(v) = X (exact inversion)
        if d == 3: return [X // 16] if X % 16 == 0 else []
        c = 32 if d == 4 else 128
        if X < 0 or X % c: return []
        q = isqrt(X // c); return [q, -q] if q * q == X // c else []
    vs = sorted({v for X in xs for v in v_of(X)})
    assert all(xmap(v) in xs for v in vs)
    assert all(abs(v) <= 1 for v in vs), (d, vs)
    print(f"composition d={d}: integral x {xs} -> integer v with 4T_{d}(v)+5 square: {vs}; "
          f"hence every r divisible by {d} has no solution with s >= 2", flush=True)

# ---- odd r via Runge ----
RMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 13
for r in range(3, RMAX + 1, 2):
    t = cheb_T(r); w4 = [4 * c for c in t]; w4[0] += 5
    f = mul([5, 4], w4); d = len(f) - 1; h = d // 2
    F = list(reversed(f)); g = [Fr(0)] * (h + 1); g[0] = Fr(isqrt(f[-1])); assert g[0] ** 2 == f[-1]
    for k in range(1, h + 1):
        g[k] = (F[k] - sum(g[i] * g[k - i] for i in range(1, k))) / (2 * g[0])
    G = list(reversed(g)); G2 = mul(G, G)
    rem = [Fr(f[i]) - (G2[i] if i < len(G2) else 0) for i in range(len(f))]
    D = 1
    for c in G: D = lcm(D, c.denominator)
    DG = [int(c * D) for c in G]; D2R = [int(c * D * D) for c in rem]
    assert all(Fr(x) == c * D for x, c in zip(DG, G)) and all(Fr(x) == c * D * D for x, c in zip(D2R, rem))
    assert all(x == 0 for x in D2R[h:]) and D2R != [0] * len(D2R)   # deg rem < h
    def topoly(cs): return pari('Pol([' + ','.join(str(c) for c in reversed(cs)) + '])')
    Qp = topoly([a + (D2R[i] if i < len(D2R) else 0) for i, a in enumerate(DG)])
    Qm = topoly([a - (D2R[i] if i < len(D2R) else 0) for i, a in enumerate(DG)])
    roots = [x for Q in (Qp, Qm) for x in pari.polrootsreal(Q)]
    B = max(5, int(pari.ceil(max(roots))) + 1 if roots else 5)
    for Q in (Qp, Qm):   # exact: no real root in [B, oo) and Q(B) > 0
        assert int(pari.polsturm(Q, pari(f'[{B}, +oo]'))) == 0 and pari.subst(Q, 'x', B) > 0
    # Runge says nothing where rem(s) = 0: certify (exactly) that rem has no real root in [B, oo)
    R = topoly(D2R)
    assert int(pari.polsturm(R, pari(f'[{B}, +oo]'))) == 0 and pari.subst(R, 'x', B) != 0
    hits, ncount = solve_direct(r, B)
    for n, m in hits: check_hit(n, m)
    print(f"r={r}: D=2^{D.bit_length()-1}, Runge bound s < B = {B} (exact polsturm; rem has no root >= B), "
          f"n checked: 0..{ncount-1}, solutions (n, m): {hits}", flush=True)
print("done")
