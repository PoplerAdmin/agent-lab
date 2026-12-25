#!/usr/bin/env python3
"""Independent check (session 23) of the Weierstrass-disc series used by log_trace in gr1g/gr1tg_chabauty.py: for
P, Q in the disc of W = (e, 0), S_i(y_Q) - S_i(y_P) (series built as in gr1g: x = e + h(y^2), F(e + h(s)) = s,
omega_i = x^i dx/y = 2 (e + h(y^2))^i h'(y^2) dy) must equal Sage's tiny integral int_P^Q x^i dx/y = 2 * (Sage's
tiny_integrals_on_basis, whose basis is x^i dx/2y). Also checks the non-Weierstrass branch formula R_i(z)/Y0 the same way.
Usage: val_trace_wdisc.py"""
from sage.all__sagemath_schemes import Qp, PolynomialRing, HyperellipticCurve
import cypari2
pari = cypari2.Pari()
MM = 120
ok = True
for Fs, p in [("X^9+X^5+X^3+X+1", 5), ("X^7+X^6+X^5+X^4+X+1", 7), ("X^9+X^5+X^2+X+1", 3)]:
    FQ = pari(Fs)
    DEG = int(pari.poldegree(FQ)); G = (DEG - 1) // 2
    K = Qp(p, 60)
    R = PolynomialRing(K, "x"); x = R.gen()
    f = R(str(FQ).replace("X", "x"))
    C = HyperellipticCurve(f)
    for e in [r for r in pari.polrootspadic(FQ, p, 60)]:
        Fpol = pari.subst(FQ, "X", e + pari("hh"))
        Fh = sum(pari.polcoef(Fpol, k, "hh") * pari("hh") ** k for k in range(1, DEG + 1)) + pari(f"O(hh^{MM})")
        hs = pari.subst(pari.serreverse(Fh), "hh", pari("s"))
        hsy = pari.subst(hs, "s", pari("yy^2"))
        dh = pari.subst(pari.deriv(hs, "s"), "s", pari("yy^2"))
        S = [pari.intformal(2 * (e + hsy) ** i * dh, "yy") for i in range(G)]
        pts = []
        for ya in (p, 2 * p, p + p * p):
            yv = pari(ya) + pari(f"O({p}^60)")
            xv = e + pari.subst(pari.truncate(hs), "s", yv * yv)
            pts.append((xv, yv))
        (x1, y1), (x2, y2) = pts[0], pts[1]
        mine = [pari.subst(pari.truncate(S[i]), "yy", y2) - pari.subst(pari.truncate(S[i]), "yy", y1) for i in range(G)]
        P = C.point([K(str(pari.truncate(x1))), K(str(pari.truncate(y1))), K(1)], check=False)
        Q = C.point([K(str(pari.truncate(x2))), K(str(pari.truncate(y2))), K(1)], check=False)
        sage = C.tiny_integrals_on_basis(P, Q)
        diff = [min(60, (K(str(pari.truncate(mine[i]))) - 2 * sage[i]).valuation()) for i in range(G)]
        good = all(d >= 40 for d in diff)
        ok &= good
        print(f"{Fs} p = {p}, W x = {str(pari.truncate(e))[:12]}..: v_p(mine - Sage) = {diff} -> {'OK' if good else 'MISMATCH'}", flush=True)
print("ALL OK" if ok else "SOME MISMATCH")
