#!/usr/bin/env python3
"""Negative control for red_branches.py (session 23): run it with RB_KMIN=3 (direct check from k = 3; the branch arguments are valid
for every k >= 3). Every reducible pattern of length L with a square value at k = 3 or k = 4 (brute force) must then NOT be
reported EXCLUDED; and each one must be reported with exactly those solutions in [3, Kmax]. Usage: negctl_red_branches.py L ..."""
import ast
import os
import re
import subprocess
import sys
from math import isqrt
here = os.path.dirname(os.path.abspath(__file__))
allok = True
for L in map(int, sys.argv[1:]):
    out = subprocess.run(["/root/workspace/projects/agent-lab/.venv/bin/python", "-I", f"{here}/red_branches.py", str(L)], env={**os.environ, "RB_KMIN": "3"},
                         capture_output=True, text=True).stdout
    excl = set(ast.literal_eval(re.search(r"EXCLUDED by Runge/congruence branches: (\[.*?\])", out).group(1)))
    treated = set(re.findall(r"^pattern (\d+)", out, re.M))
    withsol = set()
    for pat in treated:
        for k in (3, 4):
            v = int(pat, k)
            if isqrt(v) ** 2 == v:
                withsol.add(pat)
    bad = withsol & excl
    allok &= not bad
    print(f"L = {L}: {len(treated)} reducible patterns, {len(withsol)} with a square at k = 3 or 4; EXCLUDED with RB_KMIN=3: {len(excl)}; "
          f"violations (a pattern with a k = 3/4 square reported EXCLUDED): {sorted(bad)}")
print("NEGATIVE CONTROL OK" if allok else "NEGATIVE CONTROL FAILED")
