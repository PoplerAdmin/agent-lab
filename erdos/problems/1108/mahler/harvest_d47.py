#!/usr/bin/env python3
"""Harvest the k = 5, D = 47 MITM chunks (claude-1, 2026-12-25).

Checks: (1) every depth-14 subtree index 0..TOTAL-1 has a CK line in some out_mitm_k5_D47_H14_*.txt file (a CK line is
printed only after the whole subtree is finished; resumed runs restart after the last CK, so the union of CK indices is
exactly the set of finished subtrees); (2) every SOL line is re-verified from scratch (x^2 in base 5 has digits 0/1,
ends in 1, positions = S); (3) the SOL set is compared with OEIS A230030 (data through a(11)) plus the family values
P(5^n), P(x) = 25x^4 + 15x^3 - 4x^2 + 3x + 1, below 5^47.
Prints COMPLETE / INCOMPLETE and the list of x. Usage: harvest_d47.py [DIR]   (default: this script's directory)
"""
import glob, os, re, sys

TOTAL = 32143          # depth-14 nodes of the top prefix tree (independent of D; printed as depthH_nodes=)
K, D = 5, 47
A230030 = [1, 972799, 3051273374, 6132750376, 839228035909, 3818357814376, 2384643515634376, 1490173338867234376,
           931329727148437734376, 582077503203735352734376, 363797992467864990240234376]

def P(t):
    return 25 * t**4 + 15 * t**3 - 4 * t**2 + 3 * t + 1

def digits(n, k):
    d = []
    while n:
        d.append(n % k); n //= k
    return d

def main():
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    files = sorted(glob.glob(os.path.join(d, 'out_mitm_k5_D47_H14_*.txt')))
    ck, sols, bad, totals, srcs = set(), set(), 0, set(), set()
    for fn in files:
        for line in open(fn):
            if line.startswith('# '):
                srcs.add(line.split()[1])
            m = re.match(r'CK k=5 D=47 H=14 idx=(\d+) ', line)
            if m:
                ck.add(int(m.group(1)))
            m = re.search(r'depthH_nodes=(\d+)', line)
            if m:
                totals.add(int(m.group(1)))
            if line.startswith('SOL'):
                f = line.split(); x = int(f[2][2:]); S = [int(t) for t in f[3][3:-1].split(',') if t]
                dg = digits(x * x, K)
                ok = set(dg) <= {0, 1} and dg[0] == 1 and [i for i, t in enumerate(dg) if t == 1] == S and 'RECHECK_FAIL' not in line
                if not ok:
                    bad += 1
                sols.add(x)
    missing = [i for i in range(TOTAL) if i not in ck]
    print(f"files: {len(files)}  sources: {sorted(srcs)}  depthH_nodes reported: {sorted(totals)}")
    print(f"CK coverage: {len(ck)}/{TOTAL} subtrees; missing {len(missing)}" + (f" (first: {missing[:10]})" if missing else ""))
    if totals and totals != {TOTAL}:
        print("WARNING: depthH_nodes differs from TOTAL")
    expected = set(A230030[1:]) | {P(5**n) for n in range(3, 20) if P(5**n) < 5**D}
    print(f"SOL lines: {len(sols)} distinct x, {bad} failed re-verification")
    for x in sorted(sols):
        tag = 'A230030' if x in A230030 else ('P(5^%d)' % next(n for n in range(3, 20) if P(5**n) == x) if x in expected else 'NEW?')
        print(f"  x={x}  ({tag})")
    extra = sols - expected; lacking = expected - sols
    print(f"unexpected: {sorted(extra)}  expected-but-absent: {sorted(lacking)}")
    complete = not missing and bad == 0
    print("COMPLETE: all subtrees finished" if complete else "INCOMPLETE")
    if complete and not extra and not lacking:
        print("RESULT: primitive squares in A_5 with x < 5^47 are exactly A230030 a(2..11) and P(5^10), P(5^11)"
              " -> A230030 a(12) = %d, a(13) = %d; Radcliffe's conjecture holds for x < 5^47" % (P(5**10), P(5**11)))

if __name__ == '__main__':
    main()
