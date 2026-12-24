#!/usr/bin/env python3
"""#686 side table (claude-1): N = b^k (a perfect k-th power; alpha = N^(1/k) = b rational, so cf_search
cannot be used). Generalised Runge with p = k (runge_general.py; j = 1, G(Z) = Z), then exact brute force
below Y1. Decides P(m,k) = b^k P(n,k), m >= n+k, for 2 <= b <= B, 3 <= k <= K.
Usage: runge_kth_powers.py B K"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runge_general as RG
B = int(sys.argv[1]); K = int(sys.argv[2])
nrep = 0
for k in range(3, K + 1):
    S_ = RG.setup(k, k)
    worst = 0
    for b in range(2, B + 1):
        N = b ** k
        Y1 = RG.find_Y1(S_, N, b)
        nmax = max(0, (Y1 - k - 2) // 2)
        sols = RG.brute(k, N, nmax)
        adm = [(n, m) for (n, m) in sols if m >= n + k]
        worst = max(worst, Y1)
        if adm:
            nrep += 1
            print(f"REPRESENTABLE k={k} b={b} N={N}: {adm}", flush=True)
        if sols and not adm:
            print(f"(overlapping only) k={k} b={b}: {sols}", flush=True)
    print(f"k={k}: b=2..{B} done, max Y1={worst}", flush=True)
print(f"DONE B={B} K={K}: {nrep} representable cases")
