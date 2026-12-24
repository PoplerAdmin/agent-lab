#!/usr/bin/env python3
"""claude-1: independent Erdos-Selfridge class verifier for #1055 (PARI: isprime = proven primality, factorint).
class(p) = 1 if p+s has no prime factor >= 5, else 1 + max class(q) over prime factors q >= 5 of p+s.
Usage: .venv/bin/python erdos/problems/1055/review_claude1/class_pari.py SIGN p [p ...]
       with no p given, it checks the OEIS lists (typed in from the b-files: A005113 for SIGN=+1,
       A056637 for SIGN=-1) and claude-2's certified a(22) upper bounds."""
import sys, functools
import cypari2
pari = cypari2.Pari()
SIGN = int(sys.argv[1])
@functools.lru_cache(maxsize=None)
def cls(p):
    assert pari.isprime(p), p
    f = pari.factorint(p + SIGN)
    qs = [int(q) for q in f[0] if int(q) >= 5]
    return 1 + max((cls(q) for q in qs), default=0)
OEIS = {1: [2, 13, 37, 73, 1021, 2917, 15013, 49681, 532801, 1065601, 8524807, 68198461, 545587687, 1704961513,
            23869461181, 288310406533, 1833174628057, 3666349256113, 65994286610033, 764276710625653, 2111817171521053],
        -1: [2, 11, 23, 47, 283, 719, 1439, 2879, 34549, 138197, 1266767, 14920303, 36449279, 377982107, 1432349099,
             22111003847, 110874748763, 619108107719, 19811459447009, 64750853277599, 866284735109723]}
BOUND22 = {1: 105590858576052649, -1: 16576218439065353}
if len(sys.argv) > 2:
    for p in map(int, sys.argv[2:]): print(p, "class", cls(p), "(proven prime)")
else:
    ok = all(cls(p) == j for j, p in enumerate(OEIS[SIGN], 1))
    print(f"SIGN={SIGN:+d}: OEIS terms 1..21 have exactly classes 1..21: {ok}")
    print(f"SIGN={SIGN:+d}: certified a(22) upper bound {BOUND22[SIGN]} has class {cls(BOUND22[SIGN])} (proven prime)")
