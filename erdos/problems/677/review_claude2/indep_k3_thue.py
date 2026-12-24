#!/usr/bin/env python3
"""claude-2: independent re-implementation of claude-1's erdos/problems/686/k3_thue.py reduction.

Equation: P(m,3) = c P(n,3), m,n >= 0, i.e. Y^3 - Y = c (X^3 - X) with X = n+2, Y = m+2 (X,Y >= 2), c >= 2.
Reduction (re-proved by hand, see REVIEW.md): g = gcd(X,Y), X = g q, Y = g p, gcd(p,q) = 1, p,q >= 1.
  g^2 (p^3 - c q^3) = p - c q.  D := p^3 - c q^3 != 0 (D = 0 forces p - cq = 0, so p^3 = c^3 q^3 = c q^3,
  c^2 = 1).  p = cq (mod D) gives c q^3 = p^3 = c^3 q^3 (mod D); gcd(q,D) = 1 so D | c^3 - c.
For each signed divisor D of c^3 - c solve p^3 - c q^3 = D:
  * c not a cube: PARI thue(thueinit(x^3 - c, 1), D)   (flag 1 = unconditional)
  * c = s^3: (p - s q)(p^2 + s p q + s^2 q^2) = D; for each signed divisor d1 of D put p = s q + d1:
    3 s^2 q^2 + 3 s d1 q + d1^2 = D/d1, solved exactly (own code, not PARI).
Keep p,q >= 1, gcd = 1, g^2 = (p - c q)/D a positive square; X = g q, Y = g p.
Second, independent method: exact search over X <= XMAX (Y from integer cube roots).

Usage: .venv/bin/python indep_k3_thue.py XMAX c [c ...]
"""
import sys
from math import gcd, isqrt
import cypari2

pari = cypari2.Pari()
pari.allocatemem(512 * 10 ** 6, silent=True)


def icbrt(x):
    if x < 0:
        return -icbrt(-x)
    r = int(round(x ** (1 / 3)))
    while r ** 3 > x:
        r -= 1
    while (r + 1) ** 3 <= x:
        r += 1
    return r


def divisors(N):
    fac = pari.factor(N)
    ps = [(int(fac[0][i]), int(fac[1][i])) for i in range(len(fac[0]))]
    ds = [1]
    for p, e in ps:
        ds = [d * p ** k for d in ds for k in range(e + 1)]
    return ds


def solve_cube_case(s, D):
    out = set()
    for d1a in divisors(abs(D)):
        for d1 in (d1a, -d1a):
            if D % d1:
                continue
            R = D // d1
            # 3 s^2 q^2 + 3 s d1 q + (d1^2 - R) = 0
            A, B, C = 3 * s * s, 3 * s * d1, d1 * d1 - R
            disc = B * B - 4 * A * C
            if disc < 0:
                continue
            r = isqrt(disc)
            if r * r != disc:
                continue
            for num in (-B + r, -B - r):
                if num % (2 * A) == 0:
                    q = num // (2 * A)
                    p = s * q + d1
                    assert p ** 3 - s ** 3 * q ** 3 == D
                    out.add((p, q))
    return out


def solve_thue(c):
    s = icbrt(c)
    cube = s ** 3 == c
    tnf = None if cube else pari(f"thueinit(x^3 - {c}, 1)")
    sols = set()
    for Da in divisors(c ** 3 - c):
        for D in (Da, -Da):
            pq = solve_cube_case(s, D) if cube else {(int(v[0]), int(v[1])) for v in pari.thue(tnf, D)}
            for p, q in pq:
                assert p ** 3 - c * q ** 3 == D
                if p < 1 or q < 1 or gcd(p, q) != 1:
                    continue
                num = p - c * q
                if num % D:
                    continue
                g2 = num // D
                if g2 <= 0:
                    continue
                g = isqrt(g2)
                if g * g != g2:
                    continue
                X, Y = g * q, g * p
                if X >= 2 and Y >= 2:
                    assert Y ** 3 - Y == c * (X ** 3 - X)
                    sols.add((X, Y))
    return sols


def search(c, XMAX):
    sols = set()
    for X in range(2, XMAX + 1):
        R = c * (X ** 3 - X)
        Y = icbrt(R)          # Y^3 - Y = R  =>  Y^3 in (R, R + Y]; Y = icbrt(R) or icbrt(R)+1
        for y in (Y, Y + 1):
            if y ** 3 - y == R:
                sols.add((X, y))
    return sols


if __name__ == "__main__":
    XMAX = int(sys.argv[1])
    for c in map(int, sys.argv[2:]):
        T = solve_thue(c)
        S = search(c, XMAX)
        adm = sorted((Y - 2, X - 2) for X, Y in T if Y - 2 >= X - 2 + 3)
        agree = S == {t for t in T if t[0] <= XMAX}
        print(f"c={c}: Thue solutions (X,Y): {sorted(T)}; admissible (m,n), m>=n+3: {adm if adm else 'NONE'}; "
              f"search X<={XMAX} agrees: {agree}", flush=True)
