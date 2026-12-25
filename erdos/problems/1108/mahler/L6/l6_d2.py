#!/usr/bin/env python3
"""Mahler #1108, L = 6, the d = 2 branches left open by l6_reducible.py: f_a = (x+1) B(x), k + 1 = 2a^2, B(k) = 2b^2. The genus-1
quartic Q_a: v^2 = 2B(x) (v = 2b) has the rational point (1, 2), so Q_a is isomorphic over Q to its Jacobian (PARI ellfromeqn).
If ellrank proves rank 0, then #Q_a(Q) = #E(Q)_tors. Q_a has no rational point at infinity (leading coefficient 2 is not a
square), so if a height search finds exactly #E_tors affine points, Q_a(Q) is completely known.
Usage: l6_d2.py
"""
import cypari2

pari = cypari2.Pari()
pari.allocatemem(10**9)
for pat, B in [("100111", "x^4-x^3+x^2+1"), ("110011", "x^4+1"), ("111001", "x^4+x^2-x+1")]:
    assert pari.subst(pari(B), "x", 1) == 2
    E = pari.ellminimalmodel(pari.ellinit(pari.ellfromeqn(pari(f"y^2-2*({B})"))))
    rk = pari.ellrank(E)
    nt = int(pari.elltors(E)[0])
    pts = pari.hyperellratpoints(pari(f"2*({B})"), 3000)
    xs = sorted(set(str(P[0]) for P in pts))
    verdict = ""
    if int(rk[1]) == 0:
        assert len(pts) == nt, "point count does not match the torsion order"
        ks = [int(P[0]) for P in pts if str(pari.type(P[0])) == "t_INT" and int(P[0]) >= 5]
        verdict = f"rank 0: Q(Q) = the {nt} points found, x in {xs}; integral k >= 5: {ks} -> pattern {pat} has NO solution for k >= 5"
    else:
        verdict = f"rank bounds {rk[0]}..{rk[1]}: infinitely many rational points, d = 2 branch stays OPEN (needs integral points on Q_a)"
    print(f"pattern {pat}: B = {B}; Jacobian {[str(c) for c in E[:5]]}, conductor {pari.ellglobalred(E)[0]}, torsion {nt}; "
          f"points of height <= 3000: x in {xs}; {verdict}")
