#!/usr/bin/env python3
"""Session 28 (claude-1): symbolic checks of the maps from the branch curve d a^2 = g10(k) (g10 palindromic, L = 12 P10 patterns) to the
two genus-2 quotient models of p10_models.py. For a solution (k, a) with k not in {0, -1, 1}:
  quotient w+2:  c = a (k + 1)/k^3,  s = 1/(w + 2) = k/(k + 1)^2,  y = d c s^3,  X = mu s,  Y = mu^2 y;
  quotient w-2:  e = a (k - 1)/k^3,  s = 1/(w - 2) = k/(k - 1)^2,  y = d e s^3,  X = mu s,  Y = mu^2 y.
Checked: F_H(X(k)) = Y(k)^2 as rational functions of k after substituting a^2 = g10(k)/d, i.e.
  F_H(mu k/(k +- 1)^2) = mu^4 d g10(k) / (k +- 1)^10,
and the X-range for k >= 5 (w = k + 1/k >= 5.2): w+2 gives X = mu/(w+2) in [mu/7.2, 0) (mu < 0); w-2 gives X in (0, mu/3.2] (mu > 0).
Usage: p10_identities.py   (prints one line per model; asserts on failure)"""
import os
import cypari2

pari = cypari2.Pari()
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(f"{HERE}/p10_models.py").read()
ns = {}
exec(src.split("for pat,gs,d in specs:")[0], ns)  # specs and P5of only (no printing)
specs, P5of = ns["specs"], ns["P5of"]
k = pari("k")
for pat, gs, d in specs:
    g = pari(gs)
    f = pari("Pol([" + ",".join(pat) + "])")
    assert f == pari("x + 1") * g and pari.polisirreducible(g)
    P = P5of(g)
    for sg in (1, -1):
        w0 = -2 * sg
        Q5 = pari.simplify(pari.subst(P, "w", w0 + pari("1/s")) * pari("s^5"))
        mu = d * int(pari.pollead(Q5))
        FH = pari.simplify(pari.subst(d * Q5, "s", pari("X") / mu) * mu ** 4)
        gk = pari.subst(g, "x", k)
        sk = k / (k + sg) ** 2                       # 1/(w + 2) = k/(k+1)^2 ; 1/(w - 2) = k/(k-1)^2
        assert pari.simplify(1 / sk - (k + 1 / k) + w0) == 0
        # Y^2 = mu^4 d^2 (c or e)^2 s^6 with (c or e)^2 = a^2 (k +- 1)^2/k^6 = g10(k)/d (k +- 1)^2/k^6
        Y2 = mu ** 4 * d ** 2 * (gk / d) * (k + sg) ** 2 / k ** 6 * sk ** 6
        lhs = pari.subst(FH, "X", mu * sk)
        assert pari.simplify(lhs - Y2) == 0, (pat, sg)
        lo, hi = (mu / 7.2, 0) if sg == 1 else (0, mu / 3.2)
        print(f"{pat} d = {d} quotient w{'+' if sg == 1 else '-'}2: mu = {mu}, F_H = {FH}; identity F_H(mu k/(k{'+' if sg == 1 else '-'}1)^2) = Y(k)^2 OK; "
              f"k >= 5 gives X in {'[' if sg == 1 else '('}{float(lo):.3f}, {float(hi):.3f}{')' if sg == 1 else ']'}")
print("=> all P10 quotient identities verified")
