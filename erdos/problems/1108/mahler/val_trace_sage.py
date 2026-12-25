#!/usr/bin/env python3
"""Independent check (session 23) of log_trace (gr1g_chabauty.py) against Sage's Coleman integration (Kedlaya/Frobenius,
Balakrishnan-Bradshaw-Kedlaya; passagemath): for a dumped kernel element cK = [D - d inf] (GR1G_DUMP lines (p, c, u, v, log)) whose
u splits over Q_p into linear factors with p-integral, non-Weierstrass roots, log(cK)_i = sum_j int_inf^{P_j} x^i dx/y
= sum_j (1/2) int_{iota P_j}^{P_j} x^i dx/y = sum_j Sage.coleman_integrals_on_basis(iota P_j, P_j)[i] (Sage's basis is x^i dx/2y).
Usage: val_trace_sage.py 'F(X)' dumpfile [prec]"""
import ast
import sys
from sage.all__sagemath_schemes import Qp, PolynomialRing, HyperellipticCurve
import cypari2
pari = cypari2.Pari()
FQ = pari(sys.argv[1])
DEG = int(pari.poldegree(FQ)); G = (DEG - 1) // 2
prec = int(sys.argv[3]) if len(sys.argv) > 3 else 40
ok, n = True, 0
for line in open(sys.argv[2]):
    p, c, us, vs, logs, lprec = ast.literal_eval(line)
    u, v = pari(us), pari(vs)
    fac = pari.factorpadic(u, p, prec + 20)
    lin = all(int(pari.poldegree(fac[0][j])) == 1 and int(fac[1][j]) == 1 for j in range(int(pari.matsize(fac)[0])))
    if not lin:
        continue
    xs = [-pari.polcoef(fac[0][j], 0) / pari.polcoef(fac[0][j], 1) for j in range(int(pari.matsize(fac)[0]))]
    if any(x != 0 and int(pari.valuation(x, p)) < 0 for x in xs):
        continue
    if any(int(pari.valuation(pari.subst(FQ, "X", x), p)) > 0 for x in xs):
        continue
    K = Qp(p, prec)
    R = PolynomialRing(K, "x")
    C = HyperellipticCurve(R(str(FQ).replace("X", "x")))
    tot = [K(0)] * (2 * G)
    for x in xs:
        y = pari.subst(v, "X", x)
        X_, Y_ = K(str(pari.truncate(x))), K(str(pari.truncate(y)))
        P = C.point([X_, Y_, K(1)], check=False)
        iP = C.point([X_, -Y_, K(1)], check=False)
        I = C.coleman_integrals_on_basis(iP, P)
        tot = [tot[i] + I[i] for i in range(2 * G)]
    diffs = [(tot[i] - K(str(logs[i]))).valuation() for i in range(G)]
    good = all(d >= min(prec, lprec) - 8 for d in diffs)
    ok &= good
    n += 1
    print(f"p = {p}, c = {c}: {len(xs)} Q_p-rational affine points; v_p(Sage - trace log) = {diffs}; v_p(log) = "
          f"{[K(str(l)).valuation() for l in logs]} -> {'OK' if good else 'MISMATCH'}", flush=True)
print(f"=> {n} kernel elements compared: {'ALL OK' if ok and n else ('NONE COMPARABLE' if not n else 'MISMATCH')}")
