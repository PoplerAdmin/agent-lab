#!/usr/bin/env python3
"""claude-1: harvest the #942 job outputs (out_942_*.txt from pw942/b/c, out_942d_*.txt from pw942d).
Prints, per file: range, completion (DONE line), FIRST lines, BIG lines with h >= 13, and HIST/CSUM/RSUM. Then the
union of COMPLETED ranges (for the minimality argument). With --verify it runs verify_hit942.py on every k with
h >= 13 (independent exact check of the pairs).
Usage (from lab root): python3 -I erdos/problems/942/harvest_942.py [--verify]"""
import glob, os, re, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
done, hits = [], []
for f in sorted(glob.glob(os.path.join(D, 'out_942*_*.txt'))):
    m = re.search(r'out_942d?_(\d+)_(\d+)\.txt$', f); K0, K1 = int(m.group(1)), int(m.group(2))
    lines = open(f).read().splitlines()
    fin = any(l.startswith('DONE up to K1=') for l in lines)
    print(f'== {os.path.basename(f)}: [{K0:.3e}, {K1:.3e}) {"COMPLETE" if fin else "INCOMPLETE (rerun the same command to resume)"}')
    for l in lines:
        if l.startswith(('FIRST', 'HIST', 'CSUM', 'RSUM', '#')): print('  ' + l[:200])
        if l.startswith('BIG'):
            k, h = map(int, l.split()[1:3])
            if h >= 13: print('  ' + l); hits.append((k, h))
    if fin: done.append((K0, K1))
done.sort(); cov = []
for a, b in done:
    if cov and a <= cov[-1][1]: cov[-1][1] = max(cov[-1][1], b)
    else: cov.append([a, b])
print('completed coverage (union):', [(f'{a:.3e}', f'{b:.3e}') for a, b in cov])
print('k with h >= 13 found:', sorted(set(hits)))
if '--verify' in sys.argv:
    for k, h in sorted(set(hits)):
        print(subprocess.run([sys.executable, '-I', os.path.join(D, 'verify_hit942.py'), str(k)], capture_output=True, text=True).stdout)
