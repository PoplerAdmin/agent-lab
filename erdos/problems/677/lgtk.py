#!/usr/bin/env python3
"""Erdős #677, general form, the case l > k ("Erdős expects none when l >= k").

Claim checked here, for each k in [KMIN, KMAX]: there are no n, m >= 0 and l > k with
    M(n,k) = M(m,l),  m >= n+k,       M(n,k) = lcm(n+1..n+k).

Lemmas (proofs in proof_lgtk.md):
 (A) M(m,l) >= P(m,l)/(l-1)!, P(m,l) = (m+1)...(m+l)   [P/M divides (l-1)!].
     With M(n,k) <= P(n,k) <= (n+k)^k <= m^k and P(m,l) > m^l this gives  m^(l-k) < (l-1)!.
 (B) (m, m+l] contains no prime power q^a (a >= 1): q^a | M(m,l) = M(n,k) forces q^a | n+i <= n+k <= m.
 (C) Hence (m, m+l] has no prime, so l < m by Bertrand (a prime lies in (m, 2m] for m >= 1).
     Also m >= n+k >= k.
 So for fixed k only finitely many (l, m) remain: l >= k+1, m >= max(k, l+1), m^(l-k) < (l-1)!.
For every remaining window (m, m+l] free of prime powers, we take its largest prime factor p
(p <= n+k by the same argument as (B), and p divides exactly... some n+i), enumerate n with
n+i = 0 mod p for some 1 <= i <= k, n <= m-k, and compare M(n,k) with M(m,l) exactly (Python ints).
Usage: lgtk.py KMIN KMAX
"""
import sys
from math import gcd, factorial

def M(n, k):
    L = 1
    for x in range(n + 1, n + k + 1):
        L = L * x // gcd(L, x)
    return L

def spf_sieve(N):
    spf = list(range(N + 1))
    i = 2
    while i * i <= N:
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    return spf

def factor(x, spf):
    fs = []
    while x > 1:
        p = spf[x]; e = 0
        while x % p == 0:
            x //= p; e += 1
        fs.append((p, e))
    return fs

def iroot_floor_lt(F, e):
    """largest integer m >= 0 with m**e < F (F >= 1, e >= 1), exact"""
    m = int(round(float(F) ** (1.0 / e))) if F < 10**300 else 1 << ((F.bit_length() + e - 1) // e)
    while m > 0 and m ** e >= F: m -= 1
    while (m + 1) ** e < F: m += 1
    return m

def lcm_upto(k):
    L = 1
    for i in range(1, k + 1): L = L * i // gcd(L, i)
    return L

def ranges_for_k(k, old=False):
    """all (l, mlo, mhi), l > k, such that some m with mlo <= m <= mhi satisfies lemmas (A'),(C):
         m^(l-k) * k! < lcm(1..k) * (l-1)!      (A')   [old=True: the weaker m^(l-k) < (l-1)! of (A)]
         m >= l+1                                (C)
    Stop rule: f(l) = lcm(1..k)(l-1)!/(k!(l+1)^(l-k)) is strictly decreasing in l
    (f(l+1)/f(l) = l/(l+2) * ((l+1)/(l+2))^(l-k) < 1), so once (C) and (A') are incompatible
    at m = l+1 they stay incompatible for all larger l."""
    Lk = 1 if old else lcm_upto(k)
    kf = 1 if old else factorial(k)
    out = []
    l = k + 1
    while True:
        F = factorial(l - 1) * Lk          # condition: m^(l-k) * kf < F
        if (l + 1) ** (l - k) * kf >= F:
            break
        mlo = max(k, l + 1)
        e = l - k
        # largest m with m^e * kf < F
        mhi = iroot_floor_lt(-(-F // kf), e)    # m^e < ceil(F/kf)  <=> m^e*kf < F ... adjust exactly below
        while mhi > 0 and mhi ** e * kf >= F: mhi -= 1
        while (mhi + 1) ** e * kf < F: mhi += 1
        if mhi >= mlo:
            out.append((l, mlo, mhi))
        l += 1
    return out

def main(kmin, kmax, old=False):
    allr = {k: ranges_for_k(k, old) for k in range(kmin, kmax + 1)}
    N = max((mhi + l for k in allr for (l, mlo, mhi) in allr[k]), default=10) + 1
    spf = spf_sieve(N)
    ispp = bytearray(N + 1)  # prime power flag
    for x in range(2, N + 1):
        p = spf[x]; y = x
        while y % p == 0: y //= p
        if y == 1: ispp[x] = 1
    for k in range(kmin, kmax + 1):
        windows = cands = 0
        for (l, mlo, mhi) in allr[k]:
            # sliding: count prime powers in (m, m+l]
            for m in range(mlo, mhi + 1):
                if any(ispp[m + j] for j in range(1, l + 1)):
                    continue
                windows += 1
                p = max(spf_max for spf_max in (max(q for q, _ in factor(m + j, spf)) for j in range(1, l + 1)))
                V = None
                for i in range(1, k + 1):
                    n = p - i            # smallest n >= 0 with p | n+i
                    while n < 0: n += p
                    while n <= m - k:
                        cands += 1
                        if V is None: V = M(m, l)
                        if M(n, k) == V:
                            print(f"SOLUTION M({n},{k}) = M({m},{l}) = {V}")
                        n += p
        print(f"k={k}: (l,m) ranges {[(l, a, b) for l, a, b in allr[k]][:3]}{'...' if len(allr[k]) > 3 else ''} "
              f"[{len(allr[k])} values of l, max m {max((b for _, _, b in allr[k]), default=0)}]; "
              f"prime-power-free windows {windows}; candidate n tested {cands}; solutions with l>k: none found unless printed above",
              flush=True)

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), old=(len(sys.argv) > 3 and sys.argv[3] == "old"))
