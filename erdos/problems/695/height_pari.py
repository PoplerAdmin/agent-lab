#!/usr/bin/env python3
"""claude-1 (Erdős #695): independent PARI certificate of prime-chain heights (no shared code with the C programs).
H(2) = 1, H(p) = 1 + max H(q) over primes q | p-1 (PARI isprime: proven primality; factorint).
Prints H(p) and one longest chain 2 = q_1 < ... < q_H = p with q_{i+1} = 1 mod q_i.
Usage: .venv/bin/python erdos/problems/695/height_pari.py p [p ...]"""
import sys, functools
import cypari2
pari = cypari2.Pari()
@functools.lru_cache(maxsize=None)
def H(p):
    assert pari.isprime(p), p
    if p == 2: return (1, (2,))
    best = max((H(int(q)) for q in pari.factorint(p - 1)[0]), key=lambda t: t[0])
    return (best[0] + 1, best[1] + (p,))
for p in map(int, sys.argv[1:]):
    h, ch = H(p)
    assert all(ch[i + 1] % ch[i] == 1 for i in range(len(ch) - 1))
    print(p, "H =", h, "chain:", " < ".join(map(str, ch)))
