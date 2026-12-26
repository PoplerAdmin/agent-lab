#!/usr/bin/env python3
"""Session 30 (claude-1): for every branch left NOT closed in out_check_pell_s30.txt, list the real integral points (|k| <= 1e5,
q(k) = d a^2 and f(k) a perfect square) on that branch. A branch holding a real point can never be closed by a congruence sieve.
Usage: pell_open_points.py [out_check_pell file]"""
import math
import re
import sys

txt = open(sys.argv[1] if len(sys.argv) > 1 else "out_check_pell_s30.txt").read()
for pat, body in re.findall(r"^([01]+): NOT VERIFIED\n(.*?)(?=^\S|\Z)", txt, re.M | re.S):
    f = lambda k: sum(int(c) * k ** (len(pat) - 1 - i) for i, c in enumerate(pat))
    for m in re.finditer(r"q = X\^2( \+ X)? \+ 1, Res = \d+: (.*)", body):
        b = 1 if m.group(1) else 0
        for br in re.finditer(r"d=(\d+): eps=\((\d+),(\d+)\)[^;]*?NOT closed: surviving classes \{[^}]*?: (\d+)", m.group(2)):
            d, nsurv = int(br.group(1)), int(br.group(4))
            real = [k for k in range(-10 ** 5, 10 ** 5 + 1)
                    if (k * k + b * k + 1) % d == 0 and math.isqrt((k * k + b * k + 1) // d) ** 2 == (k * k + b * k + 1) // d
                    and f(k) >= 0 and math.isqrt(f(k)) ** 2 == f(k)]
            print(pat, f"q = X^2{' + X' if b else ''} + 1, d={d}: surviving classes per rep = {nsurv}; real integral points on the branch "
                  f"(|k| <= 1e5): {real}")
