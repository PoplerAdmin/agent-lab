#!/usr/bin/env python3
"""claude-1 (session 11): explicit form of the monotonicity lemma "gaps of p_{n-1}# are gaps of p_n#".
Given a witness x for gap g at p_{n-1}# (x, x+g coprime to P' = p_{n-1}#, every x+i with 0<i<g shares a factor with P'),
any x' = x + t P' keeps all of that modulo P'. Choose t in [0, q), q = p_n, with q not dividing x' and q not dividing x'+g:
x' runs through all residues mod q as t does (gcd(P', q) = 1), and only 2 residues are excluded, so q >= 3 always
leaves a choice. The inner offsets stay covered by the old primes, so x' witnesses g at p_n#.
Reads "GAP n g YES x" lines, writes "GAP n+1 g YES x' lifted-from n" lines (stdout). Lines are NOT trusted: the output
must be re-checked with check_wit854.py, which recomputes all gcds from scratch.
Usage: python3 -I lift_wit854.py FILE [FILE ...] > out"""
import sys
primes = [p for p in range(2, 2000) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
done = set()
for fn in sys.argv[1:]:
    for l in open(fn):
        t = l.split()
        if len(t) < 5 or t[0] != 'GAP' or t[3] != 'YES': continue
        n, g, x = int(t[1]), int(t[2]), int(t[4])
        if (n, g) in done: continue
        done.add((n, g))
        P = 1
        for p in primes[:n]: P *= p
        q = primes[n]
        for s in range(q):
            y = x + s * P
            if y % q and (y + g) % q: break
        print(f"GAP {n + 1} {g} YES {y} lifted-from {n}")
