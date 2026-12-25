#!/usr/bin/env python3
"""brute_odd.py (claude-1, 2026-12-25 session 16): driver for brute_odd.c, an independent brute force (no Runge) over
all patterns of length L and all 2 <= k < KB. Every survivor of the C residue filters is checked exactly here.
Also prints the maximum Runge threshold k0h over all patterns (runge_odd2.k0h_of), so one can see whether KB covers
the whole region where runge_odd/runge_odd2 rely on direct checks.
Usage (from lab root): [KMIN=k1] .venv/bin/python erdos/problems/1108/mahler/brute_odd.py L KB [PART NPARTS]
(k runs over [KMIN, KB), KMIN default 2; split a long run into k ranges and take the union.)
Output: SOL lines (k >= 3) as in runge_odd.py, then 'BRUTE L=.. KB=..: ...' summary."""
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runge_odd as ro
import runge_odd2 as r2


def main():
    L, KB = int(sys.argv[1]), int(sys.argv[2])
    part, np_ = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
    here = os.path.dirname(os.path.abspath(__file__))
    sc = '/root/.hermes/cache/scratch/agent-lab/claude-1'
    exe = f'{sc}/brute_odd.{os.getpid()}'
    subprocess.run(['gcc', '-O3', '-march=native', '-o', exe, f'{here}/brute_odd.c'], check=True)
    out = subprocess.run([exe, str(L), str(KB), str(part), str(np_)], capture_output=True, text=True, check=True).stdout
    os.remove(exe)
    sols, nsurv, bsum = [], 0, None
    for line in out.splitlines():
        if line.startswith('S '):
            _, b, k = line.split()
            b, k = int(b), int(k)
            nsurv += 1
            pat = '1' + format(b, '0%db' % (L - 2))[::-1][::-1] + '1'
            # bit (i-1) of b is digit i (from the bottom); build the digit string from the top
            digits = [1] + [(b >> (i - 1)) & 1 for i in range(1, L - 1)] + [1]     # low to high
            v = ro.polyval(digits, k)
            y = math.isqrt(v)
            if y * y == v:
                sols.append((k, ''.join(map(str, reversed(digits))), y))
        elif line.startswith('BSUM'):
            bsum = line
    assert bsum
    k0max = 0
    if L % 2 == 1:
        m = (L - 1) // 2
        for bits in range(part, 1 << (2 * m - 1), np_):
            c = [1] + [(bits >> (i - 1)) & 1 for i in range(1, 2 * m)] + [1]
            D, P, R = ro.runge_data(c, m)
            k0max = max(k0max, r2.k0h_of(D, P, R, m))
    print('#', bsum)
    for k, pat, y in sorted(sols):
        if k >= 3:
            print(f'SOL {L} {k} {pat} {y}')
    n = lambda f: sum(1 for s in sols if f(s[0]))
    kmin = int(os.environ.get('KMIN', '2'))
    print(f'BRUTE L={L} k in [{kmin}, {KB}) part {part}/{np_}: survivors {nsurv}; solutions k=2: {n(lambda k: k == 2)}, '
          f'k=3: {n(lambda k: k == 3)}, k=4: {n(lambda k: k == 4)}, 5<=k<KB: {n(lambda k: k >= 5)}; '
          f'max Runge k0h over these patterns: {k0max} ({"covered" if KB >= k0max else "NOT covered"} by KB; '
          f'with KMIN > 2 only the union of the k ranges counts)')


if __name__ == '__main__':
    main()
