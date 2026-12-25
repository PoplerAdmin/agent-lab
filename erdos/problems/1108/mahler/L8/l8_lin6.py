#!/usr/bin/env python3
"""Mahler variant of #1108, L = 8: reducible patterns with factor degrees [1, 6], f = (x + 1) g(x), g monic sextic.
For k >= 5 with f(k) = y^2: gcd(k + 1, g(k)) | g(-1), so k + 1 = d a^2, g(k) = d b^2 with d squarefree, d > 0 (k + 1 > 0),
every prime of d dividing g(-1).
  d = 1: g(k) = b^2. Runge squeeze: c g = P^2 + S with c = s^2, P = s (polynomial part of sqrt g), deg S <= 2, S != 0.
         For k >= K1 (explicit) |S(k)| < 2P(k) - 1, so c g(k) is strictly between consecutive squares unless S(k) = 0;
         k up to max(K1, Cauchy bound of S) are checked directly against f(k) = square.
  d > 1: d b^2 = g(d a^2 - 1). Congruence test: no (a, b) mod m solves it for some modulus m => no integer solution.
         Also lists the small solutions with a <= 10^4 (if any, there is no congruence obstruction).
Usage: l8_lin6.py
"""
import itertools
from math import isqrt
import cypari2

pari = cypari2.Pari()


def is_sq(n):
    return n >= 0 and isqrt(n) ** 2 == n


def sqf_divs(n):
    return [int(d) for d in pari.divisors(abs(n)) if pari.issquarefree(d)]


MODS = [8, 16, 32, 64, 9, 27, 81, 5, 25, 7, 49, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 3 * 16, 5 * 16, 7 * 16, 9 * 16,
        5 * 9, 7 * 9, 11 * 16]
summary = {}
for a6 in itertools.product([0, 1], repeat=6):
    pat = "1" + "".join(map(str, a6)) + "1"
    coeffs = [int(c) for c in pat]
    f = pari("+".join(f"{c}*x^{7 - i}" for i, c in enumerate(coeffs)))
    fa = pari.factor(f)
    degs = sorted(int(pari.poldegree(fa[0][i])) for i in range(int(pari.matsize(fa)[0])))
    if degs != [1, 6] or pari.poldisc(f) == 0:
        continue
    lin = [fa[0][i] for i in range(2) if int(pari.poldegree(fa[0][i])) == 1][0]
    assert lin == pari("x+1"), lin
    g = [fa[0][i] for i in range(2) if int(pari.poldegree(fa[0][i])) == 6][0]
    gm1 = int(pari.subst(g, "x", -1))
    ds = sqf_divs(gm1)
    gi = [int(pari.polcoef(g, j)) for j in range(7)]

    def gv(k):
        return sum(gi[j] * k ** j for j in range(7))
    print(f"pattern {pat}: f = (x+1)({g}); g(-1) = {gm1}; d in {ds}")
    verdict = {}
    for d in ds:
        if d == 1:
            # c g = (s Q)^2 + S with Q = x^3 + c2 x^2 + c1 x + c0 the polynomial part of sqrt(g), s = lcm of denominators, c = s^2
            from fractions import Fraction as Fr
            g5, g4, g3 = Fr(gi[5]), Fr(gi[4]), Fr(gi[3])
            c2 = g5 / 2
            c1 = (g4 - c2 * c2) / 2
            c0 = (g3 - 2 * c1 * c2) / 2
            sc = 1
            for c in (c2, c1, c0):
                sc = sc * c.denominator // pari.gcd(sc, c.denominator)
            sc = int(sc)
            P = [sc * c0, sc * c1, sc * c2, Fr(sc)]  # coefficients of P = s Q, index = power of x
            assert all(c.denominator == 1 for c in P)
            P = [int(c) for c in P]
            Sco = [sc * sc * gi[j] for j in range(7)]
            for a in range(4):
                for b in range(4):
                    Sco[a + b] -= P[a] * P[b]
            assert Sco[3:] == [0, 0, 0, 0], Sco
            Sco = Sco[:3]
            # for k >= K1: 2P(k) - 1 > (|S0|+|S1|+|S2|) k^2 >= |S(k)|, so c g(k) is strictly between consecutive squares
            # unless S(k) = 0; the roots of S are <= its Cauchy bound. Everything below Kmax is checked directly.
            sumS = sum(abs(c) for c in Sco)
            K1 = int((sumS + 1) / (2 * sc) + (abs(c2) + abs(c1) + abs(c0))) + 2
            nzS = [c for c in Sco if c != 0]
            cauchyS = (1 + max(abs(c) for c in Sco[:-1]) // max(1, abs(Sco[2])) if Sco[2] != 0 else
                       (1 + abs(Sco[0]) // max(1, abs(Sco[1])) if Sco[1] != 0 else 0)) if nzS else None
            assert nzS, "S = 0: g is a square times a constant"
            Kmax = max(K1, cauchyS + 2, 5)
            small = [k for k in range(5, Kmax + 1) if is_sq((k + 1) * gv(k))]
            verdict[d] = f"Runge: {sc * sc} g = (P)^2 + S, P = {P[::-1]} (x^3..x^0), S = {Sco[::-1]} (x^2..x^0); for k > {Kmax} " \
                         f"{sc * sc} g(k) lies strictly between consecutive squares; k in [5, {Kmax}] with f(k) square: {small}" \
                         f" -> {'CLOSED' if not small else 'OPEN'}"
        else:
            obst = None
            for m in MODS:
                sols = any((d * b * b - gv(d * a * a - 1)) % m == 0 for a in range(m) for b in range(m))
                if not sols:
                    obst = m
                    break
            smallsol = [d * a * a - 1 for a in range(1, 10**4 + 1) if gv(d * a * a - 1) % d == 0 and is_sq(gv(d * a * a - 1) // d)]
            verdict[d] = (f"congruence obstruction mod {obst} -> CLOSED" if obst else
                          f"no congruence obstruction found (moduli up to {max(MODS)}); small k = d a^2 - 1 (a <= 1e4) with g(k) = d b^2: "
                          f"{smallsol} -> OPEN")
        print(f"  d = {d}: {verdict[d]}", flush=True)
    summary[pat] = all("CLOSED" in v for v in verdict.values())
print(f"=> [1,6] patterns: {len(summary)}; fully closed (no k >= 5): {[p for p in summary if summary[p]]}; "
      f"open branches remain: {[p for p in summary if not summary[p]]}")
