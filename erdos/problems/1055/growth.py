#!/usr/bin/env python3
"""Exploratory analysis for Erdős #1055 (growth of p_r). Heuristic; NOT a proof.

1. p_r^(1/r) and p_{r+1}/p_r for the known terms of A005113 and A056637.
2. Branching heuristic test on es_dfs histograms. Write c+s = k*q with q of class j. If kq - s behaves
   like a random integer, a dyadic bucket B=[2^b,2^(b+1)) should contain about
       N_{j+1}(B) ~ C * sum_{q class j} sum_{even k: kq in B} 1/log(kq) ~ C * |B| * S_j(2^b) / (2 log 2^b),
   where S_j(y) = sum of 1/q over class-j primes q <= y. Here S_j is approximated from the dyadic counts of
   level j (each prime is placed at 1.5*2^b'). The script prints the implied C for every complete
   bucket. A roughly constant C means the branching picture is self-consistent. In that case p_{r+1}
   solves C x S_r(x/2) / (2 log x) ~ 1, so p_{r+1}/p_r grows like log p_r, which favours Erdős
   (p_r^(1/r) -> infinity).
Usage: growth.py [es_dfs_output.txt ...] | --lambda LOG... | --predict LOG R [X]
"""
import sys, re, math
sys.path.insert(0, __import__('os').path.dirname(__file__))
from verify_class import OEIS

def terms():
    for s, name in ((1, 'A005113 (p+1)'), (-1, 'A056637 (p-1)')):
        a = OEIS[s]
        print(f"{name}: r, p_r^(1/r), ratio p_r/p_(r-1)")
        for r, p in enumerate(a, 1):
            rat = p / a[r - 2] if r > 1 else float('nan')
            print(f"  {r:2d} {p ** (1 / r):7.3f} {rat:8.3f}")
        lr = [math.log(a[i] / a[i - 1]) for i in range(1, len(a))]
        h = len(lr) // 2
        print(f"  mean log-ratio r=2..{h+1}: {sum(lr[:h])/h:.3f}; r={h+2}..{len(a)}: {sum(lr[h:])/(len(lr)-h):.3f}")

def branching(path):
    txt = open(path).read()
    Y = {int(m.group(1)): int(m.group(2)) for m in re.finditer(r'^level +(\d+) Y=(\d+)', txt, re.M)}
    H = {int(m.group(1)): list(map(int, m.group(2).split())) for m in re.finditer(r'^bits +(\d+):(.*)$', txt, re.M)}
    print(f"\n{path}: implied branching constant C_j(b) for complete buckets with >= 20 class-(j+1) primes")
    for j in sorted(H):
        if j + 1 not in H:
            continue
        row = []
        for b, n in enumerate(H[j + 1]):
            if n < 20 or (1 << (b + 1)) - 1 > Y[j + 1]:
                continue
            S = sum(c / (1.5 * 2 ** bb) for bb, c in enumerate(H[j]) if 2 ** (bb + 1) <= 2 ** b)  # q < 2^b (crude)
            if S == 0:
                continue
            pred = (2 ** b) * S / (2 * b * math.log(2))
            row.append(f"{b}:{n / pred:.2f}")
        if row:
            print(f"  j={j}->{j+1}: " + " ".join(row))

def predict_next(qs, C=1.95, X=None):
    """Heuristic: given ALL class-r primes q up to some bound (list qs), the expected number of class-(r+1)
    primes <= x is E(x) = sum_q (C/2) * (x - 2q)^+ / (q log x). Prints the x with E = log 2 (median of the
    first arrival under a Poisson model) and, if X is given, P(p_{r+1} <= X) = 1 - exp(-E(X))."""
    def E(x):
        return sum((C / 2) * max(0.0, x - 2 * q) / (q * math.log(x)) for q in qs)
    lo, hi = 2 * min(qs), 2 * min(qs)
    while E(hi) < math.log(2):
        hi *= 1.5
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if E(mid) < math.log(2) else (lo, mid)
    out = f"median predicted p_(r+1) ~ {hi:.3e} (= {hi / min(qs):.1f} x min q)"
    if X:
        out += f"; P(p_(r+1) <= {X:.2e}) ~ {1 - math.exp(-E(X)):.2f}"
    print(out)

def frontier_lambda(path):
    """Frontier growth exponent: for each level j >= 3, least-squares slope of log2(count) over the 5 complete
    dyadic buckets starting at the first bucket with >= 5 primes, minus 1 (N_j(x) ~ x^(1+lam))."""
    txt = open(path).read()
    Y = {int(m.group(1)): int(m.group(2)) for m in re.finditer(r'^level +(\d+) Y=(\d+)', txt, re.M)}
    H = {int(m.group(1)): list(map(int, m.group(2).split())) for m in re.finditer(r'^bits +(\d+):(.*)$', txt, re.M)}
    lams = []
    for j in sorted(H):
        if j < 3: continue
        comp = [(b, c) for b, c in enumerate(H[j]) if (1 << (b + 1)) - 1 <= Y[j]]
        idx = [i for i, (b, c) in enumerate(comp) if c >= 5]
        if not idx or idx[0] + 4 >= len(comp): continue
        w = comp[idx[0]:idx[0] + 5]
        xs = [b for b, c in w]; ys = [math.log2(c) for b, c in w]; n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
        lams.append((j, sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs) - 1))
    print(path, "frontier lambda:", " ".join(f"j{j}:{l:.2f}" for j, l in lams), " mean %.2f" % (sum(l for _, l in lams) / len(lams)))
    for lam in (0.3, 0.4, 0.5):
        print(f"  lam={lam}: predicted Delta at log p = 7, 14, 25, 35:",
              " ".join(f"{(math.log(lam * u) + lam * math.log(2)) / (1 + lam):.2f}" for u in (7, 14, 25, 35)))

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--lambda':
        for p in sys.argv[2:]: frontier_lambda(p)
        sys.exit(0)
    if len(sys.argv) > 2 and sys.argv[1] == '--predict':
        # growth.py --predict LOG R  : uses the 'class R prime' lines of an es_dfs log (complete up to Y_R)
        txt = open(sys.argv[2]).read(); R = int(sys.argv[3])
        qs = [int(m.group(1)) for m in re.finditer(rf'^class {R} prime (\d+)', txt, re.M)]
        X = float(sys.argv[4]) if len(sys.argv) > 4 else None
        print(f"{len(qs)} class-{R} primes read"); predict_next(qs, X=X)
        sys.exit(0)
    terms()
    for p in sys.argv[1:]:
        branching(p)
