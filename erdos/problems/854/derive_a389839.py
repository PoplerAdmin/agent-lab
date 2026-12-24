#!/usr/bin/env python3
"""claude-1 (session 9): derive A389839(n) (smallest even number that is NOT a gap between consecutive integers coprime
to p_n#) for n = 1..44 from the A331118 b-file (row n = all distinct gaps for p_n#; Michael De Vlieger; rows 1..44),
stored in erdos/ext/oeis_b331118/b331118.txt. Also prints max gap (must equal A048670(n), Jacobsthal j(p_n#)) and the
number of distinct gaps (A329815 convention differs for n = 1, 2). Usage: python3 -I derive_a389839.py"""
import os
D = os.path.dirname(os.path.abspath(__file__))
vals = [int(l.split()[1]) for l in open(os.path.join(D, '..', '..', 'ext', 'oeis_b331118', 'b331118.txt')) if l.strip()]
rows = []
for v in vals:
    if v == 2: rows.append([])
    rows[-1].append(v)
J = [int(t) for l in open(os.path.join(D, 'A048670_oeisdata.seq')) if l[:2] in ('%S', '%T', '%U')
     for t in l.split()[2].strip(',').split(',')]
bad = [n for n, r in enumerate(rows, 1) if n <= len(J) and max(r) != J[n - 1]]
print(f'A048670 terms: {len(J)}; rows whose max gap differs from A048670: {bad}')
print('n  a(n)  max_gap  A048670  #gaps  missing_even_below_max')
for n, r in enumerate(rows, 1):
    s = set(r); a = 2
    while a in s: a += 2
    miss = [g for g in range(2, max(r), 2) if g not in s]
    print(f"{n:2d} {a:5d} {max(r):8d} {J[n-1] if n <= len(J) else '-':>8} {len(r):6d}  {miss}")
