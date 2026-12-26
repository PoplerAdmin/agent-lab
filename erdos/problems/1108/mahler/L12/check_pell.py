#!/usr/bin/env python3
"""Session 30 (claude-1): independent re-verification of pell_sieve.py exclusions (different algorithms at every step).

For a pattern f = q h (q monic quadratic, disc Delta < 0) and an integral k >= 5 with f(k) = y^2: q(k) = d a^2, h(k) = d b^2 with
d > 0 squarefree, d | Res(q, h) (q(k), h(k) > 0 for k >= 2: all roots of a 0/1 polynomial have |z| < 2). With X = 2k + b_q:
X^2 - D a^2 = Delta, D = 4d.
Independent of pell_sieve.py:
- fundamental solution (u, v) of u^2 - D v^2 = 1 from the continued fraction of sqrt(D) (no quadunit);
- representatives: ALL solutions (x, y) of x^2 - D y^2 = Delta with 0 <= y <= Y_N, Y_N = v sqrt(|Delta| / (2 (u - 1))) (Nagell,
  Introduction to Number Theory, Thm 108a: every class of solutions of x^2 - D y^2 = N < 0 contains one with 0 < y <= Y_N), taken with
  all signs (+-x, +-y); every solution is then rep * eps^n, n in Z (no qfbsolve);
- sieve by CRT merging of allowed residue sets (no fixed modulus array): for primes p not dividing 2 D Delta d, the order t of eps mod p
  is found by iteration; a set S of allowed n mod M is refined to n mod lcm(M, t) with d h(k_n) a square (or 0) mod p. Only orders t
  dividing TMAX_LCM are used (keeps M bounded). Empty set for every rep = no integral point on the branch.
- d = 1: (X - 2a)(X + 2a) = Delta, finitely many X, f(k) tested exactly.
Also cross-checks the orbits against brute force (all k in [-BF, BF] with q(k) = d a^2).
Usage: check_pell.py PAT [PAT ...]  (env CP_PMAX = 3000, CP_BF = 100000, CP_LCM = 43243200, CP_SETMAX = 4000000)
"""
import math
import os
import sys

import cypari2

pari = cypari2.Pari()
X = pari("X")
PMAX = int(os.environ.get("CP_PMAX", "3000"))
BF = int(os.environ.get("CP_BF", "100000"))
LCMCAP = int(os.environ.get("CP_LCM", str(43243200)))
SETMAX = int(os.environ.get("CP_SETMAX", "4000000"))


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, math.isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]


def pell_cf(D):
    """minimal (u, v), v > 0, u^2 - D v^2 = 1, D > 0 not a square: convergents of the continued fraction of sqrt(D)"""
    a0 = math.isqrt(D)
    assert a0 * a0 != D
    m, dd, a = 0, 1, a0
    h1, h2, k1, k2 = 1, 0, 0, 1
    while True:
        h, k = a * h1 + h2, a * k1 + k2
        if h * h - D * k * k == 1:
            return h, k
        h2, h1, k2, k1 = h1, h, k1, k
        m = dd * a - m
        dd = (D - m * m) // dd
        a = (a0 + m) // dd


def reps_nagell(D, N, u, v):
    """all (x, y), 0 <= y <= Y_N, x^2 - D y^2 = N (N < 0), with all sign variants"""
    assert N < 0
    # Y_N = v sqrt(|N| / (2(u - 1))), use exact integer comparison y^2 * 2(u-1) <= v^2 |N|
    Y = math.isqrt(v * v * (-N) // (2 * (u - 1))) + 1
    if Y > 30_000_000:
        return None, Y
    out = set()
    for y in range(0, Y + 1):
        if 2 * (u - 1) * y * y > v * v * (-N):
            break
        t = N + D * y * y
        if t >= 0:
            x = math.isqrt(t)
            if x * x == t:
                for sx in (1, -1):
                    for sy in (1, -1):
                        out.add((sx * x, sy * y))
    return sorted(out), Y


def mul(a, b, D, p):
    return ((a[0] * b[0] + D * a[1] * b[1]) % p, (a[0] * b[1] + a[1] * b[0]) % p)


def sqfree_divs(n):
    n = abs(n)
    ps = []
    m = n
    q = 2
    while q * q <= m:
        if m % q == 0:
            ps.append(q)
            while m % q == 0:
                m //= q
        q += 1
    if m > 1:
        ps.append(m)
    out = [1]
    for p in ps:
        out += [x * p for x in out]
    return sorted(out)


def close_branch(hc, bq, d, D, Delta, eps, reps, plist):
    """CRT-merging sieve; returns (closed, info)"""
    state = {r: (1, {0}) for r in reps}  # rep -> (modulus M, allowed residues mod M)
    cand = []
    for p in plist:
        if (2 * D * Delta * d) % p == 0:
            continue
        e = (eps[0] % p, eps[1] % p)
        cur, t = e, 1
        while cur != (1, 0):
            cur = mul(cur, e, D, p)
            t += 1
            if t > p + 1:
                raise AssertionError("order > p + 1")
        if LCMCAP % t:
            continue
        cand.append((t, p))
    cand.sort()
    used = []
    inv = None
    for t, p in cand:
        inv2 = pow(2, p - 2, p)
        changed = False
        for r in reps:
            M, S = state[r]
            if not S:
                continue
            # allowed n mod t for this rep
            cur = (r[0] % p, r[1] % p)
            ok = []
            e = (eps[0] % p, eps[1] % p)
            for n in range(t):
                k = (cur[0] - bq) * inv2 % p
                hv = 0
                for c in hc:  # hc highest degree first
                    hv = (hv * k + c) % p
                w = d * hv % p
                ok.append(w == 0 or pow(w, (p - 1) // 2, p) == 1)
                cur = mul(cur, e, D, p)
            if all(ok):
                continue
            L = M * t // math.gcd(M, t)
            if len(S) * (L // M) > SETMAX:
                continue  # skip this prime for this rep (set would be too large)
            S2 = set()
            for s0 in S:
                for j in range(L // M):
                    n = s0 + j * M
                    if ok[n % t]:
                        S2.add(n)
            state[r] = (L, S2)
            changed = True
        if changed:
            used.append(p)
        if all(not S for (_, S) in state.values()):
            return True, f"closed: all {len(reps)} reps empty using primes {used}"
    left = {r: len(S) for r, (_, S) in state.items() if S}
    return False, f"NOT closed: surviving classes {left}"


def check(pat):
    n = len(pat) - 1
    F = sum(int(c) * X ** (n - i) for i, c in enumerate(pat))
    fa = pari.factor(F)
    facs = [fa[0][i] for i in range(int(pari.matsize(fa)[0]))]
    quads = [f for f in facs if int(pari.poldegree(f)) == 2 and int(pari.polcoef(f, 1)) ** 2 - 4 * int(pari.polcoef(f, 0)) < 0]
    if not quads:
        return f"{pat}: no definite quadratic factor"
    plist = primes_upto(PMAX)
    lines = []
    verified = False
    for q in quads:
        bq, cq = int(pari.polcoef(q, 1)), int(pari.polcoef(q, 0))
        h = F / q
        assert pari.denominator(pari.content(h)) == 1 and q * h == F
        hc = [int(c) for c in pari.Vec(h)]  # highest first
        Delta = bq * bq - 4 * cq
        res = int(pari.polresultant(q, h))
        ok_all = True
        parts = []
        for d in sqfree_divs(res):
            D = 4 * d
            if d == 1:
                ks = set()
                for s1 in range(1, -Delta + 1):
                    if Delta % s1 == 0:
                        for a_, b_ in ((s1, Delta // s1), (-s1, -(Delta // s1))):
                            if (a_ + b_) % 2 == 0 and ((a_ + b_) // 2 - bq) % 2 == 0:
                                ks.add(((a_ + b_) // 2 - bq) // 2)
                bad = []
                for k in ks:
                    fk = int(pari.subst(F, "X", k))
                    if k >= 5 and fk >= 0 and math.isqrt(fk) ** 2 == fk:
                        bad.append(k)
                parts.append(f"d=1: k in {sorted(ks)}" + (f" OPEN k={bad}" if bad else " none >= 5"))
                if bad:
                    ok_all = False
                continue
            u, v = pell_cf(D)
            reps, Y = reps_nagell(D, Delta, u, v)
            if reps is None:
                parts.append(f"d={d}: Nagell bound Y = {Y} too large, NOT verified")
                ok_all = False
                continue
            # brute-force cross-check of the orbit description
            orbit_k = set()
            for r in reps:
                for (e0, e1) in ((u, v), (u, -v)):
                    a0, a1 = r
                    for _ in range(80):
                        if (a0 - bq) % 2 == 0:
                            orbit_k.add((a0 - bq) // 2)
                        if abs(a0) > 10 ** 30:
                            break
                        a0, a1 = a0 * e0 + D * a1 * e1, a0 * e1 + a1 * e0
            miss = []
            for k in range(-BF, BF + 1):
                qv = k * k + bq * k + cq
                if qv % d == 0:
                    w = qv // d
                    if math.isqrt(w) ** 2 == w and k not in orbit_k:
                        miss.append(k)
            assert not miss, f"{pat} d={d}: brute force k {miss[:5]} not on Nagell orbits"
            if not reps:
                parts.append(f"d={d}: no solutions (Nagell bound Y = {Y})")
                continue
            closed, info = close_branch(hc, bq, d, D, Delta, (u, v), reps, plist)
            parts.append(f"d={d}: eps=({u},{v}), Y={Y}, reps={reps}: {info}")
            if not closed:
                ok_all = False
        lines.append(f"  q = {q}, Res = {res}: " + "; ".join(parts))
        if ok_all:
            verified = True
    return f"{pat}: " + ("VERIFIED EXCLUDED" if verified else "NOT VERIFIED") + "\n" + "\n".join(lines)


for pat in sys.argv[1:]:
    print(check(pat), flush=True)
