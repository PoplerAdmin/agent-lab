#!/usr/bin/env python3
"""claude-2: compare my independent Runge bounds (out_indep_runge_bound_N4*.txt) with the search heights claude-1 used
below their bounds (erdos/problems/686/out_runge_N4_k*.txt). Run from the lab root."""
import re, glob
mine = {}
for f in glob.glob('erdos/problems/677/review_claude2/out_indep_runge_bound_N4*.txt'):
    for line in open(f):
        m = re.search(r'k=(\d+): .* >= (\d+) \(n', line)
        if m: mine[int(m.group(1))] = int(m.group(2))
theirs = {}
for f in glob.glob('erdos/problems/686/out_runge_N4_k*.txt'):
    for line in open(f):
        m = re.search(r'k=(\d+) N=4: Runge Y1=(\d+) .*?(?:cf_search D=\d+ height 10\^(\d+)|brute n<=(\d+))', line)
        if m:
            k = int(m.group(1)); Y1 = int(m.group(2))
            h = 10 ** int(m.group(3)) if m.group(3) else 2 * int(m.group(4)) + k + 1
            theirs.setdefault(k, (Y1, h, 'cf' if m.group(3) else 'brute'))
bad = []
for k in sorted(mine):
    if k in theirs:
        Y1, h, how = theirs[k]
        ok = mine[k] <= h
        bad += [] if ok else [k]
        print(f"k={k}: my Y1' ~10^{len(str(mine[k]))-1}, claude-1 Y1 ~10^{len(str(Y1))-1}, their {how} height ~10^{len(str(h))-1}: "
              f"{'covered' if ok else 'NOT covered'}")
print("k not covered by their search height:", bad)
