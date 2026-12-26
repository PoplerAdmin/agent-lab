#!/usr/bin/env python3
"""Session 29 (claude-1): count reducible patterns closed through branch curves of RANK >= 1 (grrg torsion mode; run_branch_grrg.sh,
list branch_grrg_list.txt, outputs brg/), together with red_branches (Runge / obstructions) and branch_rank0 (rank-0 branch curves).

Branch lemma (red_branches.py / branch_rank0.py): f = A B, k >= 5 with f(k) a square forces A(k) = d a^2, B(k) = d b^2 for one
squarefree d | rad Res(A, B); the odd-degree one C of A, B (degree n) gives the integral point (X, Y) = (d k, d^((n+1)/2) c) on
M: Y^2 = d^n C(X/d), Y != 0. A pattern counts when, on ONE A-line of red_branches, every branch d is closed:
  - 'obstruction' (red_branches),
  - 'Runge ... Kmax = K' (red_branches) AND f(k) is not a square for 5 <= k <= K (rechecked here),
  - branch_rank0 says CLOSED for (pat, A, d), or
  - brg: for BOTH classes eps = 0, 1 the grrg run says '=> CLASS eps = e: every (rational|INTEGRAL) point of class e is in {inf} +
    [...] + Weierstrass [...]' AND its negative control says '=> CLASS eps = e: NOT decided', the list's M equals d^n C(X/d)
    (recomputed from the pattern and A), every listed point lies on M, and no listed point has X/d an integer >= 5.
Conditional on dim Sel^2 of the branch curves (red_descent), as all CLAIMED Chabauty decisions.
Usage: branch_grrg_harvest.py L   -> '=> P: EXCLUDED (...)' lines (save as out_branch_grrg_L<L>.txt; counted by l10/l12_status.py)
"""
import ast
import glob
import os
import re
import sys
from fractions import Fraction
from math import isqrt

import cypari2

pari = cypari2.Pari()
HERE = os.path.dirname(os.path.abspath(__file__))
L = int(sys.argv[1])
KMIN = int(os.environ.get("BRG_KMIN", "5"))  # negative control only: BRG_KMIN=1 must reject the d = 2 branch (point with k = 1)
RBF = f"{HERE}/out_red_branches_L10.txt" if L == 10 else f"{os.path.dirname(HERE)}/L12/out_red_branches_L12.txt"
x = pari("x")


def fpoly(pat):
    n = len(pat) - 1
    return sum(int(c) * x ** (n - i) for i, c in enumerate(pat))


rank0_closed = set()
selmer = {}  # (pat, A, d) -> certified dim Sel^2 of J(M) from branch_rank0's descent (BR line)
for fn in glob.glob(f"{HERE}/out_branch_rank0_L{L}_d*.txt") + glob.glob(f"{HERE}/out_branch_rank0_L{L}_d*.txt.tmp"):
    for line in open(fn):
        if line.startswith("BR "):
            p = [t.strip() for t in line[3:].split("|")]
            if "CLOSED" in p[-1] and not fn.endswith(".tmp"):
                rank0_closed.add((p[0], p[1][4:], int(p[2][4:])))
            ms = len(p) > 5 and re.search(r"dim Sel\^2 = (\d+), dim J\[2\] = (\d+)", p[5])
            if ms:
                selmer[(p[0], p[1][4:], int(p[2][4:]))] = int(ms.group(1))

brg = {}  # (pat, A, d) -> (ok, note)
lines_ = [ln for lst in sorted(glob.glob(f"{HERE}/branch_grrg_list*.txt")) for ln in open(lst)]
for line in lines_:
    if line.startswith("#") or not line.strip():
        continue
    pat, LL, A, d, M, gens, primes, dr0, dr1 = line.rstrip("\n").split("\t")[:9]
    if int(LL) != L:
        continue
    d = int(d)
    f, Ap = fpoly(pat), pari(A)
    Bp = f / Ap
    assert str(pari.type(Bp)) == "t_POL", f"{A} does not divide f({pat})"
    C = Ap if int(pari.poldegree(Ap)) % 2 else Bp
    n = int(pari.poldegree(C))
    Mexp = pari.subst(d ** n * pari.subst(C, "x", pari("X") / d), "X", pari("X"))
    if pari(M) != Mexp:
        brg[(pat, A, d)] = (False, f"M mismatch: list {M}, expected {Mexp}")
        continue
    pts, ok, note = [], True, []
    if dr1 == "-":  # irreducible M (J(Q)[2] = 0): one grrg run; decided C(Q) or INTEGRAL points, control NOT decided
        o, c = f"{HERE}/brg/out_grrg_{pat}_d{d}.txt", f"{HERE}/brg/out_negctl_grrg_{pat}_d{d}.txt"
        txt = open(o).read() if os.path.exists(o) else ""
        mo = (re.search(r"^=> C\(Q\) = \{inf\} \+ (\[.*?\]) \(conditional", txt, re.M) or
              re.search(r"^=> INTEGRAL POINTS: every point of C with x in Z is in (\[.*?\]) \(conditional", txt, re.M))
        mc = os.path.exists(c) and re.search(r"^=> NOT decided", open(c).read(), re.M)
        if not (mo and mc):
            ok = False
            note.append(f"{'decided' if mo else 'not decided'}, control {'NOT decided' if mc else 'missing/decided'}")
        else:
            pts = ast.literal_eval(mo.group(1))
    for e in ((0, 1) if dr1 != "-" else ()):
        o, c = f"{HERE}/brg/out_grrg_{pat}_d{d}_e{e}.txt", f"{HERE}/brg/out_negctl_grrg_{pat}_d{d}_e{e}.txt"
        mo = os.path.exists(o) and re.search(
            rf"^=> CLASS eps = {e}: every (?:rational|INTEGRAL) point of class {e} is in \{{inf\}} \+ (\[.*?\]) \+ Weierstrass (\[.*?\])",
            open(o).read(), re.M)
        mc = os.path.exists(c) and re.search(rf"^=> CLASS eps = {e}: NOT decided", open(c).read(), re.M)
        if not (mo and mc):
            ok = False
            note.append(f"e{e}: {'decided' if mo else 'not decided'}, control {'NOT decided' if mc else 'missing/decided'}")
            continue
        pts += ast.literal_eval(mo.group(1)) + ast.literal_eval(mo.group(2))
    if ok:  # grrg's decision is conditional on 'dim Sel^2 = S' (S = number of generators + dim J[2]): must equal the certified descent
        S_runs = set()
        for o in glob.glob(f"{HERE}/brg/out_grrg_{pat}_d{d}*.txt"):
            S_runs |= {int(v) for v in re.findall(r"^=> .*\(conditional on dim Sel\^2 = (\d+)", open(o).read(), re.M)}
        if (pat, A, d) not in selmer or S_runs != {selmer[(pat, A, d)]}:
            ok = False
            note.append(f"Selmer mismatch/missing: runs assume {sorted(S_runs)}, descent {selmer.get((pat, A, d))}")
    if ok:
        for X, Y in pts:
            X, Y = Fraction(X), Fraction(Y)
            if pari.subst(pari(M), "X", pari(f"{X.numerator}/{X.denominator}")) != pari(f"({Y.numerator}/{Y.denominator})^2"):
                ok = False
                note.append(f"point ({X}, {Y}) not on M: BUG")
            k = X / d
            if k.denominator == 1 and k >= KMIN:
                ok = False
                note.append(f"point with k = {k} >= {KMIN}")
        note.append(f"H(Q) affine points {sorted(set(pts))}, k = X/{d}: {sorted(set(str(Fraction(X) / d) for X, Y in pts))}")
    brg[(pat, A, d)] = (ok, "; ".join(note))

cur, f = None, None
excl = []
for line in open(RBF):
    m = re.match(r"pattern (\d+): f = .*: (OPEN|EXCLUDED)", line)
    if m:
        cur = m.group(1) if m.group(2) == "OPEN" else None
        continue
    if line.startswith("pattern"):
        cur = None
        continue
    m = re.match(r"\s+A = (.*?) \(Res = (\d+)\): (.*)$", line)
    if not (cur and m):
        continue
    A, items = m.group(1), m.group(3)
    ds = re.findall(r"d = (\d+): ([^;]*)", items)
    if not any((cur, A, int(d)) in brg for d, s in ds):
        continue
    why, ok, kmax = [], True, 4
    for d, s in ds:
        d = int(d)
        if s.startswith("obstruction"):
            why.append(f"d = {d}: {s.strip()}")
        elif s.startswith("Runge"):
            kmax = max(kmax, int(re.search(r"Kmax = (\d+)", s).group(1)))
            why.append(f"d = {d}: Runge")
        elif (cur, A, d) in rank0_closed:
            why.append(f"d = {d}: rank-0 branch curve")
        elif (cur, A, d) in brg and brg[(cur, A, d)][0]:
            why.append(f"d = {d}: grrg on the branch curve (rank < genus), decided with NOT-decided control(s) ({brg[(cur, A, d)][1]})")
        else:
            ok = False
            why.append(f"d = {d}: OPEN" + (f" (brg: {brg[(cur, A, d)][1]})" if (cur, A, d) in brg else ""))
    fp = fpoly(cur)
    small = [k for k in range(5, kmax + 1) if isqrt(int(pari.subst(fp, "x", k))) ** 2 == int(pari.subst(fp, "x", k))]
    if small:
        ok = False
        why.append(f"f(k) square at k = {small}")
    print(f"{cur} | A = {A} | " + " | ".join(why))
    if ok:
        excl.append(cur)
        print(f"=> {cur}: EXCLUDED (conditional on dim Sel^2 of the branch curves; A = {A}; direct check k in [5, {kmax}]: no square)")
print(f"=> {len(set(excl))} L = {L} patterns excluded by branch_grrg_harvest.py")
