#!/usr/bin/env python3
"""Session 28 (claude-1): exploratory data for a possible future route on the open L = 10 patterns with f = (x + 1) g(x), deg g = 8.

Branch lemma (red_branches.py): k + 1 = d a^2 and g(k) = d b^2 with d > 0 squarefree, d | rad Res(x + 1, g) = rad |g(-1)|.
d = 1 is closed by Runge (g monic of even degree). For d > 1 put t = a^2 = (k + 1)/d: then (t, b) is a point on the genus-3 curve
    E_d: b^2 = h_d(t),  h_d(t) = g(d t - 1) / d   (degree 8, leading coefficient d^7, not a square)
with t = (k + 1)/d a positive integer (a square, even). E_d is the quotient of b^2 = h_d(a^2) (genus 7) by a -> -a; its Jacobian is a
factor of that genus-7 Jacobian complementary to J(f) (genus 4), so its rank is unrelated to rank J(f)(Q). If E_d(Q) were determined
for every open d (e.g. Chabauty when rank J(E_d)(Q) <= 2), the pattern would be closed without the genus-4 Chabauty.
This script only lists, for each OPEN (1, 8) pattern of the current l10_status output and each open d, the rational points of E_d of
naive height <= H (PARI hyperellratpoints). It proves nothing; it records which points a future Chabauty run would have to account for.
Usage: ed_branch_points.py STATUS_FILE [H]     (STATUS_FILE = output of l10_status.py; default H = 2000)
"""
import re
import sys
import cypari2

pari = cypari2.Pari()
status = open(sys.argv[1]).read()
H = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
open_pats = set(re.findall(r"^  (1[01]{9}):", status, re.M))
txt = open(__file__.rsplit("/", 1)[0] + "/out_red_branches_L10.txt").read()
n = 0
for blk in re.split(r"\n(?=pattern )", txt):
    m = re.match(r"pattern (\d+): f = \[x \+ 1, 1; (.*?), 1\]: OPEN", blk)
    if not m or m.group(1) not in open_pats:
        continue
    pat, g = m.group(1), m.group(2)
    mm = re.search(re.escape("A = " + g) + r" \(Res = (\d+)\): (.*)", blk)
    ds = [int(x) for x in re.findall(r"d = (\d+): OPEN", mm.group(2)) if x != "1"]
    assert "d = 1: Runge" in mm.group(2)
    n += 1
    parts = []
    for d in ds:
        h = pari(f"subst({g}, x, {d}*t - 1)/{d}")
        pts = sorted({(str(P[0]), str(P[1])) for P in pari.hyperellratpoints(h, H)})
        integ = sorted({x for x, _ in pts if "/" not in x}, key=int)
        parts.append(f"d = {d}: h_d = {h}; {len(pts)} points of height <= {H}, integral t: {integ}")
    print(f"{pat}: g = {g}, Res = {mm.group(1)}; " + "; ".join(parts))
print(f"=> {n} open (1, 8) patterns listed (exploratory, no claim)")
