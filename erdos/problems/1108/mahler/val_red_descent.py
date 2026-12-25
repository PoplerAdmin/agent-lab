#!/usr/bin/env python3
"""Validation of red_descent.py on elliptic curves y^2 = F(x), F a monic cubic, against PARI's ell2cover (an independent
implementation; #ell2cover(E) = dim Sel^2(E/Q), checked on y^2 = x^3 - x, 37a, x^3 + x^2 + x, x^3 - 2x, x^3 - 17x).
Mix of factorisation types: irreducible, (linear)(irreducible quadratic), three linear factors.
Usage: val_red_descent.py NCURVES [SEED]"""
import random
import subprocess
import sys
import cypari2

pari = cypari2.Pari()
n = int(sys.argv[1])
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
here = __file__.rsplit("/", 1)[0]
bad = 0
stats = {}
for it in range(n):
    kind = it % 3
    while True:
        if kind == 0:
            F = pari(f"X^3+({random.randint(-9, 9)})*X^2+({random.randint(-30, 30)})*X+({random.randint(-30, 30)})")
        elif kind == 1:
            F = pari(f"(X-({random.randint(-9, 9)}))*(X^2+({random.randint(-9, 9)})*X+({random.randint(-20, 20)}))")
        else:
            e = random.sample(range(-12, 13), 3)
            F = pari(f"(X-({e[0]}))*(X-({e[1]}))*(X-({e[2]}))")
        if pari.poldisc(F) == 0:
            continue
        nf = int(pari.matsize(pari.factor(F))[0])
        if (kind == 0 and nf == 1) or (kind == 1 and nf == 2) or kind == 2:
            break
    co = [pari.polcoef(F, i) for i in range(3)]
    E = pari.ellinit([0, co[2], 0, co[1], co[0]])
    ref = len(pari.ell2cover(E))
    out = subprocess.run([sys.executable, f"{here}/red_descent.py", str(F), str(it + 1), "50"], capture_output=True,
                         text=True, timeout=600)
    out = out.stdout + out.stderr
    line = [ln for ln in out.splitlines() if ln.startswith("=>")]
    if not line and "even class number" in out:
        stats["skipped (even h)"] = stats.get("skipped (even h)", 0) + 1
        continue
    if not line:
        print(f"{F}: red_descent FAILED: {out.splitlines()[-1:]}", flush=True)
        bad += 1
        continue
    mine = int(line[0].split("dim Sel^2 = ")[1].split(",")[0])
    ok = mine == ref
    bad += not ok
    stats[nf] = stats.get(nf, 0) + 1
    print(f"{F}: factors {nf}, red_descent dim Sel^2 = {mine}, #ell2cover = {ref}, {'OK' if ok else 'MISMATCH'}", flush=True)
print(f"=> {n} curves (by number of Q-factors: {stats}), mismatches/failures: {bad}")
