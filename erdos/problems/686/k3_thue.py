#!/usr/bin/env python3
"""Erdős #686, k = 3: all solutions of P(m,3) = c P(n,3), P(a,3) = (a+1)(a+2)(a+3), for given c >= 2.

With Y = m+2 and X = n+2 the equation is Y^3 - Y = c (X^3 - X). Reduction (the same idea as the k=3
argument in laaielichter/erdos-677, there for c = 2): let g = gcd(X,Y), X = g q, Y = g p, gcd(p,q) = 1.
Then g^2 (p^3 - c q^3) = p - c q. If c is not a cube, D := p^3 - c q^3 != 0 (unless p = q = 0) and
D | p - c q, so p = c q (mod D). Then c q^3 = p^3 = c^3 q^3 (mod D), and gcd(q, D) = gcd(q, p^3) = 1, so
D | c^3 - c. Hence (p, q) solves one of finitely many Thue equations p^3 - c q^3 = D with D | c^3 - c,
and g^2 = (p - c q)/D. PARI `thue` with an unconditionally certified `thueinit(x^3 - c, 1)` lists every
solution of each equation. (If c = r^3 is a cube, p^3 - c q^3 = (p - r q)(p^2 + r p q + r^2 q^2) and
each factorisation of D gives a quadratic in q, solved exactly; D = 0 forces p = q = 0.) This yields every integer solution (X, Y) with X, Y != 0. Solutions with
X = 0 or Y = 0 are handled directly: then X^3 - X = 0 = Y^3 - Y.
Admissible for #686 means k = 3, n >= 0, m >= n+3, i.e. X >= 2 and Y >= X+3.
Usage: k3_thue.py c [c ...]      (lab venv with cypari2)
"""
import sys
from math import gcd, isqrt
import cypari2
pari = cypari2.Pari()
pari.allocatemem(512 * 10**6)

def divisors(n):
    n = abs(n); ds = set()
    for d in range(1, isqrt(n) + 1):
        if n % d == 0: ds.add(d); ds.add(n // d)
    return sorted(ds)

def is_cube(c):
    r = round(c ** (1 / 3))
    return any((r + e) ** 3 == c for e in (-1, 0, 1))

def cube_root(c):
    r = round(c ** (1 / 3))
    for e in (-1, 0, 1):
        if (r + e) ** 3 == c: return r + e
    return None

def thue_reducible(r, D):
    """all (p,q) with p^3 - r^3 q^3 = D, via (p - r q)(p^2 + r p q + r^2 q^2) = D, exact"""
    out = []
    for d1 in [d for d in divisors(D)] + [-d for d in divisors(D)]:
        if D % d1: continue
        d2 = D // d1
        # p = d1 + r q:  3 r^2 q^2 + 3 r d1 q + d1^2 - d2 = 0
        A, B, C = 3 * r * r, 3 * r * d1, d1 * d1 - d2
        disc = B * B - 4 * A * C
        if disc < 0: continue
        sd = isqrt(disc)
        if sd * sd != disc: continue
        for num in (-B + sd, -B - sd):
            if num % (2 * A) == 0:
                q = num // (2 * A); p = d1 + r * q
                if p ** 3 - r ** 3 * q ** 3 == D: out.append((p, q))
    return out

def solve(c):
    assert c >= 2
    r = cube_root(c)
    tnf = None if r is not None else pari(f"thueinit(x^3 - {c}, 1)")
    sols = set()
    for d in divisors(c ** 3 - c):
        for D in (d, -d):
            pairs = thue_reducible(r, D) if r is not None else [(int(pq[0]), int(pq[1])) for pq in pari.thue(tnf, D)]
            for p, q in pairs:
                if q == 0 or p == 0: continue          # X or Y = 0 handled separately
                if gcd(p, q) != 1: continue
                num = p - c * q
                if num % D: continue
                g2 = num // D
                if g2 <= 0: continue
                g = isqrt(g2)
                if g * g != g2: continue
                for s in (1, -1):
                    X, Y = s * g * q, s * g * p
                    assert Y ** 3 - Y == c * (X ** 3 - X)
                    sols.add((X, Y))
    return sols

def main():
    for c in map(int, sys.argv[1:]):
        sols = solve(c)
        pos = sorted((X, Y) for X, Y in sols if X >= 2 and Y >= 2)
        adm = [(X, Y) for X, Y in pos if Y >= X + 3]
        # brute-force sanity for small X
        bf = set()
        for X in range(2, 3000):
            T = c * (X ** 3 - X)
            Y = round(T ** (1 / 3)) if T > 0 else 0
            for y in (Y - 1, Y, Y + 1):
                if y >= 2 and y ** 3 - y == T: bf.add((X, y))
        assert {s for s in pos if s[0] < 3000} == bf, (c, pos, bf)
        print(f"c={c}: all solutions with X,Y >= 2: {pos}; admissible (m=Y-2, n=X-2, m>=n+3): "
              f"{[(Y - 2, X - 2) for X, Y in adm] or 'NONE'}", flush=True)

if __name__ == "__main__":
    main()
