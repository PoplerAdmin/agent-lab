#!/usr/bin/env python3
"""Session 30 (claude-1): copy of l12_scan.py for the 614 IRREDUCIBLE L = 12 patterns (f of degree 11 irreducible over Q, genus 5,
J(Q)[2] = 0), never treated before. red_descent.py (RD_SCALE=4; class groups certified by bnfcertify inside red_descent) gives
dim Sel^2 = upper bound for rank J(Q); patterns with rank < 5 and enough known classes can go through grrg (no torsion: one run +
one control). Informational: no pattern is counted from this scan. ~1.5 s per curve in the first test (110100101101).
Cache: L12/scan_irr/rd_<pat>.txt (resumable; '## attempt finished' marks a finished attempt).
Usage: l12_irr_scan.py [TIMEOUT per descent, default 300] [PART NPARTS]
Output lines: 'SCAN <pat> | factors <degrees> | <descent summary> | known points'
"""
import os
import re
import subprocess
import sys

import cypari2

pari = cypari2.Pari()
HERE = os.path.dirname(os.path.abspath(__file__))
M_DIR = os.path.dirname(HERE)
PY = "/root/workspace/projects/agent-lab/.venv/bin/python"
TMO = int(sys.argv[1]) if len(sys.argv) > 1 else 300
PART, NP = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
openp = []
for b in range(1024):
    s_ = "1" + format(b, "010b") + "1"
    if pari.polisirreducible(pari("Pol([" + ",".join(s_) + "])")):
        openp.append(s_)
assert len(openp) == 614, len(openp)
os.makedirs(f"{HERE}/scan_irr", exist_ok=True)
X = pari("X")
for i, pat in enumerate(openp):
    if i % NP != PART:
        continue
    n = len(pat) - 1
    F = sum(int(c) * X ** (n - j) for j, c in enumerate(pat))
    fac = pari.factor(F)
    degs = sorted(int(pari.poldegree(fac[0][j])) for j in range(int(pari.matsize(fac)[0])))
    sqfree = all(int(fac[1][j]) == 1 for j in range(int(pari.matsize(fac)[0])))
    fn = f"{HERE}/scan_irr/rd_{pat}.txt"
    if not sqfree:
        print(f"SCAN {pat} | factors {degs} | singular (repeated factor): skipped", flush=True)
        continue
    if not (os.path.exists(fn) and "## attempt finished" in open(fn).read()):
        with open(fn + ".tmp", "w") as fo:
            try:
                rc = subprocess.run([PY, "-I", f"{M_DIR}/red_descent.py", str(F).replace(" ", ""), "1", "300"], stdout=fo,
                                    stderr=subprocess.STDOUT, env=dict(os.environ, RD_SCALE="4"), timeout=TMO).returncode
            except subprocess.TimeoutExpired:
                rc = 124
            fo.write(f"## attempt finished rc={rc}\n")
        os.replace(fn + ".tmp", fn)
    txt = open(fn).read()
    m = re.search(r"^=> F = [^:]*: (.*)$", txt, re.M)
    kp = re.search(r"known affine non-Weierstrass points \(height <= 300\): (\[.*?\])", txt)
    print(f"SCAN {pat} | factors {degs} | {m.group(1) if m else 'descent failed / timed out'} | known {kp.group(1) if kp else '?'}", flush=True)
print(f"=> scan part {PART}/{NP} done")
