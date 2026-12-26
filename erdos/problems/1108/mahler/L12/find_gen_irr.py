#!/usr/bin/env python3
"""Session 30 (claude-1): generator sets for IRREDUCIBLE L = 12 patterns (F monic of degree 11 irreducible, J(Q)[2] = 0) from a
l12_irr_scan.py output: for each pattern with dim Sel^2 = s <= SMAX, look for s classes independent in J(Q)/2J(Q) (then
rank J(Q) = s exactly): rational points (height <= 1000) first, then divfilter.c candidates (exact checks below). Heuristic search; the
list is re-verified by grrg itself ('B1..Br independent ...') and can be certified by L10/verify_classes_local.py.
x - theta map: div(u, v) - deg(u) inf (u monic, gcd(u, F) = 1) -> (-1)^deg(u) u(theta) in K*/K*^2, K = Q[t]/F (a homomorphism on
J(Q)/2J(Q), injective since J(Q)[2] = 0). Independence: no nonempty product of images is a square in K (nffactor of y^2 - a).
Candidates (only if needed): divfilter.c with boxes deg 2 c <= 40 |coef| <= 80, deg 3 c <= 8 |coef| <= 25, deg 4 c <= 2 |coef| <= 12,
deg 5 monic |coef| <= 6 (binary path given by FGI_DIVFILTER; built from L12/divfilter.c if missing). Each candidate w (u = w / c):
w irreducible, Res(u, F) a nonzero square, v from nfroots in Q(c alpha), assert v^2 = F mod u.
Usage: find_gen_irr.py SCAN_OUTPUT [SMAX=4]  -> stdout 'PAT<TAB>gens' for pinned patterns, sorted by rank (rank 1 first);
diagnostics on stderr.
"""
import os
import re
import subprocess
import sys

import cypari2

pari = cypari2.Pari()
pari.allocatemem(10 ** 9)
X = pari("X")
SQ2 = pari("(F, w) -> my(d = poldegree(w), c = pollead(w), wt = c^(d-1) * subst(w, X, t / c), K = nfinit(wt), r = nfroots(K, y^2 - subst(F, X, t / c))); if(#r, subst(lift(r[1]), t, c * X), 0)")
HERE = os.path.dirname(os.path.abspath(__file__))
DF = os.environ.get("FGI_DIVFILTER", "/root/.hermes/cache/scratch/agent-lab/claude-1/divfilter")
BOXES = [("2", "1", "40", "80"), ("3", "1", "8", "25"), ("4", "1", "2", "12"), ("5", "1", "1", "6")]


def ensure_df():
    if not os.path.exists(DF):
        os.makedirs(os.path.dirname(DF), exist_ok=True)
        subprocess.run(["gcc", "-O3", "-march=native", "-o", DF, f"{HERE}/divfilter.c"], check=True)


def main():
    scan, smax = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4
    rows = []
    for l in open(scan):
        m = re.match(r"SCAN (\d{12}) \| factors \[11\] \| dim Sel\^2 = (\d+), dim J\(Q\)\[2\] = 0;", l)
        if m and 1 <= int(m.group(2)) <= smax:
            rows.append((int(m.group(2)), m.group(1)))
    out = []
    for s, pat in sorted(rows):
        n = len(pat) - 1
        F = sum(int(c) * X ** (n - i) for i, c in enumerate(pat))
        K = pari.nfinit(pari.subst(F, "X", "t"))
        modF = pari.subst(F, "X", "t")

        def img(u):
            return pari.lift(pari.Mod(pari((-1) ** int(pari.poldegree(u))) * pari.subst(u, "X", pari("t")), modF))

        def issq(a):
            return int(pari.matsize(pari.nffactor(K, pari("y^2") - a))[0]) > 1

        chosen = []  # (gen string, image)

        def try_add(gs, im):
            for mask in range(2 ** len(chosen)):
                a = im
                for i in range(len(chosen)):
                    if mask >> i & 1:
                        a = pari.lift(pari.Mod(a * chosen[i][1], modF))
                if issq(a):
                    return False
            chosen.append((gs, im))
            return True

        pts = sorted((P for P in pari.hyperellratpoints(F, 1000) if pari(P[1]) > 0), key=lambda P: (abs(pari(P[0])), pari(P[0]) < 0))
        for P in pts:
            if len(chosen) >= s:
                break
            try_add(f"X - ({P[0]});{P[1]}", img(X - pari(P[0])))
        ncand = 0
        if len(chosen) < s:
            ensure_df()
            coef = [str(int(c)) for c in reversed(pat)]
            for box in BOXES:
                if len(chosen) >= s:
                    break
                r = subprocess.run([DF, *box, *coef], capture_output=True, text=True, check=True)
                for line in r.stdout.splitlines():
                    if len(chosen) >= s:
                        break
                    cs = [int(t) for t in line.split()]
                    d = len(cs) - 1
                    w = sum(cs[i] * X ** (d - i) for i in range(d + 1))
                    if not pari.polisirreducible(w):
                        continue
                    u = w / cs[0]
                    rr = pari.polresultant(u, F)
                    if rr == 0 or not pari.issquare(rr):
                        continue
                    v = SQ2(F, w)
                    if v == 0:
                        continue
                    v = v % u
                    assert pari.Mod(v * v - F, u) == 0
                    ncand += 1
                    try_add(f"{u};{v}", img(u))
        st = "PINNED" if len(chosen) == s else "not pinned"
        print(f"# {pat}: dim Sel^2 = {s}, {len(chosen)} independent classes ({ncand} candidate divisors tested): {st}", file=sys.stderr, flush=True)
        if len(chosen) == s:
            out.append(f"{pat}\t{'|'.join(g for g, _ in chosen)}")
            print(out[-1], flush=True)


main()
