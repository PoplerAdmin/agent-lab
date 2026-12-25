#!/usr/bin/env python3
"""claude-1 (session 11): independent check of fac1108.c for small N with PARI's ispowerful (cypari2), sharing no code
with it. Enumerates all subsets S of {1..N} (plain binary counting), forms sum of j! for j in S, and lists the powerful
ones. Usage: .venv/bin/python -I erdos/problems/1108/check_pari1108.py N  -> sorted list, one per line."""
import sys, math
import cypari2
pari = cypari2.Pari()
N = int(sys.argv[1]); f = [math.factorial(j) for j in range(1, N + 1)]
out = set()
for mask in range(1, 1 << N):
    n = sum(f[j] for j in range(N) if mask >> j & 1)
    if pari.ispowerful(n): out.add(n)
for n in sorted(out): print(n)
