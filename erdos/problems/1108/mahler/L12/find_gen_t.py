#!/usr/bin/env python3
"""Session 29 (claude-1): generator search for y^2 = F(X), F = (X + 1) g(X) monic of odd degree, g irreducible (J(Q)[2] = Z/2 = <T>,
T = [(-1, 0) - inf]); the L = 12 [1,10] patterns (and any such F). Heuristic search only: a found set is verified by grrg_chabauty.py
itself ('B1..Br, T independent in J(Q)/2J(Q)').
x - theta map into L = Q x K, K = Q[t]/g: a divisor div(u, v) - deg(u) inf (u coprime to F) maps to ((-1)^d u(-1), (-1)^d u(theta));
T maps to (g(-1), -1 - theta) (the component at the root -1 is the limit x0 -> -1 of x0 + 1 = y0^2/g(x0)). A class is trivial in
L*/L*^2 iff both components are squares. Greedy: T, rational points (height <= H), degree-2 divisors u = X^2 + aX + b, |a|, |b| <= B.
Check: for the known points only, the count must equal red_descent's 'independent images (torsion + known points)'.
Usage: find_gen_t.py B H PAT|F:<poly> [...]   (FG_NT = target number of classes INCLUDING T, default 3)
"""
import os
import sys

import cypari2

pari = cypari2.Pari()
pari.allocatemem(10 ** 9)
X = pari("X")
SQ = pari("(F, u) -> my(K = nfinit(subst(u, X, t)), r = nfroots(K, y^2 - subst(F, X, t))); if(#r, subst(lift(r[1]), t, X), 0)")
SQ2 = pari("(F, w) -> my(d = poldegree(w), c = pollead(w), wt = c^(d-1) * subst(w, X, t / c), K = nfinit(wt), r = nfroots(K, y^2 - subst(F, X, t / c))); if(#r, subst(lift(r[1]), t, c * X), 0)")
B, H = int(sys.argv[1]), int(sys.argv[2])
NT = int(os.environ.get("FG_NT", "3"))
for pat in sys.argv[3:]:
    if pat.startswith("F:"):
        F = pari(pat[2:])
    else:
        n = len(pat) - 1
        F = sum(int(c) * X ** (n - i) for i, c in enumerate(pat))
    g = F / (X + 1)
    if not (str(pari.type(g)) == "t_POL" and pari.polisirreducible(g)):
        print(f"{pat}: skipped (F is not (X + 1) g with g irreducible)", flush=True)
        continue
    pari(f"nfK = nfinit(subst({g}, X, t))")
    modg = pari.subst(g, "X", "t")

    def img_u(u):
        d = int(pari.poldegree(u))
        return (pari((-1) ** d) * pari.subst(u, "X", -1), pari.lift(pari.Mod(pari((-1) ** d) * pari.subst(u, "X", pari("t")), modg)))

    def is_sq(e):
        q, k = e
        if not pari.issquare(q):
            return False
        return int(pari.matsize(pari(f"nffactor(nfK, y^2 - ({k}))"))[0]) > 1

    chosen = []

    def try_add(s, e):
        for mask in range(0, 2 ** len(chosen)):
            q, k = e
            for i in range(len(chosen)):
                if mask >> i & 1:
                    q = q * chosen[i][1][0]
                    k = pari.lift(pari.Mod(k * chosen[i][1][1], modg))
            if is_sq((q, k)):
                return False
        chosen.append((s, e))
        return True

    try_add("T", (pari.subst(g, "X", -1), pari.lift(pari.Mod(pari("-1 - t"), modg))))
    for P in pari.hyperellratpoints(F, H):
        x0, y0 = pari(P[0]), pari(P[1])
        if y0 == 0:
            continue
        if len(chosen) < NT:
            try_add(f"X - ({x0});{y0}", img_u(X - x0))
    npts = len(chosen)
    tried = 0
    for a in range(-B, B + 1):
        if len(chosen) >= NT:
            break
        for b in range(-B, B + 1):
            if len(chosen) >= NT:
                break
            u = X ** 2 + a * X + b
            D = a * a - 4 * b
            if D == 0 or pari.issquare(D):
                continue
            if not pari.issquare(pari.polresultant(u, F)):
                continue
            v = SQ(F, u)
            if v == 0:
                continue
            assert pari.Mod(v * v - F, u) == 0
            tried += 1
            try_add(f"{u};{v}", img_u(u))
    # session 29 (11:20): opt-in degree-3 divisors u = X^3 + aX^2 + bX + c (irreducible), |a|, |b|, |c| <= FG_B3
    B3 = int(os.environ.get("FG_B3", "0"))
    tried3 = 0
    for a in range(-B3, B3 + 1):
        for b in range(-B3, B3 + 1):
            for c in range(-B3, B3 + 1):
                if len(chosen) >= NT:
                    break
                u = X ** 3 + a * X ** 2 + b * X + c
                if not pari.polisirreducible(u) or not pari.issquare(pari.polresultant(u, F)):
                    continue
                v = SQ(F, u)
                if v == 0:
                    continue
                assert pari.Mod(v * v - F, u) == 0
                tried3 += 1
                try_add(f"{u};{v}", img_u(u))
    # session 30: opt-in FG_CAND=<file pattern with {pat}>: candidate divisors from divfilter.c (lines 'c w_{d-1} ... w_0', the integer
    # polynomial w = c X^d + ...; u = w / c). Each candidate is checked EXACTLY here: w irreducible, Res(u, F) a nonzero square, and
    # v with v^2 = F mod u from nfroots in Q(beta), beta = c alpha a root of the monic integer c^(d-1) w(t / c).
    triedc = 0
    cand = os.environ.get("FG_CAND", "")
    if cand and os.path.exists(cand.format(pat=pat)):
        for line in open(cand.format(pat=pat)):
            if len(chosen) >= NT:
                break
            cs = [int(t) for t in line.split()]
            if not cs:
                continue
            d = len(cs) - 1
            w = sum(cs[i] * X ** (d - i) for i in range(d + 1))
            if not pari.polisirreducible(w):
                continue
            u = w / cs[0]
            r = pari.polresultant(u, F)
            if r == 0 or not pari.issquare(r):
                continue
            v = SQ2(F, w)
            if v == 0:
                continue
            v = v % u
            assert pari.Mod(v * v - F, u) == 0
            triedc += 1
            try_add(f"{u};{v}", img_u(u))
    print(f"{pat}: {len(chosen)} independent classes incl. T ({npts} from T + rational points (height <= {H}), {tried} degree-2 divisors "
          f"with |a|, |b| <= {B} tested" + (f", {tried3} degree-3 divisors with |a|, |b|, |c| <= {B3}" if B3 else "") +
          (f", {triedc} FG_CAND divisors" if cand else "") + f"): {'|'.join(s for s, _ in chosen if s != 'T')}", flush=True)
