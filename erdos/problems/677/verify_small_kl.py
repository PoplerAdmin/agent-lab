#!/usr/bin/env python3
"""Erdős #677, general form: ALL solutions of M(n,k) = M(m,l) with k, l in {2,3,4}, (k,l) != (3,3).

(2,2) is trivial (M(n,2) = (n+1)(n+2) is injective). (3,3) is the published case k = 3 (T. H. Chan,
arXiv:2408.01306; laaielichter/erdos-677), not re-proved here. Every other pair reduces to integral
points on one of 8 elliptic curves (proof_small_kl.md). This script:
  1. reads the complete integral x-coordinates of the minimal models from Cremona's ecdata
     (data/cremona_intpts_excerpt.txt; rigorous per LMFDB);
  2. checks with PARI (cypari2) that each of our models is the Cremona minimal model up to an integral
     translation x = x' + r (so integral points correspond 1-1), plus conductors, and a naive search
     consistency check;
  3. inverts the maps for every integral point, keeps candidates (n,m) with n,m >= 0, and confirms
     each candidate by direct lcm (so the g-case bookkeeping cannot introduce false solutions);
  4. brute force: every solution with n,m < 3000 (k,l in {2,3,4}, any order) is in the curve-derived set;
  5. prints all solutions and the admissible (disjoint) ones.
Usage: .venv/bin/python erdos/problems/677/verify_small_kl.py
"""
import os
from math import gcd, isqrt

HERE = os.path.dirname(os.path.abspath(__file__))

def M(n, k):
    L = 1
    for x in range(n + 1, n + k + 1):
        L = L * x // gcd(L, x)
    return L

def sqrt_exact(a):
    if a < 0: return None
    r = isqrt(a)
    return r if r * r == a else None

def n_from_u(u):          # u = n^2+5n+5  <=>  (2n+5)^2 = 4u+5
    v = sqrt_exact(4 * u + 5)
    if v is None or v < 5 or (v - 5) % 2: return None
    return (v - 5) // 2

def div(a, b):
    return a // b if a % b == 0 else None

CREMONA = {}
with open(os.path.join(HERE, "data", "cremona_intpts_excerpt.txt")) as f:
    for line in f:
        lab, ai, xs = line.split()
        CREMONA[lab] = (eval(ai), eval(xs))

# label -> (our a-invariants, r with our x = x' + r, [(k, l, inverse map (X, Y) -> (n, m) or None), ...])
def inv_37(X, Y):  return (X - 2, Y - 1)                                   # y^2+y=x^3-x, x=n+2, y=m+1
def inv_88_32(X, Y):                                                        # X=2(n+2), |Y|=4m+6
    h = div(X, 2); m4 = div(abs(Y) - 6, 4)
    return None if h is None or m4 is None else (h - 2, m4)
def inv_88_43(X, Y):                                                        # X=2(m+2), |Y|=2u
    h = div(X, 2); u = div(abs(Y), 2)
    if h is None or u is None: return None
    n = n_from_u(u); return None if n is None else (n, h - 2)
def inv_1088(X, Y):                                                         # X=8u, (2m+3)^2 = 2u^2-1
    u = div(X, 8)
    if u is None: return None
    n = n_from_u(u); w = sqrt_exact(2 * u * u - 1)
    if n is None or w is None or (w - 3) % 2: return None
    return (n, (w - 3) // 2)
def inv_6336(X, Y):                                                         # X=24u, 3(2m+3)^2 = 2u^2+1
    u = div(X, 24)
    if u is None: return None
    n = n_from_u(u); t = div(2 * u * u + 1, 3)
    w = None if t is None else sqrt_exact(t)
    if n is None or w is None or (w - 3) % 2: return None
    return (n, (w - 3) // 2)
def inv_scaled_43(c):                                                       # X = c(m+2), |Y| = c u
    def f(X, Y):
        y = div(X, c); u = div(abs(Y), c)
        if y is None or u is None: return None
        n = n_from_u(u); return None if n is None else (n, y - 2)
    return f
def inv_6192(X, Y):                                                         # X=12 u_n, u_m^2 = 3u_n^2-2
    u = div(X, 12)
    if u is None: return None
    n = n_from_u(u); um = sqrt_exact(3 * u * u - 2)
    if n is None or um is None: return None
    m = n_from_u(um); return None if m is None else (n, m)

CASES = {
    "37a1":   ([0, 0, 1, -1, 0], 0,        [(3, 2, inv_37)]),
    "88a1":   ([0, 0, 0, -4, 4], 0,        [(3, 2, inv_88_32), (4, 3, inv_88_43)]),
    "1088j2": ([0, 10, 0, -32, -320], -3,  [(4, 2, inv_1088)]),
    "6336v2": ([0, 30, 0, 288, 8640], -10, [(4, 2, inv_6336)]),
    "8424b1": ([0, 0, 0, -36, 36], 0,      [(4, 3, inv_scaled_43(6))]),
    "92b1":   ([0, 0, 0, -1, 1], 0,        [(4, 3, inv_scaled_43(1))]),
    "324c1":  ([0, 0, 0, -9, 9], 0,        [(4, 3, inv_scaled_43(3))]),
    "6192d2": ([0, 15, 0, -96, -1440], -5, [(4, 4, inv_6192)]),
}
CONDUCTOR = {"37a1": 37, "88a1": 88, "1088j2": 1088, "6336v2": 6336, "8424b1": 8424, "92b1": 92,
             "324c1": 324, "6192d2": 6192}

def our_points(lab):
    ai, r, _ = CASES[lab]
    a1, a2, a3, a4, a6 = ai
    pts = []
    for xp in CREMONA[lab][1]:
        X = xp + r
        b = a1 * X + a3; c = -(X ** 3 + a2 * X * X + a4 * X + a6)
        d = sqrt_exact(b * b - 4 * c)
        assert d is not None, (lab, X)
        for y2 in {-b + d, -b - d}:
            assert y2 % 2 == 0
            pts.append((X, y2 // 2))
    return pts

def pari_checks():
    try:
        import cypari2
    except ImportError:
        print("2. (skipped: cypari2 not available; use the lab venv)"); return
    pari = cypari2.Pari()
    for lab, (ai, r, _) in CASES.items():
        E = pari.ellinit(ai)
        assert int(pari.ellglobalred(E)[0]) == CONDUCTOR[lab], lab
        assert [int(c) for c in pari.ellminimalmodel(E)[:5]] == CREMONA[lab][0], lab
        Em = pari.ellinit(CREMONA[lab][0])
        assert [int(c) for c in pari.ellchangecurve(Em, [1, -r, 0, 0])[:5]] == ai, lab
        for P in our_points(lab):
            assert pari.ellisoncurve(E, list(P))
        naive = sorted({int(p[0]) for p in pari.ellratpoints(Em, 10**4) if int(pari.denominator(p[0])) == 1})
        assert naive == sorted(CREMONA[lab][1]), (lab, naive)
    print(f"2. PARI: {len(CASES)} curves: conductors match labels; our model = Cremona minimal model with x = x' + r; "
          "all listed points on curve; naive search (height 1e4) finds exactly the listed integral x")

def main():
    sols = set()  # (n, k, m, l) unordered pair stored with first block (n,k)
    for lab in CASES:
        for X, Y in our_points(lab):
            for k, l, inv in CASES[lab][2]:
                c = inv(X, Y)
                if c is None: continue
                n, m = c
                if n < 0 or m < 0: continue
                if (n, k) != (m, l) and M(n, k) == M(m, l):
                    sols.add((n, k, m, l))
                    if k == l: sols.add((m, l, n, k))   # same length: record both orientations
    print(f"1. read Cremona integral points for {len(CASES)} curves")
    pari_checks()
    # brute force over n,m < N for all ordered pairs (k,l) in the covered set
    N = 3000
    covered = {(3, 2), (4, 2), (4, 3), (4, 4)}
    brute = set()
    for k, l in covered:
        vals = {}
        for m in range(N): vals.setdefault(M(m, l), []).append(m)
        for n in range(N):
            for m in vals.get(M(n, k), []):
                if (n, k) != (m, l): brute.add((n, k, m, l))
    small = {s for s in sols if s[0] < N and s[2] < N}
    assert brute == small, (sorted(brute - small), sorted(small - brute))
    print(f"3. brute force n,m < {N}: {len(brute)} solutions, identical to the curve-derived set restricted to that range")
    print("4. all solutions (n,k,m,l) of M(n,k) = M(m,l), (k,l) in {(3,2),(4,2),(4,3),(4,4)}, n,m >= 0:")
    adm = []
    for n, k, m, l in sorted(sols, key=lambda t: (t[1], t[3], t[0])):
        disjoint = m >= n + k or n >= m + l
        if disjoint: adm.append((n, k, m, l))
        print(f"   M({n},{k}) = M({m},{l}) = {M(n, k)}   {'DISJOINT' if disjoint else 'overlapping'}")
    assert sorted(adm) == [(3, 4, 19, 2), (4, 3, 13, 2), (8, 4, 43, 2), (153, 3, 1363, 2)], adm
    # (3,3): m > n and M(n,3) = M(m,3) force g(m)=2, g(n)=1, i.e. P(m,3) = 2 P(n,3): Y^3-Y = 2(X^3-X),
    # X = n+2, Y = m+2.  Solve via the Thue reduction of erdos/problems/686/k3_thue.py (c = 2).
    import importlib.util
    spec = importlib.util.spec_from_file_location("k3_thue", os.path.join(HERE, "..", "686", "k3_thue.py"))
    try:
        k3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(k3)
        s33 = sorted((X, Y) for X, Y in k3.solve(2) if X >= 2 and Y >= 2)
        assert s33 == [(4, 5)], s33
        assert M(2, 3) == M(3, 3)
        print("5. (3,3): Thue reduction (c=2) gives only (X,Y)=(4,5), i.e. M(2,3)=M(3,3)=60, overlapping; no disjoint solution")
    except ImportError:
        print("5. (3,3): skipped (needs cypari2); published: T. H. Chan, arXiv:2408.01306")
    print("VERIFIED: for k,l in {2,3,4} with (k,l) != (3,3), the disjoint solutions are exactly", sorted(adm))
    print("          (2,2) has none trivially; (3,3): see step 5 (agrees with T. H. Chan, arXiv:2408.01306).")

if __name__ == "__main__":
    main()
