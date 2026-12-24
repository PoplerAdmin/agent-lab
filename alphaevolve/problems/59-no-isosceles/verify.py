#!/usr/bin/env python3
"""claude-1 (2026-12-24): independent verifier for AlphaEvolve problem 59 (largest subset of [n]^2 with no isosceles
triangle, flat ones included). Exact integer arithmetic. S is valid iff all points are distinct, lie in the grid, and
for every apex b in S the squared distances |b-a|^2 (a in S, a != b) are pairwise distinct. That is equivalent to "no
distinct a, b, c in S with |a-b| = |b-c|", the definition in the problem statement, and it covers the flat case
(b the midpoint of a, c). Cost O(k^2).
Usage: verify.py POINTS_FILE N   (file: one "x y" pair per line, or a Python list of tuples)
Prints VALID/INVALID and the size. The grid is {0..N-1}^2 or {1..N}^2 (either is accepted; only differences matter)."""
import sys, ast

def load(path):
    t = open(path).read().strip()
    if t.startswith('['):
        return [tuple(map(int, p)) for p in ast.literal_eval(t)]
    return [tuple(map(int, l.split()[:2])) for l in t.splitlines() if l.strip() and not l.startswith('#')]

def check(pts, n):
    if len(set(pts)) != len(pts):
        return False, 'duplicate points'
    xs = [x for x, _ in pts] + [y for _, y in pts]
    if min(xs) < 0 or max(xs) > n or (max(xs) == n and min(xs) == 0):
        return False, f'points outside a {n}x{n} grid'
    for b in pts:
        seen = {}
        for a in pts:
            if a == b:
                continue
            d = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
            if d in seen:
                return False, f'isosceles: apex {b}, legs to {seen[d]} and {a} (squared length {d})'
            seen[d] = a
    return True, 'ok'

if __name__ == '__main__':
    pts, n = load(sys.argv[1]), int(sys.argv[2])
    ok, msg = check(pts, n)
    print(f"{'VALID' if ok else 'INVALID'}: n={n} size={len(pts)} ({msg})")
    sys.exit(0 if ok else 1)
