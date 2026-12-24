#!/usr/bin/env python3
"""Independent class verifier for Erdős problem #1055 (no code shared with the C++ search).

For each given prime p, recomputes its Erdős–Selfridge class from scratch by recursively factoring
p+s (s=+1 for the A005113 version, s=-1 for A056637) with Pollard rho and deterministic Miller-Rabin
(first 12 prime bases: deterministic for n < 3.18e23, Sorenson-Webster 2015), and prints the class and
the chain of maximal-class factors. This certifies that a reported prime HAS the stated class; minimality
(being the least such prime) rests on the exhaustive search (es_dfs.cpp / es_class.cpp).

Usage: verify_class.py SIGN p [p ...]      or      verify_class.py SIGN --oeis   (checks the known terms)
"""
import sys, math, random
from functools import lru_cache

BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)

def is_prime(n):
    if n < 2:
        return False
    for p in BASES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2; s += 1
    for a in BASES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

def rho(n):
    if n % 2 == 0:
        return 2
    while True:
        c = random.randrange(1, n); f = lambda x: (x * x + c) % n
        x = y = random.randrange(2, n); d = 1
        while d == 1:
            x = f(x); y = f(f(y)); d = math.gcd(abs(x - y), n)
        if d != n:
            return d

def factor(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n); return
    for p in (2, 3, 5, 7, 11, 13):
        if n % p == 0:
            out.append(p); factor(n // p, out); return
    d = rho(n)
    factor(d, out); factor(n // d, out)

SIGN = 1

@lru_cache(maxsize=None)
def cls(p):
    fs = []
    factor(p + SIGN, fs)
    best = 0
    for q in set(fs):
        if q >= 5:
            best = max(best, cls(q))
    return best + 1

def chain(p):
    out = [p]
    while cls(p) > 1:
        fs = []; factor(p + SIGN, fs)
        q = max((q for q in set(fs) if q >= 5), key=lambda q: (cls(q), q))
        out.append(q); p = q
    return out

OEIS = {1: [2, 13, 37, 73, 1021, 2917, 15013, 49681, 532801, 1065601, 8524807, 68198461, 545587687,
            1704961513, 23869461181, 288310406533, 1833174628057, 3666349256113, 65994286610033,
            764276710625653, 2111817171521053],  # A005113, terms 1..21 (b-file)
        -1: [2, 11, 23, 47, 283, 719, 1439, 2879, 34549, 138197, 1266767, 14920303, 36449279,
             377982107, 1432349099, 22111003847, 110874748763, 619108107719, 19811459447009,
             64750853277599, 866284735109723]}  # A056637, terms 1..21 (b-file)

def main():
    global SIGN
    SIGN = int(sys.argv[1])
    sys.setrecursionlimit(10000)
    if sys.argv[2] == '--oeis':
        ok = True
        for r, p in enumerate(OEIS[SIGN], 1):
            c = cls(p) if is_prime(p) else None
            ok &= c == r
            print(f"a({r}) = {p}: prime={is_prime(p)} class={c} {'OK' if c == r else 'MISMATCH'}")
        print("ALL TERMS HAVE THE STATED CLASS" if ok else "SOME TERMS FAIL")
        return
    for a in sys.argv[2:]:
        p = int(a)
        if not is_prime(p):
            print(f"{p}: NOT PRIME"); continue
        print(f"{p}: class {cls(p)}; chain {' <- '.join(map(str, chain(p)))}")

if __name__ == '__main__':
    main()
