#!/usr/bin/env python3
"""Odd-degree quotient models for the open d > 1 branches (mahler/NOTES.md 'Next ideas'): k + 1 = d a^2, g(k) = d b^2 gives
(a, b) on C: b^2 = h(a^2), h(t) = g(dt - 1)/d; the quotient by (a, b) -> (-a, -b) is D: y^2 = t h(t), t = a^2, y = ab.
Monic integral model: with lead = leading coefficient of t h(t) and n = deg, T = lead * t, Y = lead^((n-1)/2) y:
Y^2 = lead^(n-1) * (T/lead) h(T/lead) (checked monic and integral). Lists the factorisation and the small rational points.
Usage: quotient_models.py"""
import cypari2
pari = cypari2.Pari()
cases = []
# L = 8 [1,6] patterns with d > 1 (from out_l8_lin6.txt)
for pat, d in [("10000001", 7), ("10001101", 2), ("10010011", 2), ("10011111", 5), ("10110001", 2), ("10110111", 7),
               ("11001001", 2), ("11001111", 3), ("11101101", 7), ("11110011", 3), ("11111001", 5)]:
    f = pari("+".join(f"{c}*x^{7 - i}" for i, c in enumerate(pat)))
    g = pari.divrem(f, pari("x+1"))[0]
    cases.append((f"L8 {pat}", d, g))
# L = 6 d = 2 branches: f = (x+1) B(x)
for pat in ["100111", "111001"]:
    f = pari("+".join(f"{c}*x^{5 - i}" for i, c in enumerate(pat)))
    cases.append((f"L6 {pat}", 2, pari.divrem(f, pari("x+1"))[0]))
for name, d, g in cases:
    h = pari.subst(g, "x", pari(f"{d}*t-1")) / d
    assert all(pari.denominator(pari.polcoef(h, j, "t")) == 1 for j in range(int(pari.poldegree(h, "t")) + 1)), (name, h)
    th = pari("t") * h
    n = int(pari.poldegree(th, "t"))
    lead = pari.pollead(th, "t")
    FD = pari.subst(th, "t", pari("T") / lead) * lead ** (n - 1)
    assert pari.pollead(FD, "T") == 1 and all(pari.denominator(pari.polcoef(FD, j, "T")) == 1 for j in range(n + 1))
    fa = pari.factor(h)
    pts = pari.hyperellratpoints(th, 2000)
    ts = sorted(set(str(P[0]) for P in pts))
    print(f"{name} d = {d}: h(t) = {h}; factor degrees of h: {[int(pari.poldegree(fa[0][i], 't')) for i in range(int(pari.matsize(fa)[0]))]}; "
          f"genus {(n - 1) // 2}; monic model Y^2 = {FD}; rational t on y^2 = t h(t) (height <= 2000): {ts}", flush=True)
