"""Session 23: search degree-2 divisors D = div(u, v) on y^2 = F(x) (u = X^2 + a X + b irreducible, v linear with v^2 = F mod u)
for the L = 10 patterns whose scan says 1 <= rank J(Q) <= 2. Each hit is a candidate second generator. gr2g_chabauty.py checks
independence from B1 = [(0,1) - inf] in J(Q)/2J(Q) itself (x - theta images), so the hits can be passed to gr2g as "u;v".
Filter: Res(u, F) = N_{K/Q} F(alpha) must be a rational square; then F(alpha) must be a square in K = Q[X]/u (PARI issquare on the
polmod, checked by squaring back).
Usage: divsearch2.py BOUND [patterns...]  (default: all '1 <= rank J(Q) <= 2' patterns of out_l10_status.txt). Output: one line
per pattern with the hits (u, v), at most 6 per pattern."""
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
# square root of F in Q[X]/u (u irreducible), or 0: factor y^2 - F(t) over the number field Q[t]/u(t)
SQ = pari("(F, u) -> my(K = nfinit(subst(u, X, t)), r = nfroots(K, y^2 - subst(F, X, t))); if(#r, subst(lift(r[1]), t, X), 0)")
for pat in pats:
    n = len(pat) - 1
    F = sum(int(c) * X ** (n - i) for i, c in enumerate(pat))
    hits = []
    for a in range(-B, B + 1):
        for b in range(-B, B + 1):
            u = X ** 2 + a * X + b
            D = a * a - 4 * b
            if D == 0 or pari.issquare(D):
                continue  # reducible u
            r = pari.polresultant(u, F)
            if not pari.issquare(r):
                continue
            v = SQ(F, u)
            if v == 0:
                continue
            assert pari.Mod(v * v - F, u) == 0
            hits.append((str(u), str(v)))
            if len(hits) >= 6:
                break
        if len(hits) >= 6:
            break
    print(f"{pat}: {len(hits)} degree-2 divisors with |a|, |b| <= {B}: {hits}", flush=True)
