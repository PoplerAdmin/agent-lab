#!/usr/bin/env python3
"""L = 10 Mahler patterns (claude-1, session 22): for every 10-digit 0/1 pattern with first and last digit 1 (256 patterns),
f(x) = sum of x^i over the 1-digits (degree 9, genus 4 when squarefree). Runs ../red_descent.py (2-descent, any factorisation)
on y^2 = f(x): dim Sel^2, dim J(Q)[2], rank bounds, known rational points (height <= 300), and the integral x >= 5 among them
(= known primitive squares in base x with this digit pattern). Singular f (repeated factors) and even class numbers are
reported, not handled. Usage: l10_scan.py [first last] (pattern indices 0..255) -> stdout"""
import subprocess
import sys
import cypari2
pari = cypari2.Pari()
here = __file__.rsplit("/", 1)[0]
lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 255)
stats = {}
for idx in range(lo, hi + 1):
    mid = format(idx, "08b")
    pat = "1" + mid + "1"
    F = "+".join(f"X^{9 - i}" for i, c in enumerate(pat) if c == "1")
    f = pari(F)
    fa = pari.factor(f)
    degs = sorted(int(pari.poldegree(fa[0][i])) * int(fa[1][i]) ** 0 for i in range(int(pari.matsize(fa)[0])))
    mult = max(int(fa[1][i]) for i in range(int(pari.matsize(fa)[0])))
    pts = pari.hyperellratpoints(f, 300) if mult == 1 else []
    xs = sorted(set(str(P[0]) for P in pts))
    ints = [x for x in xs if pari(x).type() == "t_INT" and int(x) >= 5]
    if mult > 1:
        line = f"pattern {pat}: SINGULAR (repeated factor), factorisation {pari.factor(f)}"
        stats["singular"] = stats.get("singular", 0) + 1
    else:
        try:
            r = subprocess.run([sys.executable, f"{here}/../red_descent.py", F, "1", "100"], capture_output=True, text=True, timeout=300)
            out = r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            out = "TIMEOUT"
        res = [ln for ln in out.splitlines() if ln.startswith("=>")]
        if res:
            s = res[0]
            dsel = int(s.split("dim Sel^2 = ")[1].split(",")[0])
            t2 = int(s.split("dim J(Q)[2] = ")[1].split(";")[0])
            rr = s.split("; ")[1]
            line = f"pattern {pat}: factor degrees {degs}; dim Sel^2 = {dsel}; dim J[2] = {t2}; {rr}"
            key = f"rank_upper={dsel - t2}"
        else:
            why = "even class number" if "even class number" in out else ("TIMEOUT" if out == "TIMEOUT" else out.strip().splitlines()[-1][:100])
            line = f"pattern {pat}: factor degrees {degs}; descent not done ({why})"
            key = "no descent"
        stats[key] = stats.get(key, 0) + 1
    print(f"{line}; rational x (height <= 300): {xs}; integral x >= 5: {ints}", flush=True)
print(f"=> patterns {lo}..{hi}: {dict(sorted(stats.items()))}")
