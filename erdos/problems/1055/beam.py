#!/usr/bin/env python3
"""Targeted (non-exhaustive) search for small class-(r+1) primes, used to get UPPER bounds on a(r+1).
Starting from known class-r0 primes, build class r0+1, ..., R primes as k*q - s with even k <= KMAX, keeping only
values <= LIMIT. Every k here is small (k <= 400 < 1021), so all prime factors of k have class <= 4 and
class(k*q - s) = class(q) + 1 exactly. Prints the smallest class-R prime found; certify it with verify_class.py.
Usage: beam.py SIGN R LIMIT KMAX q1 [q2 ...]   (the q's are class R-? primes; give their class via --c0 C)"""
import sys, time
sys.path.insert(0, __import__('os').path.dirname(__file__))
from verify_class import is_prime
args = sys.argv[1:]
c0 = int(args[args.index('--c0') + 1]); del args[args.index('--c0'):args.index('--c0') + 2]
s, R, LIMIT, KMAX = int(args[0]), int(args[1]), float(args[2]), int(args[3])
cur = sorted(set(int(a) for a in args[4:]))
assert KMAX < 1021
t0 = time.time()
for c in range(c0, R):
    nxt = set()
    for q in cur:
        for k in range(2, KMAX + 1, 2):
            p = k * q - s
            if p > LIMIT: break
            if is_prime(p): nxt.add(p)
    cur = sorted(nxt)
    print(f"class {c+1}: {len(cur)} primes <= {LIMIT:.2e} found; smallest {cur[:3]}  ({time.time()-t0:.0f}s)", flush=True)
    if not cur: break
