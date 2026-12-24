#!/usr/bin/env python3
"""Erdos #686, even k: complete decision of P(m,k) = a^2 P(n,k) (m >= n+k) for each even k in a range.

For each even k:
  1. runge_even.py certifies Y1: no solution at all (any m >= 0) with Y = 2n+k+1 >= Y1
     (Runge-type argument, exact rational interval arithmetic; see runge_even.py docstring).
  2. All Y < Y1 are searched:
       - if Y1 <= BRUTE_LIMIT: exact brute force over n (runge_even.brute, Python big integers);
       - else: cf_search.search with D digits chosen so that its height QMAX = isqrt(10^D) // 10^10 >= Y1
         (rigorous search of all t = Y <= QMAX via Worley's theorem, exact arithmetic; see cf_search.py).
         cf_search does not apply if a^2 is a perfect k-th power (alpha rational): then brute force is
         required and the case is reported PENDING if Y1 is too large.
  The output line VERDICT k=.. N=..: NOT representable / REPRESENTABLE [...] is then a proof for that k
  (relying on runge_even + the search used).
Each line is printed (flushed) as soon as that k is done, so the log is a checkpoint.

Usage: runge_sweep.py a k_from k_to [BRUTE_LIMIT_Y] [slow]
(default: fast single-box certification; 'slow' = the original 63-box search used for the first outputs)
"""
import sys
import os
from math import isqrt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runge_even as RE
import cf_search as CF
SLOW = False


def is_kth_power(N, k):
    r = RE.iroot(N, k)
    return r ** k == N


def main():
    a = int(sys.argv[1]); k0 = int(sys.argv[2]); k1 = int(sys.argv[3])
    BL = int(sys.argv[4]) if len(sys.argv) > 4 else 2 * 10 ** 6
    global SLOW
    SLOW = len(sys.argv) > 5 and sys.argv[5] == 'slow'
    N = a * a
    for k in range(k0 + (k0 % 2), k1 + 1, 2):
        data = RE.setup(k)
        if SLOW:
            Y1 = RE.find_Y1(k, a, data)
            ok, nbox = RE.certify_from(k, a, Y1, data)
            how = f"{nbox} boxes"
        else:   # default since 2026-12-24 08:45: one box y in [0, 1/Y1] (runge_even.certify_single)
            Y1 = RE.find_Y1_fast(k, a, data)
            ok = RE.certify_single(k, a, Y1, data)
            how = "single box"
        assert ok
        line = f"k={k} N={N}: Runge Y1={Y1} (~10^{len(str(Y1)) - 1}, {how})"
        if Y1 <= BL:
            nmax = max(0, (Y1 - k - 2) // 2)
            sols = RE.brute(k, a, nmax)
            adm = [(n, m) for (n, m) in sols if m >= n + k]
            line += f"; brute n<={nmax}: all (n,m)={sols}"
        elif is_kth_power(N, k):
            print(line + f"; PENDING (a^2 is a k-th power, cf_search n/a, Y1 > brute limit {BL})", flush=True)
            continue
        else:
            D = 2 * (len(str(Y1)) + 12)
            assert isqrt(10 ** D) // 10 ** 10 >= Y1
            sink = []
            sols_mn, h = CF.search(k, N, 1, D, 2000, out=lambda *x, **kw: sink.append(" ".join(map(str, x))))
            adm = [(n, m) for (m, n) in sols_mn]
            line += f"; cf_search D={D} height 10^{h} >= Y1: admissible (n,m)={adm}"
        verdict = "NOT representable" if not adm else f"REPRESENTABLE {adm}"
        print(line + f"\nVERDICT k={k} N={N}: {verdict}", flush=True)


if __name__ == "__main__":
    main()
