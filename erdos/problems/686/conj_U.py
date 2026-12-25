#!/usr/bin/env python3
"""conj_U.py (claude-1, 2026-12-25 session 17): numerical test of Conjecture (U) for #686 k = 4.

(U_p): for a prime p >= 5, 4 T_p(v) + 5 is a perfect square for an integer v only when v = 1 or v = -1.
Why it matters: by the composition corollary (proof_k4_squares.md, Lemma on T_ab = T_a o T_b), a branch r is empty
whenever 4T_d(v)+5 is a square only for |v| <= 1 for some divisor d >= 2 of r, since v = T_{r/d}(s) >= s >= 5.
d = 3, 4 are proved (elliptic curves) and r = 2 is solved. Every other r has a prime factor p >= 5, so (U_p) for
all primes p >= 5 would give the COMPLETE classification: 2378^2 is the only 4-representable square.
v <= -2 never works (4T_p(v)+5 = 5 - 4T_p(|v|) < 0), and v = 0 gives 5. So we test 2 <= v <= V.
Method: QR sieve (4T_p(v)+5 must be a square mod q for primes 7 <= q < 400; exact tables over v mod q), then an exact
gmpy2 isqrt test of every survivor. Control: p = 1 (4v+5) and p = 2 (8v^2+1, Pell) must produce their known squares.
Usage: .venv/bin/python erdos/problems/686/conj_U.py V p1 p2 ...   (e.g. 10000000 5 7 11 13)"""
import sys, time
import numpy as np
import gmpy2
from gmpy2 import mpz

QS = [q for q in range(7, 400) if all(q % k for k in range(2, int(q ** 0.5) + 1))]


def tables(p):
    out = []
    for q in QS:
        v = np.arange(q, dtype=np.int64)
        t0, t1 = np.ones(q, dtype=np.int64), v.copy()
        for _ in range(p - 1):
            t0, t1 = t1, (2 * v * t1 - t0) % q
        val = (4 * (t1 if p >= 1 else t0) + 5) % q
        sq = np.zeros(q, dtype=bool)
        sq[(np.arange(q, dtype=np.int64) ** 2) % q] = True
        out.append((q, sq[val]))
    return out


def scan(p, V, chunk=1 << 22):
    tabs = tables(p)
    found, nsurv = [], 0
    for c0 in range(2, V + 1, chunk):
        v = np.arange(c0, min(V + 1, c0 + chunk), dtype=np.int64)
        for q, ok in tabs:
            v = v[ok[v % q]]
            if v.size == 0:
                break
        nsurv += v.size
        for x in v.tolist():
            val = 2 * gmpy2.lucasv(2 * x, 1, p) + 5          # 4 T_p(x) + 5, since V_p(2x, 1) = 2 T_p(x)
            if gmpy2.is_square(val):
                found.append(x)
    return found, nsurv


def main():
    V = int(sys.argv[1])
    t0 = time.time()
    f1, s1 = scan(1, 10 ** 5)
    f2, s2 = scan(2, 10 ** 6)
    exp1 = [x for x in range(2, 10 ** 5 + 1) if gmpy2.is_square(4 * x + 5)]
    exp2 = [x for x in range(2, 10 ** 6 + 1) if gmpy2.is_square(8 * x * x + 1)]
    print(f"control p=1 (4v+5), v<=1e5: {len(f1)} squares found, {len(exp1)} expected; p=2 (8v^2+1), v<=1e6: {f2} vs {exp2}",
          flush=True)
    assert f1 == exp1 and f2 == exp2
    for p in [int(a) for a in sys.argv[2:]]:
        f, ns = scan(p, V)
        print(f"p={p}: 2 <= v <= {V}: {ns} sieve survivors, squares 4T_p(v)+5 at v = {f}; {time.time() - t0:.1f}s", flush=True)


if __name__ == '__main__':
    main()
