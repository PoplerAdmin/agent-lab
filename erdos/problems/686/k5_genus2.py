#!/usr/bin/env python3
"""#686, N = 4, k = 5: explicit genus-2 quotient.
With t = 2n+6, T = 2m+6, F(t) = t^5 - 20 t^3 + 64 t, the equation F(T) = 4 F(t) with u = T/t, s = t^2 (t != 0) is
    s^2 (u^5 - 4) - 20 s (u^3 - 4) + 64 (u - 4) = 0,
so the discriminant 400(u^3-4)^2 - 256(u-4)(u^5-4) = 16 h(u) must be a rational square:
    H: w^2 = h(u) = 9u^6 + 64u^5 - 200u^3 + 64u + 144   (genus 2; s = (10(u^3-4) +- 2w)/(u^5-4)).
Prints the rational points of H up to the given height and, for each one, the s values and whether s is a
rational square with T, t integers. Usage: k5_genus2.py [height]"""
import sys
import cypari2
from fractions import Fraction
from math import isqrt
pari = cypari2.Pari()
H = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
assert pari('(20*(x^3-4))^2-4*(x^5-4)*64*(x-4) - 16*(9*x^6+64*x^5-200*x^3+64*x+144)') == 0
pts = pari.hyperellratpoints(pari('9*x^6+64*x^5-200*x^3+64*x+144'), H)
def issq(q):
    q = Fraction(q)
    return q >= 0 and isqrt(q.numerator) ** 2 == q.numerator and isqrt(q.denominator) ** 2 == q.denominator
seen = set()
for P in pts:
    u = Fraction(str(P[0])); w = Fraction(str(P[1]))
    if u in seen: continue
    seen.add(u)
    out = []
    if u ** 5 == 4: continue
    for sg in (1, -1):
        s = (10 * (u ** 3 - 4) + sg * 2 * abs(w)) / (u ** 5 - 4)
        tag = ""
        if issq(s):
            t = Fraction(isqrt(s.numerator), isqrt(s.denominator)); T = u * t
            tag = f" t={t} T={T}" + (" INTEGRAL" if t.denominator == 1 and T.denominator == 1 else "")
        out.append(f"s={s}{tag}")
    print(f"u={u} |w|={abs(w)}: " + "; ".join(out))
print(f"{len(seen)} distinct u with height <= {H} (plus the 2 points at infinity, leading coeff 9 = 3^2)")
