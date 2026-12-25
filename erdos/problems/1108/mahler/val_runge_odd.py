#!/usr/bin/env python3
"""Validation of runge_odd.py (claude-1, 2026-12-25 session 16).
Usage (from lab root): .venv/bin/python erdos/problems/1108/mahler/val_runge_odd.py LMAX KB
For every odd L <= LMAX:
  (a) k = 2: the number of solutions must equal the number of odd squares with exactly L binary digits (every odd number
      has 0/1 digits and last digit 1);
  (b) k = 3, 4: brute force over all 2^(L-2) digit strings (math.isqrt), list must be identical;
  (c) 5 <= k < KB: brute force over all patterns and all such k (independent of Runge, and covering k beyond the Runge
      threshold k0 whenever KB > k0); list must be identical to the runge_odd solutions with k < KB.
Negative control: runge_odd with k0 halved must FAIL at least one of (a)-(c) (shows the checks can see missing
solutions in the region k < k0).
Prints ALL OK / FAIL."""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runge_odd as ro

LMAX, KB = int(sys.argv[1]), int(sys.argv[2])


def brute(L, ks):
    m = L - 1
    out = set()
    for bits in range(1 << (L - 2)):
        c = [1] + [(bits >> (i - 1)) & 1 for i in range(1, m)] + [1]
        for k in ks:
            v = ro.polyval(c, k)
            y = math.isqrt(v)
            if y * y == v:
                out.add((k, tuple(c), y))
    return out


def check(tag):
    ok = True
    for L in range(3, LMAX + 1, 2):
        sols = ro.solve_L(L)[0]
        S = {(k, tuple(c), y) for k, c, y in sols}
        n2 = sum(1 for s in S if s[0] == 2)
        e2 = sum(1 for y in range(1, 1 << ((L + 1) // 2 + 1), 2) if (1 << (L - 1)) <= y * y < (1 << L))
        b34 = brute(L, (3, 4))
        r34 = {s for s in S if s[0] in (3, 4)}
        b5 = brute(L, range(5, KB))
        r5 = {s for s in S if 5 <= s[0] < KB}
        good = (n2 == e2) and (b34 == r34) and (b5 == r5)
        ok &= good
        print(f"{tag} L={L}: k=2 {n2} vs {e2} odd squares; k=3,4 {len(r34)} vs brute {len(b34)}; "
              f"5<=k<{KB}: {len(r5)} vs brute {len(b5)} -> {'OK' if good else 'DIFFER'}", flush=True)
        if not good:
            for s in sorted((b34 | b5) ^ (r34 | r5)):
                print(f"   differ: {s}")
    return ok


ok = check("runge")
orig = ro.k0_of
ro.k0_of = lambda *a: max(2, orig(*a) // 2)
neg = check("negctl(k0/2)")
ro.k0_of = orig
print(f"negative control {'FAILS as it must' if not neg else 'did NOT fail (checks too weak)'}")
print("OVERALL:", "ALL OK" if (ok and not neg) else "FAIL")
