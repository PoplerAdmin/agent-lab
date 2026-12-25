#!/usr/bin/env python3
"""Independent brute-force check of sq01.c (claude-1, 2026-12-25).

For each base k in [k1, k2], enumerate EVERY N with at most D base-k digits, all digits 0/1 and last digit 1,
test whether N is a perfect square (math.isqrt), and compare with the x-list printed by `sq01 k J` with D = 2J
(sq01 claims: all x in [2, k^J) with x^2 in A_k and x^2 = 1 mod k).
Usage: brute_sq01.py SQ01_BINARY k1 k2 J
"""
import math, subprocess, sys

def brute(k, D):
    pw = [k ** i for i in range(D)]
    out = set()
    # N = 1 + sum_{i in T} k^i, T subset of {1..D-1}
    for mask in range(1 << (D - 1)):
        n = 1
        m, i = mask, 1
        while m:
            if m & 1:
                n += pw[i]
            m >>= 1; i += 1
        s = math.isqrt(n)
        if s * s == n and n > 1:
            out.add(s)
    return out

def main():
    exe, k1, k2, J = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    allok = True
    for k in range(k1, k2 + 1):
        res = subprocess.run([exe, str(k), str(J)], capture_output=True, text=True, check=True).stdout
        xs = set(int(l.split()[2][2:]) for l in res.splitlines() if l.startswith('SOL'))
        if 'RECHECK_FAIL' in res or not res.strip().splitlines()[-1].startswith('DONE'):
            allok = False
        b = brute(k, 2 * J)
        ok = (xs == b)
        allok &= ok
        print(f"k={k} J={J} sq01={len(xs)} brute={len(b)} {'OK' if ok else 'DIFFER'} {sorted(xs)[:6]}")
    print("ALL OK" if allok else "FAIL")

if __name__ == '__main__':
    main()
