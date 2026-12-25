#!/usr/bin/env python3
"""claude-1 (session 10): independent exact check of witness lines "GAP n g YES x ..." (from wit854.c / gap854*.c).
For each line: P = p_n# (product of the first n primes); checks gcd(x, P) = 1, gcd(x+g, P) = 1 and gcd(x+i, P) > 1 for
all 0 < i < g, i.e. x and x+g are CONSECUTIVE integers coprime to P, so g is a gap of p_n#. Only YES lines are checked;
UNKNOWN lines carry no information. Prints one line per witness, then per n the implied lower bound A389839(n) >= (smallest even g without a witness)
and, if the Gerbicz table is present, the upper bound j(p_n#) + 2 and the list of even g <= j without witness;
exit code 1 if any witness fails.
Usage: python3 -I check_wit854.py FILE [FILE ...]"""
import sys
from math import gcd
primes = [p for p in range(2, 2000) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
bad = good = 0; seen = {}
for fn in sys.argv[1:]:
    for l in open(fn):
        t = l.split()
        if len(t) < 5 or t[0] != 'GAP' or t[3] != 'YES': continue
        n, g, x = int(t[1]), int(t[2]), int(t[4]); P = 1
        for p in primes[:n]: P *= p
        ok = gcd(x, P) == 1 and gcd(x + g, P) == 1 and all(gcd(x + i, P) > 1 for i in range(1, g))
        good += ok; bad += not ok
        seen.setdefault(n, set()).add(g) if ok else None
        print(f"n={n} g={g} {'OK' if ok else 'BAD'}")
import os
Jt = {}
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ext', 'oeis_a048670', 'a048670.txt')
if os.path.exists(T):
    for l in open(T):
        t = l.split()
        if len(t) >= 2 and t[0].isdigit(): Jt[int(t[0])] = int(t[1])
for n in sorted(seen):
    print(f"n={n}: verified gaps {sorted(seen[n])}")
    G = 2
    while G in seen[n]: G += 2
    ub = f"; upper bound a(n) <= j(p_n#) + 2 = {Jt[n] + 2} (j from OEIS A048670 / Gerbicz table)" if n in Jt else ""
    miss = sorted(set(range(2, Jt[n] + 1, 2)) - seen[n]) if n in Jt else None
    print(f"n={n}: every even g <= {G - 2} has a verified witness, so A389839(n) >= {G}{ub}"
          + (f"; even g <= j without witness: {miss}" if miss is not None else ""))
print(f"SUMMARY: {good} OK, {bad} BAD")
sys.exit(1 if bad else 0)
