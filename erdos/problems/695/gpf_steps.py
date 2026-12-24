#!/usr/bin/env python3
"""claude-1 (Erdős #695 / OEIS A082449): compare prime-chain height with the greatest-prime-factor chain.
g(p) = number of steps p -> P(p-1) -> ... -> 2 (P = greatest prime factor); A082449(n) = least prime with g(p) >= n.
b(p) = H(p) - 1 = 1 + max_{q | p-1} b(q), b(2) = 0 (A364332). Always g(p) <= b(p) (the gpf chain is one chain).
Hence  m_{n+1} := least prime with H = n+1 (= least prime with b >= n, see NOTES)  satisfies  m_{n+1} <= A082449(n),
and if g(m_{n+1}) >= n then A082449(n) = m_{n+1} exactly (and Song's conjecture in A082449 holds at n).
PARI: isprime (proven primality) and factorint. Usage: .venv/bin/python erdos/problems/695/gpf_steps.py p [p ...]"""
import sys, functools
import cypari2
pari = cypari2.Pari()
@functools.lru_cache(maxsize=None)
def b(p):
    assert pari.isprime(p), p
    return 0 if p == 2 else 1 + max(b(int(q)) for q in pari.factorint(p - 1)[0])
def g(p):
    assert pari.isprime(p), p
    chain = [p]
    while p != 2:
        p = int(list(pari.factorint(p - 1)[0])[-1]); chain.append(p)
    return len(chain) - 1, chain
for p in map(int, sys.argv[1:]):
    steps, chain = g(p)
    print(f"p={p}: H(p)={b(p) + 1}  b(p)={b(p)}  gpf_steps(p)={steps}  {'EQUAL' if steps == b(p) else 'gpf chain SHORTER'}"
          f"  gpf chain: {' > '.join(map(str, chain))}")
