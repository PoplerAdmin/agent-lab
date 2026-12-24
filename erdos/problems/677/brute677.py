#!/usr/bin/env python3
"""Independent brute-force check for lcmcoll.c (shares no code or lemmas with it).

Lists all solutions of M(n,k) = M(m,l) with m >= n+k, k,l >= 2 and common value <= B,
where M(n,k) = lcm(n+1..n+k).  Enumerates every (n,k), k >= 2, with M(n,k) <= B into a dict.
Stopping rules use only: for k >= 3 the last three terms are pairwise coprime except for a common
factor 2 between n+k-2 and n+k, so M(n,k) >= (n+k-2)(n+k-1)(n+k)/2; for k = 2 M = (n+1)(n+2);
and lcm(1..k) | M(n,k) (any k consecutive integers contain a multiple of each j <= k).
Usage: brute677.py B
"""
import sys
from math import gcd

def main(B):
    vals = {}
    k = 2
    L = 2  # lcm(1..k)
    while L <= B:
        n = 0
        while True:
            a, b, c = n + k - 2, n + k - 1, n + k
            lb = (n + 1) * (n + 2) if k == 2 else a * b * c // 2
            if lb > B:
                break
            m = 1
            for x in range(n + 1, n + k + 1):
                m = m * x // gcd(m, x)
                if m > B:
                    break
            if m <= B:
                vals.setdefault(m, []).append((n, k))
            n += 1
        k += 1
        L = L * k // gcd(L, k)
    sols = set()
    for v, lst in vals.items():
        if len(lst) < 2:
            continue
        for i in range(len(lst)):
            for j in range(len(lst)):
                (n, kk), (m, l) = lst[i], lst[j]
                if m >= n + kk:
                    sols.add((n, kk, m, l, v))
    for s in sorted(sols, key=lambda t: (t[4], t)):
        print("SOL %d %d %d %d %d" % s)
    print("DONE B=%d entries=%d" % (B, sum(len(x) for x in vals.values())), file=sys.stderr)

if __name__ == "__main__":
    main(int(float(sys.argv[1])))
