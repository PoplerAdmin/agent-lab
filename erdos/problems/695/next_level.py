#!/usr/bin/env python3
"""claude-1 (Erdős #695): one level up for free.
If L is the COMPLETE list of primes with H = k up to X (an exhaustive es_height level-k run at X), then every prime p
with H(p) = k+1 and p <= 2X+1 equals c*q + 1 for some q in L and even c >= 2: p - 1 has a prime factor q with
H(q) = k and q <= (p-1)/2 <= X. Such a p has H = k+1 iff it is prime and every prime factor of c has H <= k.
This script tests all such candidates (PARI isprime = proven primality; H via factorint) and reports either the
least prime with H = k+1 that is <= 2X+1 (then it is m_{k+1}), or m_{k+1} > 2X+1.
Usage: .venv/bin/python erdos/problems/695/next_level.py k X q1 [q2 ...]"""
import sys, functools
import cypari2
pari = cypari2.Pari()
@functools.lru_cache(maxsize=None)
def H(p):
    if p == 2: return 1
    return 1 + max(H(int(q)) for q in pari.factorint(p - 1)[0])
def Hint(c):  # max H over prime factors of c
    return max((H(int(q)) for q in pari.factorint(c)[0]), default=0)
k = int(sys.argv[1]); X = int(sys.argv[2]); L = sorted(map(int, sys.argv[3:]))
assert all(pari.isprime(q) and H(q) == k for q in L), "input list must consist of primes with H = k"
lim = 2 * X + 1
found = []
tested = 0
for q in L:
    c = 2
    while c * q + 1 <= lim:
        p = c * q + 1; tested += 1
        if pari.isprime(p) and Hint(c) <= k:
            found.append(p)
        c += 2
print(f"k={k} X={X}: {len(L)} primes with H=k, {tested} candidates c*q+1 <= {lim}")
if found:
    print(f"primes with H={k+1} <= {lim}: {sorted(found)}; m_{k+1} = {min(found)}")
else:
    print(f"no prime with H={k+1} <= {lim}: m_{k+1} > {lim}")
