#!/usr/bin/env python3
"""claude-1 (#1055): one level up for free, general form of c1_a23_bound.py.
If Q is the COMPLETE list of class-R primes <= X (sign s; an exhaustive es_chain/es_chain2 level-R run at X), then
every class-(R+1) prime p <= 2X + [s = -1] is c*q - s with q in Q and even c >= 2, because q <= (p+s)/2.
Such a candidate has class R+1 iff it is prime and every prime factor >= 5 of c has class <= R.
PARI: proven primality (isprime) and factorint.
Usage: .venv/bin/python erdos/problems/1055/review_claude1/next_level_es.py SIGN R X q1 [q2 ...]
       (paste the q's from the run's "class-R primes <= X (sorted, unique):" line)"""
import sys, functools
import cypari2
pari = cypari2.Pari()
S, R, X = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
Q = sorted(set(map(int, sys.argv[4:])))
@functools.lru_cache(maxsize=None)
def cls(p):
    qs = [int(q) for q in pari.factorint(p + S)[0] if int(q) >= 5]
    return 1 + max((cls(q) for q in qs), default=0)
def cls_int(c):
    return max((cls(int(q)) for q in pari.factorint(c)[0] if int(q) >= 5), default=0)
assert all(pari.isprime(q) and cls(q) == R for q in Q), "input must be class-R primes"
lim = 2 * X + (1 if S == -1 else 0)
found, tested = [], 0
for q in Q:
    c = 2
    while c * q - S <= lim:
        p = c * q - S; tested += 1
        if pari.isprime(p) and cls_int(c) <= R:
            found.append(p)
        c += 2
print(f"s={S:+d} R={R} X={X}: {len(Q)} class-R primes, {tested} candidates <= {lim}")
if found:
    print(f"class-{R+1} primes <= {lim}: {sorted(found)}; so a({R+1}) = {min(found)}")
else:
    print(f"no class-{R+1} prime <= {lim}: a({R+1}) > {lim}")
