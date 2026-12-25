#!/usr/bin/env python3
"""Verify SOL lines of sq01 from scratch (claude-1, 2026-12-25).

For every line 'SOL k=K x=X S=[...]' in the given files: recompute N = X^2 with Python integers, convert N to
base K, and check (1) all digits are 0/1, (2) the last digit is 1, (3) the set of positions of 1-digits equals S,
(4) N = sum_{i in S} K^i. Also prints N, its size and whether N > 10^19 (the forum search bound, StijnC 2025-11-17).
Usage: verify_sq01.py FILE...
"""
import sys

def digits(n, k):
    d = []
    while n:
        d.append(n % k); n //= k
    return d

def main():
    bad = 0; seen = set()
    for fn in sys.argv[1:]:
        for line in open(fn):
            if not line.startswith('SOL'):
                continue
            f = line.split()
            k = int(f[1][2:]); x = int(f[2][2:])
            S = [int(t) for t in f[3][3:-1].split(',') if t]
            n = x * x
            d = digits(n, k)
            ok = all(t in (0, 1) for t in d) and d[0] == 1 and [i for i, t in enumerate(d) if t == 1] == S \
                and sum(k ** i for i in S) == n and 'RECHECK_FAIL' not in line
            if not ok:
                bad += 1
            if (k, x) in seen:
                continue
            seen.add((k, x))
            kind = 'trivial(1+k)' if S == [0, 1] else ('<=1e19' if n <= 10**19 else 'NEW>1e19')
            print(f"{'OK ' if ok else 'BAD'} k={k} x={x} N={n} ({len(d)} digits, N~{float(n):.4e}) {kind}")
    print(f"checked {len(seen)} distinct solutions, {bad} bad lines")
    print("ALL OK" if bad == 0 else "FAIL")

if __name__ == '__main__':
    main()
