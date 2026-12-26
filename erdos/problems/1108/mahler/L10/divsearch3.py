"""Session 25 (claude-1): degree-3 divisors D = div(u, v) on y^2 = F(x), u = X^3 + a X^2 + b X + c irreducible over Q, deg v <= 2,
v^2 = F mod u, for L = 10 patterns with 1 <= rank J(Q) <= 2 that still lack a second generator. Extends divsearch2.py (degree 2).
Each hit is a candidate second generator for gr2g_chabauty.py / gr2tg_chabauty.py, which check independence from B1 = [(0,1) - inf]
in J(Q)/2J(Q) themselves (so a hit that is dependent costs only a quick failed run).
Filter: Res(u, F) = N(F(alpha)) must be a rational square (cheap); then u must be irreducible and F(alpha) a square in K = Q[X]/u
(nfroots of y^2 - F over K, checked by squaring back).
Usage: divsearch3.py BOUND [patterns...]  (default: the open '1 <= rank J(Q) <= 2' patterns of out_l10_status.txt).
Output: one line per pattern, at most 6 hits."""
import os
import re
import sys

import cypari2

pari = cypari2.Pari()
pari.allocatemem(10 ** 9)
here = os.path.dirname(os.path.abspath(__file__))
B = int(sys.argv[1])
pats = sys.argv[2:] or [m.group(1) for m in re.finditer(r"^  (\d{10}): .*; 1 <= rank J\(Q\) <= 2;", open(f"{here}/out_l10_status.txt").read(), re.M)]
X = pari("X")
SQ = pari("(F, u) -> my(K = nfinit(subst(u, X, t)), r = nfroots(K, y^2 - subst(F, X, t))); if(#r, subst(lift(r[1]), t, X), 0)")
# resultant of the monic cubic u = X^3 + a X^2 + b X + c with F, as a GP closure (fast inner loop in PARI)
for pat in pats:
    n = len(pat) - 1
    F = sum(int(c) * X ** (n - i) for i, c in enumerate(pat))
    # inner loop in GP: list all (a, b, c) with Res(u, F) a nonzero square
    cand = pari(f"my(F = {F}, L = List()); forvec(w = [[-{B}, {B}], [-{B}, {B}], [-{B}, {B}]], "
                f"my(u = X^3 + w[1]*X^2 + w[2]*X + w[3], r = polresultant(u, F)); if(r && issquare(r), listput(L, u))); Vec(L)")
    hits = []
    for u in cand:
        if not pari.polisirreducible(u):
            continue
        v = SQ(F, u)
        if v == 0:
            continue
        assert pari.Mod(v * v - F, u) == 0
        hits.append((str(u), str(v)))
        if len(hits) >= 6:
            break
    print(f"{pat}: {len(hits)} degree-3 divisors with |a|, |b|, |c| <= {B} ({len(cand)} square resultants): {hits}", flush=True)
