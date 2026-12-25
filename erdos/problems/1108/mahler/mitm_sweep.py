#!/usr/bin/env python3
"""mitm_sweep.py MITM01 k1 k2 E: for each base k, run mitm01 with D = least D such that k^(2D) >= 10^E
(all primitive squares N < 10^E), JL = largest with k^(JL+1) < 2^63 and roots*2^(JL-1) <= 2^25 (memory),
MS = JL - round(log_k |R|) (about one candidate per join), clipped to [0, D-1]. Prints the mitm01 output."""
import math, subprocess, sys
exe, k1, k2, E = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
for k in range(k1, k2 + 1):
    D = 1
    while k ** (2 * D) < 10 ** E:
        D += 1
    roots = sum(1 for r in range(1, k) if r * r % k == 1)
    JL = 1
    while k ** (JL + 2) < 2 ** 63 and roots * 2 ** JL <= 2 ** 25:
        JL += 1
    JL = min(JL, D)
    nR = roots * 2 ** (JL - 1)   # upper estimate (exact for odd k; even k may differ, irrelevant for correctness)
    MS = JL - round(math.log(max(nR, 1), k))
    MS = max(0, min(MS, D - 1, JL))
    p = subprocess.run([exe, str(k), str(D), str(JL), str(MS)], capture_output=True, text=True)
    sys.stdout.write(p.stdout)
    if p.returncode != 0:
        print(f"ERROR k={k} rc={p.returncode} {p.stderr.strip()}")
    sys.stdout.flush()
