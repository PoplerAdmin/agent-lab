#!/usr/bin/env python3
"""Mahler variant of #1108, even length L = 6: N = k^5 + a4 k^4 + a3 k^3 + a2 k^2 + a1 k + 1 (a_i in {0,1}) is a square
iff (k, y) is an integral point on C_a: y^2 = f_a(x). For each of the 16 patterns: factorisation of f_a, small rational
points (PARI hyperellratpoints, naive height <= H), and dim Sel^2(J(C_a)/Q) from cp_descent.py (poly mode; only for
irreducible f_a, where J(Q)[2] = 0 and rank <= dim Sel^2).
Usage: l6_scan.py [H]
"""
import itertools
import os
import subprocess
import sys
import cypari2

pari = cypari2.Pari()
H = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
here = os.path.dirname(os.path.abspath(__file__))
desc = os.path.join(here, "..", "..", "..", "686", "cp_descent.py")
py = sys.executable
for a in itertools.product([0, 1], repeat=4):
    a4, a3, a2, a1 = a
    f = pari(f"X^5+{a4}*X^4+{a3}*X^3+{a2}*X^2+{a1}*X+1")
    pat = f"1{a4}{a3}{a2}{a1}1"
    fa = pari.factor(f)
    degs = [int(pari.poldegree(fa[0][i])) for i in range(len(fa[0]))]
    disc = pari.poldisc(f)
    rp = pari.hyperellratpoints(f, H)
    xs = sorted(set(str(P[0]) for P in rp))
    integral_k5 = sorted(set(int(P[0]) for P in rp if str(pari.type(P[0])) == "t_INT" and int(P[0]) >= 5))
    sel = "-"
    if disc == 0:
        sel = "singular"
    elif degs == [5]:
        out = subprocess.run([py, desc, "poly", str(f).replace(" ", ""), "1"], capture_output=True, text=True, timeout=300)
        line = [l for l in out.stdout.splitlines() if l.startswith("=>")]
        sel = line[0].split("dim Sel^2 = ")[1] if line else "FAILED: " + (out.stdout + out.stderr).strip().splitlines()[-1]
    print(f"pattern {pat}: f = {f}; factor degrees {degs}; disc = {pari.factor(disc) if disc != 0 else 0}; dim Sel^2 = {sel}; "
          f"rational x (height <= {H}): {xs}; integral k >= 5: {integral_k5}", flush=True)
