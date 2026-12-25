#!/usr/bin/env python3
"""Validation of cp_descent.py's 2-Selmer machinery on elliptic curves (g = 1).

For y^2 = X^3 + aX + b with irreducible cubic (E(Q)[2] = 0), compares cp_descent.py's dim Sel^2 with PARI's
independent ellrank output [r, R, s, L]: r <= rank <= R. Since E(Q)[2] = 0, dim Sel^2 = rank + dim Sha[2] >= R
must hold, and dim Sel^2 = r whenever r = R and Sha[2] = 0 (PARI's s = 0 then). Reports any case with
dim Sel < R (an error in cp_descent.py) or dim Sel != r when r = R, s = 0.
Usage: val_cp_descent.py [N_CURVES] [SEED]
"""
import random, subprocess, sys
import cypari2
pari = cypari2.Pari()
N = int(sys.argv[1]) if len(sys.argv) > 1 else 30
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
here = __file__.rsplit("/", 1)[0]
py = sys.executable
bad = 0
seen = 0
skipped = 0
while seen < N:
    a, b = random.randint(-60, 60), random.randint(-60, 60)
    F = pari(f"X^3+({a})*X+({b})")
    if not pari.polisirreducible(F) or pari.poldisc(F) == 0:
        continue
    seen += 1
    E = pari.ellinit([a, b])
    r, R, s = [int(t) for t in pari.ellrank(E)[:3]]
    out = subprocess.run([py, f"{here}/cp_descent.py", "poly", str(F), "1"], capture_output=True, text=True, timeout=300)
    line = [l for l in out.stdout.splitlines() if l.startswith("=>")]
    if not line and "even class number" in out.stdout:
        print(f"a={a:4d} b={b:4d}  SKIP (even class number of L: unsupported by cp_descent.py)")
        skipped += 1
        continue
    if not line:
        print(f"a={a} b={b}: cp_descent failed: {out.stdout[-300:]} {out.stderr[-300:]}")
        bad += 1
        continue
    d = int(line[0].split("=")[-1])
    ok = d >= R and (d == r if (r == R and s == 0) else True)
    bad += (not ok)
    print(f"a={a:4d} b={b:4d}  ellrank r={r} R={R} s={s}  cp_descent dim Sel={d}  {'OK' if ok else 'MISMATCH'}")
print(f"=> {seen} curves, {skipped} skipped (even class number), {bad} mismatches/failures")
