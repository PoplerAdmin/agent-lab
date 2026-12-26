#!/usr/bin/env python3
"""Session 25 (claude-1): combine red_branches.py and quartic_branches.py branch by branch.
For a reducible squarefree pattern f and a sub-product A with deg A = 4 (B = f / A), every k >= 5 with f(k) a square lies on a
branch A(k) = d a^2, B(k) = d b^2 with d | rad(Res(A, B)) (header of red_branches.py). A branch is closed if EITHER
  - red_branches.py closed it (d = 1 Runge squeeze with direct check below its threshold, or a joint congruence obstruction
    mod M for the pair A(k), B(k)), read from out_red_branches_L<L>.txt (the same branch may be listed under A or under B = f / A),
  - or quartic_branches.py closed it (C_d: Y^2 = d A(X) has a rank-0 Jacobian, all its rational points are known, and none has
    integral X >= 5), read from out_quartic_branches_L<L>.txt.
A pattern is EXCLUDED if for some degree-4 A every branch d is closed (by either method).
Usage: combine_branches.py L  (reads L10/ or L12/ outputs; prints the patterns newly closed by the combination)."""
import os
import re
import sys

import cypari2

pari = cypari2.Pari()
L = int(sys.argv[1])
here = os.path.dirname(os.path.abspath(__file__))
d_out = here if L <= 10 else os.path.join(here, "..", f"L{L}")
rb = open(os.path.join(d_out if L != 6 and L != 8 else here, f"out_red_branches_L{L}.txt")).read()
qb = open(os.path.join(d_out, f"out_quartic_branches_L{L}.txt")).read()


def parse(txt, closed_word):
    """{pattern: {canonical A: (set of all d, set of closed d)}}"""
    out = {}
    for blk in re.split(r"^pattern ", txt, flags=re.M)[1:]:
        pat = blk[:L]
        for ln in blk.split("\n")[1:]:
            m = re.match(r"  A = (.*?) \(Res = (-?\d+)\): (.*)$", ln)
            if not m:
                continue
            A = str(pari(m.group(1)))
            alld, closed = set(), set()
            for it in re.split(r"; (?=d = \d+:)", m.group(3)):
                mm = re.match(r"d = (\d+): (.*)", it)
                d = int(mm.group(1))
                alld.add(d)
                if closed_word(mm.group(2)):
                    closed.add(d)
            out.setdefault(pat, {})[A] = (alld, closed)
    return out


red = parse(rb, lambda s: s.startswith("Runge") or s.startswith("obstruction"))
quart = parse(qb, lambda s: s.startswith("rank 0 (ellrank") or s.startswith("locally insoluble"))
red_ex = set(re.findall(r"'(\d+)'", re.search(r"EXCLUDED by Runge/congruence branches: (\[.*?\])", rb).group(1)))
q_ex = set(re.findall(r"'(\d+)'", re.search(r"EXCLUDED \(all branches.*?\): \d+: (\[.*?\])", qb).group(1)))
newly = []
for pat, As in sorted(quart.items()):
    n = len(pat) - 1
    f = pari("+".join(f"x^{n - i}" for i, c in enumerate(pat) if c == "1"))
    for A, (alld, cq) in As.items():
        Bc = str(f / pari(A))
        r = red.get(pat, {})
        cr = set()
        for key in (A, Bc):
            if key in r:
                assert r[key][0] == alld, (pat, A, r[key][0], alld)
                cr |= r[key][1]
        if cq | cr == alld:
            tag = "already (red_branches)" if pat in red_ex else "already (quartic)" if pat in q_ex else "NEW"
            print(f"pattern {pat}: all branches of A = {A} closed: quartic {sorted(cq)}, red_branches {sorted(cr)} of d in {sorted(alld)} [{tag}]")
            if tag == "NEW":
                newly.append(pat)
            break
print(f"=> L = {L}: patterns EXCLUDED only by the combination (branch-wise red_branches + quartic): {len(newly)}: {newly}")
