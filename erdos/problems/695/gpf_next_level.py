#!/usr/bin/env python3
"""claude-1 (OEIS A082449): one gpf level up for free.
If L is the COMPLETE list of primes with g(p) = n up to X (an exhaustive es_gpf level-(n+1) run at X), then every prime p
with g(p) = n+1 and p <= 2X+1 is c*q + 1 with q = P(p-1) in L (q <= (p-1)/2 <= X), c even and every prime factor of
c <= q. This script tests all such candidates (PARI isprime = proven primality, factorint) and reports the least prime with
g = n+1 that is <= 2X+1 (then it is A082449(n+1)), or A082449(n+1) > 2X+1.
Usage: .venv/bin/python erdos/problems/695/gpf_next_level.py n X q1 [q2 ...]"""
import sys
import cypari2
pari = cypari2.Pari()
def g(p):
    s = 0
    while p != 2:
        p = int(list(pari.factorint(p - 1)[0])[-1]); s += 1
    return s
n = int(sys.argv[1]); X = int(sys.argv[2]); L = sorted(map(int, sys.argv[3:]))
assert all(pari.isprime(q) and g(q) == n for q in L), "input list must consist of primes with g = n"
lim = 2 * X + 1
found, tested = [], 0
for q in L:
    c = 2
    while c * q + 1 <= lim:
        p = c * q + 1; tested += 1
        if pari.isprime(p) and (c <= q or max(int(l) for l in pari.factorint(c)[0]) <= q):
            assert g(p) == n + 1
            found.append(p)
        c += 2
print(f"n={n} X={X}: {len(L)} primes with g=n, {tested} candidates c*q+1 <= {lim}")
if found:
    print(f"primes with g={n+1} <= {lim}: {sorted(found)}; so A082449({n+1}) = {min(found)}")
else:
    print(f"no prime with g={n+1} <= {lim}: A082449({n+1}) > {lim}")
