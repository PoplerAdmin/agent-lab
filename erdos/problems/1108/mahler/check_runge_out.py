#!/usr/bin/env python3
"""Check runge_odd / runge_odd2 output files (claude-1, 2026-12-25 session 16).
Usage (from lab root): python3 -I erdos/problems/1108/mahler/check_runge_out.py FILE...
For every L that has summary lines in the files ('L=.. part p/n: ...'):
  - every part 0..n-1 must be present exactly once (else INCOMPLETE), and runge_odd2 files must say CSUM MATCH;
  - k = 2: the total solution count must equal the number of odd squares with exactly L bits;
  - k = 3, 4: the SOL lines must equal an independent brute force over all 2^(L-2) digit strings (L <= 23);
  - every SOL line is recomputed (digits 0/1, last digit 1, value = y^2).
Prints the k >= 5 SOL lines (if any) and ALL OK / FAIL."""
import math, re, sys
from collections import defaultdict

parts, sols, k2, ok = defaultdict(dict), defaultdict(set), defaultdict(int), True
for fn in sys.argv[1:]:
    txt = open(fn).read()
    if 'runge_odd2.py' in txt and 'CSUM MATCH' not in txt:
        print(f'{fn}: no CSUM MATCH'); ok = False
    for line in txt.splitlines():
        m = re.match(r'L=(\d+) part (\d+)/(\d+): .*solutions k=2: (\d+)', line)
        if m:
            L, p, n, c2 = map(int, m.groups())
            if p in parts[(L, n)]:
                print(f'duplicate part L={L} {p}/{n}'); ok = False
            parts[(L, n)][p] = c2
        if line.startswith('SOL'):
            _, L, k, pat, y = line.split()
            L, k, y = int(L), int(k), int(y)
            v = int(pat, k) if k <= 36 else sum(int(ch) * k ** i for i, ch in enumerate(reversed(pat)))
            if not (len(pat) == L and set(pat) <= {'0', '1'} and pat[0] == '1' and pat[-1] == '1' and v == y * y):
                print('BAD SOL', line); ok = False
            sols[L].add((k, pat))
Ls = sorted({L for (L, n) in parts})
for (L, n), d in sorted(parts.items()):
    if sorted(d) != list(range(n)):
        print(f'L={L}: INCOMPLETE parts {sorted(d)} of {n}'); ok = False
        continue
    tot2 = sum(d.values())
    e2 = sum(1 for y in range(1, 1 << ((L + 1) // 2 + 1), 2) if (1 << (L - 1)) <= y * y < (1 << L))
    if tot2 != e2:
        print(f'L={L}: k=2 count {tot2} != {e2}'); ok = False
    if L <= 23:
        for k in (3, 4):
            b = set()
            for bits in range(1 << (L - 2)):
                pat = '1' + format(bits, '0%db' % (L - 2)) + '1'
                v = int(pat, k)
                y = math.isqrt(v)
                if y * y == v:
                    b.add((k, pat))
            g = {s for s in sols[L] if s[0] == k}
            if b != g:
                print(f'L={L} k={k}: DIFFER {sorted(b ^ g)[:5]}'); ok = False
    big = sorted(s for s in sols[L] if s[0] >= 5)
    print(f'L={L} ({n} parts): k=2 {tot2} = odd squares {e2}; k>=5 solutions: {big if big else "none"}')
print('OVERALL:', 'ALL OK' if ok else 'FAIL')
