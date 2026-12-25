#!/usr/bin/env python3
"""Mahler variant of #1108, even length L = 8: N = k^7 + a6 k^6 + ... + a1 k + 1 (a_i in {0,1}) is a square iff (k, y) is an
integral point on the genus-3 curve y^2 = f_a(x). For each of the 64 patterns: factor degrees of f_a, rational points of
naive height <= H (PARI hyperellratpoints), integral k >= 5 among them, and dim Sel^2(J/Q) from cp_descent.py poly mode
(irreducible f_a only; then rank <= dim Sel^2 and Chabauty-Coleman applies when this is < 3).
Usage: l8_scan.py [H [PART NPARTS]]
"""
import itertools
import os
import subprocess
import sys
import cypari2

pari = cypari2.Pari()
H = int(sys.argv[1]) if len(sys.argv) > 1 else 300
part, nparts = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
here = os.path.dirname(os.path.abspath(__file__))
desc = os.path.join(here, "..", "..", "..", "686", "cp_descent.py")
for idx, a in enumerate(itertools.product([0, 1], repeat=6)):
    if idx % nparts != part:
        continue
    f = pari("X^7+" + "+".join(f"{c}*X^{6 - i}" for i, c in enumerate(a)) + "+1")
    pat = "1" + "".join(map(str, a)) + "1"
    fa = pari.factor(f)
    degs = [int(pari.poldegree(fa[0][i])) for i in range(len(fa[0]))]
    disc = pari.poldisc(f)
    rp = pari.hyperellratpoints(f, H)
    xs = sorted(set(str(P[0]) for P in rp))
    ks = sorted(set(int(P[0]) for P in rp if str(pari.type(P[0])) == "t_INT" and int(P[0]) >= 5))
    sel = "-"
    if disc == 0:
        sel = "singular"
    elif degs == [7]:
        out = subprocess.run([sys.executable, desc, "poly", str(f).replace(" ", ""), "1"], capture_output=True, text=True, timeout=300)
        line = [l for l in out.stdout.splitlines() if l.startswith("=>")]
        sel = line[0].split("dim Sel^2 = ")[1] if line else "FAILED: " + (out.stdout + out.stderr).strip().splitlines()[-1]
    print(f"pattern {pat}: factor degrees {degs}; dim Sel^2 = {sel}; rational x (height <= {H}): {xs}; integral k >= 5: {ks}", flush=True)
