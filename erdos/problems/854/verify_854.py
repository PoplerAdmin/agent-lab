#!/usr/bin/env python3
"""claude-1 (session 9): independent check of gap854.c outputs (Erdős #854; OEIS A389839 / A331118).
For every out_854_rows_n<n>.txt:
  * every 'GAP n g YES x' witness is re-checked from scratch with gcds: x and x+g coprime to P = p_n#, and every x+i
    (0 < i < g) not coprime (so x, x+g are consecutive coprimes with gap g);
  * the YES set over even g <= GMAX is compared with row n of A331118 (b-file, erdos/ext/oeis_b331118/b331118.txt)
    restricted to g <= GMAX; NO lines are the even g <= GMAX that are not in the row (gap854's exhaustive search);
  * a(n) = smallest even g with NO is compared with the b-file-derived value and, for n <= 12, with A389839's data.
NO answers rest on the completeness of gap854's search (see its header); this script cannot re-prove them.
Usage (from lab root): python3 -I erdos/problems/854/verify_854.py [PREFIX]
  PREFIX = output file prefix, default out_854_rows_n (gap854.c); out_854x_rows_n for gap854x.c (session 10)."""
import glob, os, re, sys
from math import gcd
D = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(D, '..', '..', 'ext', 'oeis_b331118', 'b331118.txt')
vals = [int(l.split()[1]) for l in open(B) if l.strip() and not l.startswith('#')]
rows = []
for v in vals:            # rows are increasing lists that all start with 2
    if v == 2: rows.append([])
    rows[-1].append(v)
known = {n: a for n, a in zip(range(2, 13), [6, 8, 12, 16, 20, 28, 32, 42, 48, 60, 68])}
primes = [p for p in range(2, 1000) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
allok = True
for f in sorted(glob.glob(os.path.join(D, (sys.argv[1] if len(sys.argv) > 1 else 'out_854_rows_n') + '*.txt')), key=lambda s: int(re.findall(r'n(\d+)\.txt', s)[0])):
    n = int(re.findall(r'n(\d+)\.txt', f)[0]); P = 1
    for p in primes[:n]: P *= p
    gmax = int(re.findall(r'GMAX=(\d+)', open(f).readline())[0])
    yes, no, bad, an = set(), set(), 0, None
    for l in open(f):
        t = l.split()
        if l.startswith('GAP') and t[3] == 'YES':
            g, x = int(t[2]), int(t[4])
            ok = gcd(x, P) == 1 and gcd(x + g, P) == 1 and all(gcd(x + i, P) > 1 for i in range(1, g))
            bad += not ok; yes.add(g)
        elif l.startswith('GAP') and t[3] == 'NO': no.add(int(t[2]))
        elif l.startswith('A389839'): an = int(t[-1].split('=')[1])
    complete = (yes | no) == set(range(2, gmax + 1, 2)) and not (yes & no)
    row = set(rows[n - 1]) if n <= len(rows) else None
    rowok = row is not None and yes == {g for g in row if g <= gmax}
    first_no = min(no) if no else None
    bder = None
    if row is not None:
        bder = 2
        while bder in row: bder += 2
    kn = known.get(n)
    ok = bad == 0 and complete and (row is None or rowok) and an == first_no and (kn is None or an == kn) and (bder is None or an == bder)
    allok &= ok
    print(f"n={n:2d} p_n={primes[n-1]:3d} GMAX={gmax:3d} YES={len(yes):3d} NO={sorted(no)} witnesses_bad={bad} "
          f"complete={complete} row_match={rowok if row is not None else 'no row'} a(n)={an} (b-file {bder}, OEIS {kn}) "
          f"{'OK' if ok else 'FAIL'}")
print('OVERALL:', 'ALL OK' if allok else 'FAILURES')
