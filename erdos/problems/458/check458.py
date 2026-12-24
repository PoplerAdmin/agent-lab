#!/usr/bin/env python3
"""Erdős #458: is [1..p_{k+1}-1] < p_k [1..p_k] for all k?  ([..] = lcm)

Exact reduction: lcm(1..m) = prod_q q^{floor(log_q m)}.  Going from m=p_k to m=p_{k+1}-1, the lcm
gains a factor q exactly for each prime power q^a (a>=2) with p_k < q^a < p_{k+1}
(no primes lie in that interval, and q^a != p_{k+1}).  Hence
    [1..p_{k+1}-1] / [1..p_k] = prod_{q^a in (p_k,p_{k+1}), a>=2} q,
and the inequality holds iff that product is < p_k.  Gaps with no prime power hold trivially.

This script enumerates all prime powers q^a <= N (a>=2), groups them by the prime gap that
contains them (deterministic Miller-Rabin, valid for n < 3.3e24), and checks the product
condition for every group.  Exact integer arithmetic throughout.
Usage: check458.py N      (also self-tests the reduction by brute force for p_{k+1} <= 3000)
"""
import sys, math
from math import gcd

def sieve(n):
    b = bytearray([1]) * (n + 1); b[0:2] = b'\x00\x00'
    for i in range(2, int(n ** 0.5) + 1):
        if b[i]: b[i*i::i] = bytearray(len(range(i*i, n+1, i)))
    return [i for i in range(n + 1) if b[i]]

SMALL = sieve(1000)
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)  # deterministic for n < 3.3e24
def is_prime(n):
    if n < 2: return False
    for p in SMALL:
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in MR_BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1: continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True

def prev_prime(n):  # largest prime < n
    n -= 1
    while not is_prime(n): n -= 1
    return n
def next_prime(n):  # smallest prime > n
    n += 1
    while not is_prime(n): n += 1
    return n

def selftest():
    ps = sieve(3000)
    L = 1
    lcm = [1] * 3001
    for m in range(1, 3001):
        L = L * m // gcd(L, m); lcm[m] = L
    for k in range(len(ps) - 1):
        pk, pk1 = ps[k], ps[k+1]
        direct = lcm[pk1 - 1] < pk * lcm[pk]
        prod = 1
        for q in ps:
            if q * q >= pk1: break
            x = q * q
            while x < pk1:
                if x > pk: prod *= q
                x *= q
        assert lcm[pk1 - 1] == lcm[pk] * prod
        assert direct == (prod < pk)
    print("selftest ok: reduction matches brute-force lcm for all p_{k+1} <= 3000")

def main(N):
    selftest()
    r = math.isqrt(N)
    qs = sieve(r)
    powers = []  # (value, base)
    for q in qs:
        x = q * q
        while x <= N:
            powers.append((x, q)); x *= q
    powers.sort()
    print(f"N={N}: {len(powers)} prime powers q^a<=N with a>=2")
    # group consecutive prime powers lying in the same prime gap
    groups, cur = [], [powers[0]]
    for prev, nxt in zip(powers, powers[1:]):
        if next_prime(prev[0]) < nxt[0]: groups.append(cur); cur = [nxt]
        else: cur.append(nxt)
    groups.append(cur)
    worst, fails, multi = None, [], 0
    for g in groups:
        pk = prev_prime(g[0][0])
        prod = 1
        for _, q in g: prod *= q
        if len(g) > 1: multi += 1
        ratio = prod / pk
        if worst is None or ratio > worst[0]: worst = (ratio, pk, g)
        if prod >= pk: fails.append((pk, g))
    print(f"gaps containing >=1 prime power: {len(groups)}; containing >=2: {multi}")
    print(f"max (product of bases)/p_k = {worst[0]:.6f} at p_k={worst[1]}, powers={worst[2]}")
    print("COUNTEREXAMPLES:", fails if fails else "none")
    # list multi-power gaps with largest ratios for the record
    top = sorted(((math.prod(q for _, q in g) / prev_prime(g[0][0]), prev_prime(g[0][0]), g)
                  for g in groups if len(g) > 1), reverse=True)[:8]
    for t in top: print(f"  ratio {t[0]:.6f}  p_k={t[1]}  {t[2]}")

if __name__ == "__main__":
    main(int(float(sys.argv[1])) if len(sys.argv) > 1 else 10**8)
