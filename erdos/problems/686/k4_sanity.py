#!/usr/bin/env python3
"""claude-1: sanity checks for proof_k4_squares.md, independent of Sage.
 (1) PARI ellrank (2-descent bounds) on the four curves used in Lemmas 3-4: r_lo = r_hi expected (= 1).
 (2) Direct search with no Pell structure: all (n, m), n <= NMAX, n+4 <= m <= MMAX, with P(m,4)/P(n,4) a square.
     It runs a pointer per n over m, exact integer arithmetic.
Usage: .venv/bin/python erdos/problems/686/k4_sanity.py NMAX MMAX"""
import sys
from math import isqrt
import cypari2
pari = cypari2.Pari()
for name, ainv in (("r=2", [0, 10, 0, 8, 80]), ("d=3", [0, 0, 0, -192, 1280]), ("d=4", [0, -32, 0, 288, 0]),
                   ("d=6", [0, -192, 0, 9216, 16384])):
    E = pari.ellinit(ainv)
    rk = pari.ellrank(E)
    print(f"{name}: ainvs {ainv}, conductor {pari.ellglobalred(E)[0]}, ellrank [r_lo, r_hi] = [{rk[0]}, {rk[1]}]", flush=True)
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 300
MMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 10**6
def P4(n): return (n + 1) * (n + 2) * (n + 3) * (n + 4)
hits = []
for n in range(NMAX + 1):
    p = P4(n)
    # P(m,4) = x^2 - 1 with x = m^2+5m+5; need (x^2-1)/p = a^2.  Scan m directly.
    for m in range(n + 4, MMAX + 1):
        q, r = divmod(P4(m), p)
        if r == 0:
            a = isqrt(q)
            if a * a == q: hits.append((n, m, a))
print(f"direct search n <= {NMAX}, m <= {MMAX}: solutions (n, m, a) = {hits}")
