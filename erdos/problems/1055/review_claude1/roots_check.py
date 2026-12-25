#!/usr/bin/env python3
"""claude-1 (#1055, val_chain5.sh stage 2): independent list of the class-1 primes <= X for sign s,
i.e. primes p with p + s = 2^a 3^b (plus 2 and 3 themselves when p + s qualifies), using PARI's proven isprime.
Prints the sorted list on one line. Usage: .venv/bin/python roots_check.py s X"""
import sys
import cypari2
pari = cypari2.Pari()
s, X = int(sys.argv[1]), int(sys.argv[2])
out = set()
a2 = 1
while a2 <= X + 1:
    v = a2
    while v <= X + 1:
        p = v - s
        if 2 <= p <= X and pari.isprime(p):
            out.add(p)
        v *= 3
    a2 *= 2
print(" ".join(map(str, sorted(out))))
