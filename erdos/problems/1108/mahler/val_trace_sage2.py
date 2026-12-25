#!/usr/bin/env python3
"""Independent check (session 23) of log_trace in gr1g_chabauty.py against Sage's Coleman integration (Frobenius, Kedlaya;
passagemath). Builds divisors D = sum_j P_j from Q_p-points P_j = (x_j, y_j), x_j = x0 + a_j p (x_j rational, y_j = +-sqrt F(x_j)
in Q_p, non-Weierstrass discs with F(x0) a square), u = prod (X - x_j), v = Lagrange interpolation, with as many points near
(x0, Y0) as near (x0, -Y0) in every disc, so the sign sum vanishes. Then log_trace(u, v)_i must equal
sum_j int_inf^{P_j} x^i dx/y = sum_j Sage.coleman_integrals_on_basis(iota P_j, P_j)[i] (Sage basis x^i dx/2y; int_inf^P = (1/2)
int_{iota P}^P). Negative test: a pair with both points near (x0, Y0) must trip log_trace's sign-sum assertion.
Usage: val_trace_sage2.py 'F(X)' p   (loads gr1g_chabauty.py via runpy with primes '2', i.e. setup only)"""
import os
import runpy
import sys
import types
_m = types.ModuleType("sage.misc.profiler")  # passagemath lacks sage.misc.profiler; Sage uses it only for timing printouts


class _Profiler:
    def __init__(self, *a, **k):
        pass

    def __call__(self, *a, **k):
        pass


_m.Profiler = _Profiler
sys.modules["sage.misc.profiler"] = _m
from sage.all__sagemath_schemes import Qp, PolynomialRing, HyperellipticCurve  # noqa: E402
Fs, p = sys.argv[1], int(sys.argv[2])
here = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("GR1G_LMAX", "6")
sys.argv = [f"{here}/gr1g_chabauty.py", Fs, "2"]
ns = runpy.run_path(f"{here}/gr1g_chabauty.py", run_name="__main__")
pari, log_trace, G = ns["pari"], ns["log_trace"], ns["G"]
FQ = pari(Fs)
PREC = 60
K = Qp(p, PREC)
R = PolynomialRing(K, "x")
C = HyperellipticCurve(R(Fs.replace("X", "x")))
sqdiscs = [x0 for x0 in range(p) if int(pari.subst(FQ, "X", x0)) % p and int(pari.kronecker(int(pari.subst(FQ, "X", x0)), p)) == 1]
print(f"F = {Fs}, p = {p}: square non-Weierstrass discs x0 in {sqdiscs}")


def ysqrt(x, sign_ref):
    y = pari.sqrt(pari.subst(FQ, "X", x) + pari(f"O({p}^{PREC + 20})"))
    return y if (pari.truncate(y) - sign_ref) % p == 0 else -y


def build(pts):
    u = pari(1)
    for x, y in pts:
        u = u * (pari("X") - x)
    v = pari(0)
    for j, (xj, yj) in enumerate(pts):
        term = yj
        for k, (xk, yk) in enumerate(pts):
            if k != j:
                term = term * (pari("X") - xk) / (xj - xk)
        v = v + term
    return (u, v)


def sage_sum(pts):
    tot = [K(0)] * (2 * G)
    for x, y in pts:
        X_, Y_ = K(str(x)), K(str(pari.truncate(y)))
        I = C.coleman_integrals_on_basis(C.point([X_, -Y_, K(1)], check=False), C.point([X_, Y_, K(1)], check=False))
        tot = [tot[i] + I[i] for i in range(2 * G)]
    return tot


tests = []
for x0 in sqdiscs[:2]:
    Y0 = int(pari.truncate(pari.sqrt(pari.subst(FQ, "X", x0) + pari(f"O({p})"))))
    tests.append([(pari(x0 + p), ysqrt(pari(x0 + p), Y0)), (pari(x0 + 2 * p), ysqrt(pari(x0 + 2 * p), -Y0))])
if len(sqdiscs) >= 2:
    tests.append(tests[0] + tests[1])
ok = True
for pts in tests:
    res, info = log_trace(build(pts), p)
    S = sage_sum(pts)
    d = [(S[i] - K(str(pari.truncate(res[0][i])))).valuation() for i in range(G)]
    good = all(di >= min(PREC, res[1]) - 8 for di in d)
    ok &= good
    print(f"  {len(pts)} points, x = {[str(x) for x, y in pts]}: {info}; v_p(Sage - trace) = {d}, "
          f"v_p(log) = {[K(str(pari.truncate(r))).valuation() for r in res[0]]} -> {'OK' if good else 'MISMATCH'}", flush=True)
x0 = sqdiscs[0]
Y0 = int(pari.truncate(pari.sqrt(pari.subst(FQ, "X", x0) + pari(f"O({p})"))))
bad = [(pari(x0 + p), ysqrt(pari(x0 + p), Y0)), (pari(x0 + 2 * p), ysqrt(pari(x0 + 2 * p), Y0))]
try:
    log_trace(build(bad), p)
    print("  negative test: sign-sum assertion NOT triggered -> FAIL")
    ok = False
except AssertionError as e:
    print(f"  negative test (both points near (x0, +Y0)): assertion triggered as required ({e})")
print("=> ALL OK" if ok else "=> FAILURES")
