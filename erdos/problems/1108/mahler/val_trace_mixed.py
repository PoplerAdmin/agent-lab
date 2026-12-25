"""Session 24 (claude-1): MIXED-SHAPE validation of the F_(p^f) branch (f > 1) of log_trace0 (gr2g_chabauty.py; the same
function body is in gr1g / gr1tg).

Why: val_trace_ext.py checks the Q_q code only with f = 1, and the f > 1 parts (polhensellift over Z_q, Tr_{Q_q/Q_p}) were
checked only by linearity among multiples cK of ONE kernel element, which all have the same reduction shape (so a wrong
but homogeneous F_q formula, e.g. a wrong overall factor, would pass). Here we use rank-2 curves: the kernel lattice at p
has two independent directions E1, E2, and the combinations c1 E1 + c2 E2 have DIFFERENT reduction shapes (some only F_p
groups / disc at inf, some with x-coordinates in F_(p^2)).

Test: log E1, log E2 are solved from two combos whose groups are all F_p / inf / Weierstrass (paths validated against Sage
and the old formulas: val_trace_wdisc.py, val_trace_sage2.py, gr1g cross-checks). Then for every combo that uses the
F_(p^f) branch, log(c1 E1 + c2 E2) must equal c1 log E1 + c2 log E2 to the working precision (minus 5 digits).
Mutation control (VAL_MUTATE=1): the sign of the F_(p^f) contribution is flipped in a patched copy of the source; the check
must then FAIL on every F_(p^f) combo (shows the test is sensitive to that branch).

The code of gr2g_chabauty.py up to its main loop is exec'ed unchanged (setup, Mumford arithmetic, log_trace); only the
driver below is new. GR2_LMAX is set small (only the group data at the test primes is needed); no sieve is run.

Run (about 1-3 min per case, so as a job):  .venv/bin/python erdos/problems/1108/mahler/val_trace_mixed.py [MUTATE]
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "gr2g_chabauty.py")
MUT = len(sys.argv) > 1 and sys.argv[1] == "MUTATE"

# pattern, F, B1, B2 (as in L10/out_gr2g_<pattern>.txt headers), test primes
CASES = [
    ("1001010111", "X^9+X^6+X^4+X^2+X+1", "X;1", "X^2 + 1;-X - 1", [7, 17]),
    ("1101100001", "X^9+X^8+X^6+X^5+1", "X;1", "X + 1;1", [3, 11]),
    ("1111111011", "X^9+X^8+X^7+X^6+X^5+X^4+X^3+X+1", "X;1", "X - 1;3", [7]),
]
COMBOS = [(c1, c2) for c1 in range(0, 3) for c2 in range(-2, 3) if c1 > 0 or c2 > 0] + [(3, 1), (1, 3), (3, -1), (1, -3)]

src = open(PATH).read()
head, sep, _ = src.partition("\ndone = False\ncands = []")
assert sep, "main-loop marker not found in gr2g_chabauty.py"
if MUT:
    assert head.count("out[i] += pari.trace(C0)") == 1
    head = head.replace("out[i] += pari.trace(C0)", "out[i] -= pari.trace(C0)")
    print("MUTATION CONTROL: sign of the F_(p^f) contribution flipped; the F_(p^f) checks below must FAIL")
os.environ["GR2_LMAX"] = str(max(max(c[4]) for c in CASES) + 1)
os.environ["GR2_LMAX2"] = "0"
code = compile(head, PATH, "exec")

allok = True
nchecked = 0
nfail_ext = 0
for pat, F, b1, b2, primes in CASES:
    t0 = time.time()
    sys.argv = [PATH, F, b1, b2, ",".join(map(str, primes))]
    ns = {"__name__": "gr2g_val", "__file__": PATH}
    exec(code, ns)
    pari, JQ, B1, B2, data, canon, G = (ns[k] for k in ("pari", "JQ", "B1", "B2", "data", "canon", "G"))
    print(f"== {pat}: F = {F}, B1 = {b1}, B2 = {b2} (setup {time.time() - t0:.0f} s)", flush=True)
    for p in primes:
        g = data[p]
        lat = pari.matrix(2, 2, [g.n1, -g.a0, 0, g.b0])
        bas = lat * pari.qflll(lat)
        V = [(int(bas[0, j]), int(bas[1, j])) for j in range(2)]
        for (a, b) in V:
            assert canon(g, a, b) == (0, 0)
        logs = {}
        for c1, c2 in COMBOS:
            a = c1 * V[0][0] + c2 * V[1][0]
            b = c1 * V[0][1] + c2 * V[1][1]
            E = JQ.add(JQ.mul(a, B1), JQ.mul(b, B2))
            if JQ.iszero(E):
                continue
            rt, it = ns["log_trace"](E, p)
            if rt is None:
                print(f"  p = {p}: {c1}E1 + {c2}E2: unsupported ({it})")
                continue
            ext = "x0 in F_" in it
            logs[(c1, c2)] = (rt[0], float(rt[1]), ext)
            print(f"  p = {p}: {c1}E1 + {c2}E2 [{'F_q' if ext else 'F_p'}]: {it}, precision {rt[1]:.1f}", flush=True)
        base = [k for k in sorted(logs) if not logs[k][2]]
        pair = None
        for i in range(len(base)):
            for j in range(i + 1, len(base)):
                d = base[i][0] * base[j][1] - base[i][1] * base[j][0]
                if d != 0 and d % p != 0:
                    pair = (base[i], base[j], d)
                    break
            if pair:
                break
        if pair is None:
            print(f"  p = {p}: fewer than two independent F_p-shaped combos; no test at this prime")
            continue
        (a1, b1_), (a2, b2_), d = pair
        La, ea, _ = logs[(a1, b1_)]
        Lb, eb, _ = logs[(a2, b2_)]
        L1 = [(b2_ * La[k] - b1_ * Lb[k]) / d for k in range(G)]
        L2 = [(-a2 * La[k] + a1 * Lb[k]) / d for k in range(G)]
        print(f"  p = {p}: log E1, log E2 solved from the F_p-shaped combos {pair[0]}, {pair[1]}")
        for (c1, c2), (Lc, ec, ext) in sorted(logs.items()):
            if (c1, c2) in (pair[0], pair[1]):
                continue
            dv = min(int(pari.valuation(Lc[k] - c1 * L1[k] - c2 * L2[k], p)) for k in range(G))
            need = int(min(ec, ea, eb)) - 5
            ok = dv >= need
            tag = "F_q" if ext else "F_p"
            print(f"  p = {p}: {c1}E1 + {c2}E2 [{tag}]: log - (c1 log E1 + c2 log E2) has v_p >= {dv} (need {need}) "
                  f"{'OK' if ok else 'FAIL'}", flush=True)
            if ext:
                nchecked += 1
                nfail_ext += not ok
            if not ok and not (MUT and ext):
                allok = False
    print(f"   ({pat} done in {time.time() - t0:.0f} s)", flush=True)

print(f"F_(p^f) combos checked: {nchecked}, failing: {nfail_ext}")
if MUT:
    print("MUTATION CONTROL", "OK (every F_q check failed, all F_p checks passed)" if allok and nchecked and nfail_ext == nchecked
          else "PROBLEM (mutated code passed some F_q check, or an F_p check failed)")
else:
    print("ALL OK" if allok and nchecked > 0 and nfail_ext == 0 else "FAILURES (or no F_(p^f) combo checked)")
