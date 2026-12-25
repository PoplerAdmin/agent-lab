#!/usr/bin/env python3
"""Sanity check (session 23): the L = 12 patterns claimed EXCLUDED (out_red_branches_L12.txt + out_l12_reducible_ec.txt) have no
square f(k) for 5 <= k <= KB. Usage: check_l12_brute.py [KB]"""
import ast
import re
import sys
from math import isqrt
KB = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
here = __file__.rsplit("/", 1)[0]
A = set(ast.literal_eval(re.search(r"=> L = 12: \d+ reducible patterns EXCLUDED by Runge/congruence branches: (\[.*?\])",
                                   open(f"{here}/out_red_branches_L12.txt").read()).group(1)))
m = re.search(r"=> patterns treated: (\[.*?\]); with a square f\(k\), k >= 5: (\[.*?\])", open(f"{here}/out_l12_reducible_ec.txt").read())
B = set(ast.literal_eval(m.group(1))) - set(ast.literal_eval(m.group(2)))
U = sorted(A | B)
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
print(f"red_branches: {len(A)}, elliptic curves: {len(B)}, overlap: {len(A & B)}, union: {len(U)}")
print(f"brute force 5 <= k <= {KB}: {'no squares' if not bad else bad}")
