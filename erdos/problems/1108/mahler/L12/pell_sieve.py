#!/usr/bin/env python3
"""Session 30 (claude-1): UNCONDITIONAL closure of the branches of a QUADRATIC factor by a sieve on Pell orbits.

Setting: f = q * h with q = X^2 + bX + c monic quadratic, positive definite (disc < 0), h = f / q (any factorisation). For an integral
k with f(k) = y^2: gcd(q(k), h(k)) | Res(q, h), so q(k) = d a^2 and h(k) = d b^2 with d > 0 squarefree, d | Res(q, h). With X = 2k + b:
X^2 - D a^2 = Delta, D = 4d, Delta = b^2 - 4c < 0.
- d = 1 (D square): (X - 2a)(X + 2a) = Delta has finitely many solutions; each k is tested directly (h(k) a perfect square).
- d > 1: every integral solution is (X + a w) = s * gamma * eps^n (w = sqrt(D), s = +-1, n in Z), gamma from PARI qfbsolve(Qfb(1,0,-D),
  Delta, 3) (all solutions up to proper automorphs) and eps the fundamental unit of Z[w] of norm 1 (quadunit(4D), squared if its norm
  is -1). Validated by brute force below (BF: all k in [-BF, BF] with q(k) = d a^2 must lie on the generated orbits).
  Sieve: for primes p not dividing 2 D Delta, with ord_p(eps) | N (N fixed, smooth), the residue classes n mod N with
  d h(k_n) a non-square mod p are impossible (d h(k) = (d b)^2). If for every (gamma, s) all n mod N are impossible, the branch has NO
  integral point at all (not only k >= 5).
A pattern is EXCLUDED (for all k >= 5) when every branch d of q is closed (d = 1 directly with no k >= 5 survivor, d > 1 by the sieve).
Usage: pell_sieve.py PAT [PAT ...]   (env PS_N = sieve modulus N, default 2^6 3^3 5^2 7 11 13 = 43243200; PS_PMAX = 20000; PS_BF = 10^6;
       PS_TEST = 1: planted-solution control, see main())
"""
import math
import os
import sys

import cypari2
import numpy as np

pari = cypari2.Pari()
pari.allocatemem(10 ** 9)
X = pari("X")
NMOD = int(os.environ.get("PS_N", str(2 ** 6 * 3 ** 3 * 5 ** 2 * 7 * 11 * 13)))
PMAX = int(os.environ.get("PS_PMAX", "20000"))
BF = int(os.environ.get("PS_BF", str(10 ** 6)))


def sqfree_divisors(n):
    fa = pari.factor(abs(n))
    ps = [int(fa[0][i]) for i in range(int(pari.matsize(fa)[0]))]
    out = []
    for m in range(2 ** len(ps)):
        d = 1
        for i, p in enumerate(ps):
            if m >> i & 1:
                d *= p
        out.append(d)
    return sorted(out)


def is_square(n):
    return n >= 0 and math.isqrt(n) ** 2 == n


def mulq(a, b, D, p):
    """(a0 + a1 w)(b0 + b1 w) mod p, w^2 = D"""
    return ((a[0] * b[0] + D * a[1] * b[1]) % p, (a[0] * b[1] + a[1] * b[0]) % p)


def branch_sieve(hpoly, bq, d, D, Delta, eps, gammas, test_n0=None):
    """returns (closed: bool, info). hpoly: PARI polynomial h; k = (X - bq)/2."""
    hc = [int(c) for c in reversed(list(pari.Vec(hpoly)))]  # constant term first
    allowed = {}
    for g in gammas:
        for s in (1, -1):
            allowed[(g, s)] = np.ones(NMOD, dtype=bool)
    used = 0
    p = 2
    while p < PMAX:
        p = int(pari.nextprime(p + 1))
        if (2 * D * Delta) % p == 0:
            continue
        # order of eps mod p in (Z[w]/p)^*: divides p - 1 (D a QR) or p + 1 (non-residue) (times p never: p does not divide D)
        e = (int(eps[0]) % p, int(eps[1]) % p)
        grp = p - 1 if pari.kronecker(D, p) == 1 else p + 1
        # order = smallest divisor t of grp with eps^t = 1
        fa = pari.factor(grp)
        t = grp
        for i in range(int(pari.matsize(fa)[0])):
            q_, ex = int(fa[0][i]), int(fa[1][i])
            for _ in range(ex):
                if t % q_ == 0:
                    tt = t // q_
                    r = (1, 0)
                    base, k_ = e, tt
                    while k_:
                        if k_ & 1:
                            r = mulq(r, base, D, p)
                        base = mulq(base, base, D, p)
                        k_ >>= 1
                    if r == (1, 0):
                        t = tt
        if NMOD % t:
            continue
        used += 1
        inv2 = pow(2, p - 2, p)
        dmod = d % p
        for (g, s), arr in allowed.items():
            cur = ((s * g[0]) % p, (s * g[1]) % p)
            good = np.zeros(t, dtype=bool)
            for n in range(t):
                Xn = cur[0]
                k = (Xn - bq) * inv2 % p
                hv = 0
                for c in reversed(hc):
                    hv = (hv * k + c) % p
                v = dmod * hv % p
                good[n] = (v == 0 or pow(v, (p - 1) // 2, p) == 1)
                cur = mulq(cur, e, D, p)
            if good.all():
                continue
            arr &= np.tile(good, NMOD // t)
        if all(not arr.any() for arr in allowed.values()):
            return True, f"closed with {used} primes <= {p} (N = {NMOD})"
    left = {k: int(v.sum()) for k, v in allowed.items() if v.any()}
    if test_n0 is not None:
        return False, f"OPEN: surviving classes {left}"
    return False, f"OPEN after {used} primes < {PMAX}: surviving n-classes mod N per (gamma, s): {list(left.values())}"


def solve_pattern(pat, test=False):
    n = len(pat) - 1
    F = sum(int(c) * X ** (n - i) for i, c in enumerate(pat))
    fa = pari.factor(F)
    facs = [fa[0][i] for i in range(int(pari.matsize(fa)[0]))]
    quads = [f for f in facs if int(pari.poldegree(f)) == 2 and pari.poldisc(f) < 0]
    if not quads:
        return f"{pat}: no positive definite quadratic factor"
    lines = []
    excluded = False
    for q in quads:
        h = F / q
        bq, cq = int(pari.polcoef(q, 1)), int(pari.polcoef(q, 0))
        Delta = bq * bq - 4 * cq
        res = int(pari.polresultant(q, h))
        ok_all = True
        parts = []
        for d in sqfree_divisors(res):
            D = 4 * d
            if d == 1:
                # (X - 2a)(X + 2a) = Delta: finitely many X
                ks = set()
                for u in range(1, abs(Delta) + 1):
                    if Delta % u == 0:
                        for (s1, s2) in ((u, Delta // u), (-u, -(Delta // u))):
                            if (s1 + s2) % 2 == 0:
                                Xv = (s1 + s2) // 2
                                if (Xv - bq) % 2 == 0:
                                    ks.add((Xv - bq) // 2)
                sols = [k for k in ks if is_square(int(pari.subst(F, "X", k)))]
                big = [k for k in sols if k >= 5]
                parts.append(f"d = 1: k in {sorted(ks)}, f(k) square for {sorted(sols)}" + (" -> OPEN (k >= 5 solution!)" if big else ""))
                if big:
                    ok_all = False
                continue
            u = pari.quadunit(4 * D)
            if pari.norm(u) == -1:
                u = u * u
            eps = (int(pari.real(u)), int(pari.imag(u)))  # u = a + b w, w = sqrt(D) for disc 4D
            assert eps[0] ** 2 - D * eps[1] ** 2 == 1
            sols = pari.qfbsolve(pari.Qfb(1, 0, -D), Delta, 3)
            gammas = sorted({(int(s_[0]), int(s_[1])) for s_ in sols})
            for g in gammas:
                assert g[0] ** 2 - D * g[1] ** 2 == Delta
            # brute-force validation of completeness: every k in [-BF, BF] with q(k) = d a^2 must be on a generated orbit
            orbit_k = set()
            for g in gammas:
                for s in (1, -1):
                    for sgn_n in (1, -1):
                        a0, a1 = s * g[0], s * g[1]
                        e0, e1 = (eps[0], eps[1]) if sgn_n == 1 else (eps[0], -eps[1])
                        for _ in range(60):
                            if (a0 - bq) % 2 == 0:
                                orbit_k.add((a0 - bq) // 2)
                            if abs(a0) > 10 ** 40:
                                break
                            a0, a1 = a0 * e0 + D * a1 * e1, a0 * e1 + a1 * e0
            bf_k = []
            for k in range(-BF, BF + 1):
                qv = k * k + bq * k + cq
                if qv % d == 0 and is_square(qv // d):
                    bf_k.append(k)
            missing = [k for k in bf_k if k not in orbit_k]
            assert not missing, f"{pat} d = {d}: brute force finds k = {missing[:5]} off the generated orbits"
            test_n0 = None
            hh = h
            if test:
                # planted-solution control: shift h so that the smallest |k| on the conic becomes a solution; the sieve must NOT close
                k0 = min(bf_k, key=abs) if bf_k else None
                if k0 is None:
                    parts.append(f"d = {d}: no k in [-BF, BF] (test skipped)")
                    continue
                hh = h - int(pari.subst(h, "X", k0)) + d
                test_n0 = k0
            closed, info = branch_sieve(hh, bq, d, D, Delta, eps, gammas, test_n0)
            parts.append(f"d = {d}: eps = {eps[0]} + {eps[1]}w (D = {D}), reps {gammas}, {len(bf_k)} conic k in [-BF, BF] (all on orbits): "
                         + ("CLOSED " if closed else "") + info)
            if not closed:
                ok_all = False
        lines.append(f"  q = {q} (Res = {res}): " + "; ".join(parts))
        if ok_all:
            excluded = True
    head = f"{pat}: " + ("PLANTED-SOLUTION CONTROL" if test else ("EXCLUDED (unconditional: every branch of a quadratic factor closed)" if excluded else "not excluded"))
    return head + "\n" + "\n".join(lines)


def main():
    test = os.environ.get("PS_TEST") == "1"
    for pat in sys.argv[1:]:
        print(solve_pattern(pat, test), flush=True)


main()
