#!/usr/bin/env python3
"""Consistency check (not a proof) for the decided Mahler curves (claude-1, session 22; gr2t curves added at the end of the session): search rational points of y^2 = f(x)
up to naive height H (PARI hyperellratpoints; a planted integral point of height 123457 is found iff H > 123457, checked
here) and compare the x-coordinates with the C(Q) claimed by the Chabauty runs (from the '=>' line of each output file).
Any extra point would refute a claim. Usage: check_bigheight.py [H]"""
import ast
import re
import sys
import cypari2
pari = cypari2.Pari()
pari.allocatemem(2 * 10**9)
H = int(float(sys.argv[1])) if len(sys.argv) > 1 else 10**7
a = 123457
t = pari.sqrtint(a**7) + 1
Fp = pari(f"X^7+{t * t - a ** 7}")
assert [str(P[0]) for P in pari.hyperellratpoints(Fp, a + 1)][:1] == [str(a)] and not pari.hyperellratpoints(Fp, a - 1)
print("planted-point control OK")
here = __file__.rsplit("/", 1)[0]
files = {
    "L8r2/out_gr2_{}.txt": ["10001011", "10010001", "10101011", "10110011", "11001011", "11001101", "11010001", "11110001", "11111101"],
    "L8r2/out_gr2_{}_L700.txt": ["10001001", "11101001"],
    "L8r2/out_gr2_{}.txt#s23": ["11011111"],
    "L8/out_gr1t_{}_p23.txt": ["10100001"],
    "L8/out_gr1t_{}.txt": ["10110111", "11101101", "11110011", "11111001"],
    "L6/out_gr1t_{}.txt": ["111001"],
    "L8r2/out_gr2t_{pat}_e{e}.txt": ["10001101", "11001111", "10011111", "10010011", "10110001", "11001001"],
    "L8/out_gr1_{}.txt": ["11000001", "10111001", "10101101", "11010101", "10100111", "11100011", "10001111"],
}
bad = 0
n = 0
for tmpl, pats in files.items():
    for pat in pats:
        if "{e}" in tmpl:  # gr2t: one output per class eps; the claimed C(Q) is the union and BOTH classes must be decided
            txts = [open(f"{here}/{tmpl.format(pat=pat, e=e)}").read() for e in (0, 1)]
            line = [ln for e, txt in enumerate(txts) for ln in txt.splitlines() if ln.startswith(f"=> CLASS eps = {e}: every")]
            if len(line) != 2:
                line = []
        else:
            txt = open(f"{here}/{tmpl.split('#')[0].format(pat)}").read()
            line = [ln for ln in txt.splitlines() if ln.startswith("=> C(Q)")]
        if not line:
            print(f"{pat}: no decided line in {tmpl.format(pat)}")
            bad += 1
            continue
        claimed = set()
        for ln in line:
            claimed |= set(x for x, y in ast.literal_eval(re.search(r"\+ (\[.*?\])", ln).group(1)))
            mW = re.search(r"Weierstrass (\[.*?\])", ln)
            if mW:
                claimed |= set(x for x, y in ast.literal_eval(mW.group(1)))
        F = pari("+".join(f"X^{len(pat) - 1 - i}" for i, c in enumerate(pat) if c == "1"))
        found = set(str(P[0]) for P in pari.hyperellratpoints(F, H))
        ok = found == claimed
        n += 1
        bad += not ok
        print(f"{pat}: claimed x {sorted(claimed)}; found up to height {H:.0e}: {sorted(found)} -> {'OK' if ok else 'EXTRA/MISSING POINTS'}", flush=True)
print(f"=> {n} decided curves checked up to height {H:.0e}: {bad} inconsistencies")
