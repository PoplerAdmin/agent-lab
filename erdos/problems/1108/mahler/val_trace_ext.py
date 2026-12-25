"""Session 23 validation of the F_(p^f) branch of log_trace0 in gr1g_chabauty.py.

Test: with GR1G_FORCE_EXT=1, every non-Weierstrass F_p root group of a kernel divisor is routed through the Q_q code
(Q_q = Q_p[wq]/(wq - x0), f = 1: Newton square root of the branch series over Q_q, Ser in the varhigher variable, trace over
Q_q[X]/U0, Tr_{Q_q/Q_p}). The logs of the multiples cK (c = 1..6, dumped via GR1G_DUMP) must agree with the default code path
(branch (b)) to the working precision.  Not covered: polhensellift over Z_q and the Frobenius-conjugate trace for f > 1 (those
are checked only by the linearity test log(cK) = c log(K) inside gr1g and by the negative control
L10/out_negctl_gr1g_1010001101_ext_drop0_p3.txt).

Run: .venv/bin/python erdos/problems/1108/mahler/val_trace_ext.py   (about 1 min)
"""
import ast
import os
import subprocess
import sys
import tempfile

import cypari2

pari = cypari2.Pari()
HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
CASES = [("X^9+X^8+X^5+X^3+1", "3"), ("X^9+X^7+X^5+X+1", "5")]  # 1100101001 at p = 3, 1010100011 at p = 5


def val(x, p):
    try:
        return int(pari.valuation(x, p))
    except TypeError:  # +oo: exactly equal
        return 10 ** 9


ok = True
with tempfile.TemporaryDirectory() as td:
    for F, p in CASES:
        dumps = []
        for mode in ("0", "1"):
            fn = os.path.join(td, f"d_{p}_{mode}.txt")
            env = dict(os.environ, GR1G_FORCE_EXT=mode, GR1G_DUMP=fn, GR1G_CMAX="6", GR1G_LMAX="8")
            try:
                subprocess.run([PY, "-u", os.path.join(HERE, "gr1g_chabauty.py"), F, p], env=env, timeout=50,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except subprocess.TimeoutExpired:
                pass  # the dump is written per multiple, before the sieve
            dumps.append(open(fn).read().splitlines() if os.path.exists(fn) else [])
        n = min(len(dumps[0]), len(dumps[1]))
        if n == 0:
            print(F, p, ": no dumped multiples -> FAIL")
            ok = False
            continue
        for x, y in zip(dumps[0][:n], dumps[1][:n]):
            a, b = ast.literal_eval(x), ast.literal_eval(y)
            assert a[:4] == b[:4], "different divisors in the two runs"
            pp = a[0]
            agree = min(val(pari(s) - pari(t), pp) for s, t in zip(a[4], b[4]))
            need = min(a[5], b[5]) - 5
            good = agree >= need
            ok &= good
            print(f"{F} p = {pp} c = {a[1]}: default vs forced-Q_q agree to v_p >= {'exact' if agree >= 10 ** 9 else agree}"
                  f" (precisions {a[5]:.1f}, {b[5]:.1f}) {'OK' if good else 'FAIL'}")
print("ALL OK" if ok else "FAILURES")
