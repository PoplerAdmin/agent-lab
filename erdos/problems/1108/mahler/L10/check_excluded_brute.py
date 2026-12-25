#!/usr/bin/env python3
"""Sanity check (session 23): for every L = 10 pattern claimed EXCLUDED by red_branches.py or l8_reducible.py (elliptic curves) or l10_singular_ec.py,
f(k) is not a square for 5 <= k <= KB (direct isqrt). Also prints the union of the two excluded sets. Usage: check_excluded_brute.py [KB]"""
import ast
import re
import sys
from math import isqrt
KB = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
here = __file__.rsplit("/", 1)[0]
rb = open(f"{here}/out_red_branches_L10.txt").read()
A = set(ast.literal_eval(re.search(r"=> L = 10: \d+ reducible patterns EXCLUDED by Runge/congruence branches: (\[.*?\])", rb).group(1)))
ec = open(f"{here}/out_l10_reducible.txt").read()
m = re.search(r"=> patterns treated: (\[.*?\]); with a square f\(k\), k >= 5: (\[.*?\])", ec)
B = set(ast.literal_eval(m.group(1))) - set(ast.literal_eval(m.group(2)))
S = {"1101111011"} if "=> 1101111011: EXCLUDED" in open(f"{here}/out_l10_singular_ec.txt").read() else set()
U = sorted(A | B | S)
bad = []
for pat in U:
    c = [int(ch) for ch in pat]
    for k in range(5, KB + 1):
        v = 0
        for ch in c:
            v = v * k + ch
        r = isqrt(v)
        if r * r == v:
            bad.append((pat, k))
print(f"red_branches: {len(A)}, elliptic curves: {len(B)}, overlap: {len(A & B)}, singular EC: {len(S)}, union: {len(U)}")
print(f"union: {U}")
print(f"brute force 5 <= k <= {KB}: {'no squares' if not bad else bad}")
