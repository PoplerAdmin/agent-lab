#!/usr/bin/env python3
"""Erdős #677 (general form): ALL solutions of M(n,k) = M(m,2) for k = 3 and k = 4.

M(n,k) = lcm(n+1,...,n+k).  Claim (see proof_l2_k34.md):
  k=3: M(n,3) = M(m,2) with n,m >= 0  <=>  (n,m) in {(0,1), (1,2), (4,13), (153,1363)};
       with the problem's condition m >= n+3 only (4,13) [210] and (153,1363) [1861860].
  k=4: M(n,4) = M(m,2) with n,m >= 0  <=>  (n,m) in {(0,2), (3,19), (8,43)};
       with m >= n+4 only (3,19) [420] and (8,43) [1980].

Reduction: each solution gives an integral point on one of four elliptic curves:
  k=3, n even: (x,y) = (n+2, m+1) on  y^2 + y = x^3 - x                  (Cremona 37a1)
  k=3, n odd : (X,Y) = (2(n+2), 4m+6) on  Y^2 = X^3 - 4X + 4               (88a1)
  k=4, g=2   : (U,Y) = (8u, 8vX) on  Y^2 = U^3 + 10U^2 - 32U - 320          (1088j2 after U = x' - 3)
  k=4, g=6   : (U,Y) = (24u, 72vX) on Y^2 = U^3 + 30U^2 + 288U + 8640       (6336v2 after U = x' - 10)
  where u = n^2+5n+5, v = 2n+5, X = 2m+3.
The complete lists of integral points are taken from J. Cremona's ecdata, file intpts/intpts.00000-09999
(https://github.com/JohnCremona/ecdata, excerpt in data/cremona_intpts_excerpt.txt); LMFDB states these
were computed rigorously with independent Magma and SageMath implementations.

This script checks, with exact integer arithmetic:
  1. the closed forms M(n,3) = P/g and M(n,4) = P/g against direct lcm for n < 10^5;
  2. the algebraic maps (every brute-force solution with n < 3000, m arbitrary maps to a listed point);
  3. with PARI (cypari2, lab venv) if available: curve conductors, that each of our models is the
     minimal model up to an integral translation x = x' + r (so integral points correspond 1-1),
     that every listed point lies on the curve, and that a naive point search finds no other
     integral points of small height (consistency only; completeness rests on the Cremona tables);
  4. maps every listed integral point back to (n,m) and confirms M equality by direct lcm.
Usage: .venv/bin/python verify_l2_k34.py      (from the lab root, or any cwd)
"""
import os, sys
from math import gcd, isqrt

HERE = os.path.dirname(os.path.abspath(__file__))

def M(n, k):
    L = 1
    for x in range(n + 1, n + k + 1):
        L = L * x // gcd(L, x)
    return L

def is_sq(a):
    return a >= 0 and isqrt(a) ** 2 == a

# --- Cremona integral x-coordinates (minimal models) ---
CREMONA = {}
with open(os.path.join(HERE, "data", "cremona_intpts_excerpt.txt")) as f:
    for line in f:
        lab, ai, xs = line.split()
        CREMONA[lab] = (eval(ai), eval(xs))
assert set(CREMONA) == {"37a1", "88a1", "1088j2", "6336v2"}

def check_closed_forms(N=10**5):
    for n in range(N):
        P3 = (n + 1) * (n + 2) * (n + 3)
        assert M(n, 3) == (P3 // 2 if n % 2 else P3)
        P4 = P3 * (n + 4)
        assert M(n, 4) == (P4 // 6 if (n + 1) % 3 == 0 else P4 // 2)
        u = n * n + 5 * n + 5
        assert P4 == u * u - 1 and (2 * n + 5) ** 2 == 4 * u + 5
    print(f"1. closed forms for M(n,3), M(n,4) verified for n < {N}")

def points_on(ai, xs):
    a1, a2, a3, a4, a6 = ai
    pts = []
    for x in xs:
        # y^2 + a1 x y + a3 y = x^3 + a2 x^2 + a4 x + a6 ; solve for integer y
        b = a1 * x + a3
        c = -(x ** 3 + a2 * x * x + a4 * x + a6)
        d = b * b - 4 * c
        assert is_sq(d), (ai, x)
        r = isqrt(d)
        for y in {(-b + r), (-b - r)}:
            assert y % 2 == 0
            pts.append((x, y // 2))
    return pts

def solutions_from_curves():
    sols = set()
    # k=3, n even: y^2+y = x^3-x with x = n+2, y = m+1
    for x, y in points_on(*CREMONA["37a1"]):
        n, m = x - 2, y - 1
        if n >= 0 and m >= 0 and n % 2 == 0:
            sols.add((n, 3, m))
    # k=3, n odd: Y^2 = X^3-4X+4 with X = 2(n+2), Y = +-(4m+6)
    for X, Y in points_on(*CREMONA["88a1"]):
        if X % 2: continue
        n = X // 2 - 2
        if (abs(Y) - 6) % 4: continue
        m = (abs(Y) - 6) // 4
        if n >= 0 and m >= 0 and n % 2 == 1:
            sols.add((n, 3, m))
    # k=4, g=2: minimal model x' with U = x' - 3, U = 8u
    for (xp, Y), (lab, r, a, g) in [(p, ("1088j2", -3, 8, 2)) for p in points_on(*CREMONA["1088j2"])] + \
                                    [(p, ("6336v2", -10, 24, 6)) for p in points_on(*CREMONA["6336v2"])]:
        U = xp + r
        if U % a: continue
        u = U // a
        if not is_sq(4 * u + 5): continue
        v = isqrt(4 * u + 5)
        if (v - 5) % 2: continue
        n = (v - 5) // 2
        rhs = 2 * u * u - 1 if g == 2 else (2 * u * u + 1)
        if g == 6:
            if rhs % 3: continue
            rhs //= 3
        if not is_sq(rhs): continue
        Xc = isqrt(rhs)            # X = 2m+3
        m = (Xc - 3) // 2
        g_actual = 6 if (n + 1) % 3 == 0 else 2
        if n >= 0 and m >= 0 and g_actual == g and (Xc - 3) % 2 == 0:
            sols.add((n, 4, m))
    return sols

def brute(Nn=3000):
    """all (n,k,m) with k in {3,4}, n < Nn, m >= 0 arbitrary, M(n,k) = (m+1)(m+2)"""
    out = set()
    for k in (3, 4):
        for n in range(Nn):
            V = M(n, k)
            s = isqrt(4 * V + 1)
            if s * s == 4 * V + 1:
                m = (s - 1) // 2 - 1
                if m >= 0 and (m + 1) * (m + 2) == V:
                    out.add((n, k, m))
    return out

def pari_checks():
    try:
        import cypari2
    except ImportError:
        print("3. (skipped: cypari2 not available; run with the lab venv .venv/bin/python)")
        return
    pari = cypari2.Pari()
    ours = {"37a1": ([0, 0, 1, -1, 0], 37, 0), "88a1": ([0, 0, 0, -4, 4], 88, 0),
            "1088j2": ([0, 10, 0, -32, -320], 1088, -3), "6336v2": ([0, 30, 0, 288, 8640], 6336, -10)}
    for lab, (ai, N, r) in ours.items():
        E = pari.ellinit(ai)
        cond = int(pari.ellglobalred(E)[0])
        Mm = pari.ellminimalmodel(E)
        mm = [int(c) for c in Mm[:5]]
        assert cond == N, (lab, cond)
        assert mm == CREMONA[lab][0], (lab, mm)
        # change of variables: our x = x' + r exactly (u=1, s=t=0)
        E2 = pari.ellchangecurve(pari.ellinit(CREMONA[lab][0]), [1, -r, 0, 0])
        assert [int(c) for c in E2[:5]] == ai, (lab, [int(c) for c in E2[:5]])
        for x, y in points_on(*CREMONA[lab]):
            assert pari.ellisoncurve(pari.ellinit(CREMONA[lab][0]), [x, y])
        found = sorted({int(p[0]) for p in pari.ellratpoints(pari.ellinit(CREMONA[lab][0]), 10**4)
                        if int(pari.denominator(p[0])) == 1})
        assert found == sorted(CREMONA[lab][1]), (lab, found)
        print(f"3. {lab}: conductor {N}, our model = minimal model with x = x' + ({r}); "
              f"listed points on curve; naive search (height 1e4) finds exactly the listed integral x")

def main():
    check_closed_forms()
    sols = solutions_from_curves()
    b = brute()
    small = {s for s in sols if s[0] < 3000}
    assert b == small, (b, small)
    print(f"2. brute force (n < 3000, any m) finds {sorted(b)}; matches curve-derived set")
    pari_checks()
    print("4. all solutions of M(n,k) = M(m,2), k in {3,4}, n,m >= 0 (from complete integral point lists):")
    for n, k, m in sorted(sols, key=lambda t: (t[1], t[0])):
        V = M(n, k)
        assert V == M(m, 2)
        if m >= n + k: tag = "disjoint (m >= n+k): SOLUTION of #677 general form"
        elif n >= m + 2: tag = "disjoint, length-2 block first (n >= m+2): SOLUTION with l > k"
        else: tag = "overlapping: not admissible"
        print(f"   M({n},{k}) = M({m},2) = {V}   {tag}")
    assert not any(n >= m + 2 for n, k, m in sols)
    adm = sorted((n, k, m) for n, k, m in sols if m >= n + k)
    assert adm == [(3, 4, 19), (4, 3, 13), (8, 4, 43), (153, 3, 1363)], adm
    print("VERIFIED: admissible solutions with k in {3,4}, l = 2 are exactly", adm)

if __name__ == "__main__":
    main()
