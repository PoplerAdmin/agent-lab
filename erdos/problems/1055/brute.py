#!/usr/bin/env python3
"""Independent brute-force check for es_class.cpp (Erdős problem #1055).

Computes the Erdős–Selfridge class of EVERY prime <= N directly (smallest-prime-factor sieve,
factor p+s, recurse via the table), with no shared code or shared reduction with es_class.cpp.
Then, given es_class checkpoint files for (SIGN, R, X=N), checks that each level file equals
{p <= Y_j : class(p) = j} exactly.

Usage: brute.py SIGN N [CKPTDIR R]
  Without CKPTDIR: prints count and least prime of each class among primes <= N.
"""
import sys, struct, os
import numpy as np

def spf_sieve(n):
    spf = np.zeros(n + 1, dtype=np.int64)
    spf[1] = 1
    for p in range(2, int(n ** 0.5) + 1):
        if spf[p] == 0:
            spf[p] = p
            blk = spf[p * p::p]
            mask = blk == 0
            blk[mask] = p
            spf[p * p::p] = blk
    zero = np.nonzero(spf == 0)[0]
    spf[zero] = zero
    return spf

def classes(sign, N):
    spf = spf_sieve(N + 1)
    cls = {}
    primes = np.nonzero(spf[2:N + 1] == np.arange(2, N + 1))[0] + 2
    for p in primes.tolist():
        m = p + sign
        best = 0
        while m > 1:
            q = int(spf[m])
            while m % q == 0:
                m //= q
            if q >= 5:
                c = cls[q]  # q < p always (q <= (p+1)/2), so already computed
                if c > best:
                    best = c
        cls[p] = best + 1
    return cls

def main():
    sign = int(sys.argv[1]); N = int(sys.argv[2])
    cls = classes(sign, N)
    by = {}
    for p, c in cls.items():
        by.setdefault(c, []).append(p)
    for c in sorted(by):
        print(f"class {c}: count={len(by[c])} least={min(by[c])}")
    if len(sys.argv) > 3:
        d, R = sys.argv[3], int(sys.argv[4])
        Y = [0] * (R + 1); Y[R] = N
        for j in range(R, 1, -1):
            Y[j - 1] = (Y[j] + 1) // 2
        bad = 0
        for j in range(1, R + 1):
            f = os.path.join(d, f"L{'p' if sign > 0 else 'm'}_{R}_{N}_{j}.bin")
            if not os.path.exists(f):
                print(f"level {j}: no file (es_class stopped earlier?)"); continue
            raw = open(f, 'rb').read()
            cnt = struct.unpack('<Q', raw[:8])[0]
            got = list(struct.unpack(f'<{cnt}Q', raw[8:8 + 8 * cnt]))
            want = sorted(p for p, c in cls.items() if c == j and p <= Y[j])
            ok = got == want
            bad += not ok
            print(f"level {j}: Y={Y[j]} es_class={len(got)} brute={len(want)} {'OK' if ok else 'MISMATCH'}")
        print("ALL OK" if bad == 0 else f"{bad} MISMATCHES")
        sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
