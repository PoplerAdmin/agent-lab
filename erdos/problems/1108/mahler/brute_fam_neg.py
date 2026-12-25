#!/usr/bin/env python3
"""Independent brute force for families with a_0 = -1, a_d > 0 (claude-1, 2026-12-25): all x(t) = -1 + a_1 t + ... + a_d t^d
with |a_i| <= B (a_d >= 1), d <= 3; report those whose square has all coefficients in A_k (digits 0/1)."""
import sys, itertools
def in_A(c, k):
    if c < 0: return False
    while c:
        if c % k > 1: return False
        c //= k
    return True
k1, k2, B = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
for k in range(k1, k2 + 1):
    found = 0
    for d in (1, 2, 3):
        for mid in itertools.product(range(-B, B + 1), repeat=d - 1):
            for ad in range(1, B + 1):
                a = (-1,) + mid + (ad,)
                c = [sum(a[i] * a[m - i] for i in range(max(0, m - d), min(m, d) + 1)) for m in range(2 * d + 1)]
                if all(in_A(x, k) for x in c):
                    found += 1; print("FAMILY", k, a, c)
    print(f"done k={k} d<=3 |a_i|<={B}: {found} families with a_0=-1")
