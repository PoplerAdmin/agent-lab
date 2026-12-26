#!/usr/bin/env python3
"""Session 28 (claude-1): close two (1, 8) L = 10 patterns through QUOTIENTS of their last open branch curve.

Setting (red_branches.py, out_red_branches_L10.txt): f = (x + 1) g(x), g monic of degree 8, R = Res(x + 1, g) = g(-1) > 0.
For k >= 5 with f(k) a square: k + 1 = d a^2 and g(k) = d b^2 with d squarefree, d | rad R (both factors are positive). The branch
d = 1 is closed by red_branches (Runge, with the direct check k in [5, Kmax]); this script re-checks that line and the direct check.
The remaining branch is d = R (R squarefree prime here), i.e. a rational point (k, b) on  E_d: d b^2 = g(k), with k >= 5 an integer.

Case 1100000011: f = (x + 1)(x^8 + 1), R = 2. g(k) = G(v) with v = k^2, G(v) = v^4 + 1, so (v, Y) = (k^2, 2b) lies on
    C: Y^2 = 2 v^4 + 2   (genus 1, smooth, has the points (+-1, +-2); no rational point at infinity since 2 is not a square).
  C has a rational point, so C is isomorphic over Q to its Jacobian E = ellfromeqn(C). If rank E(Q) = 0 (ellrank upper bound 0, from
  PARI's 2-descent) then #C(Q) = #E(Q)_tors; when that many points are found by hyperellratpoints, C(Q) is exactly the found set.
  Then v = k^2 is in {x-coordinates of C(Q)} = {-1, 1}, so k = +-1 < 5. UNCONDITIONAL (PARI ellrank / elltors).

Case 1011001101: f = (x + 1) g, g = x^8 - x^7 + 2x^6 - x^5 + x^4 - x^3 + 2x^2 - x + 1 (palindromic), R = 11.
  g(k) = k^4 P(w) with w = k + 1/k, P(w) = w^4 - w^3 - 2w^2 + 2w - 1. The involution (k, b) -> (1/k, -b/k^4) of E_11 has invariants
  w and e = (b/k^2)(k - 1/k), and 11 e^2 = P(w)(w^2 - 4) (genus 2). With s = 1/(w - 2), y = 11 e s^3:  y^2 = 11 R5(s),
  R5(s) = s^4 P(2 + 1/s) (4s + 1) (degree 5, leading coefficient 12). With X = 132 s, Y = 132^2 y:
    H: Y^2 = F_H(X) = 132^4 * 11 * R5(X/132)   (monic integral quintic, F_H = (X + 33) * quartic).
  A solution k >= 5 gives w = k + 1/k > 2, hence a rational point of H with X = 132 k/(k - 1)^2 in (0, 41.25]. This script checks the
  identity F_H(132 k/(k-1)^2) = 132^4 * 11 * g(k) (k + 1)^2/(k - 1)^10 symbolically (so Y = 132^2 * 11 * b (k + 1)/(k - 1)^5 for
  d b^2 = g(k)), i.e. the map is well defined on every solution.
  H(Q) = {inf, (-33, 0)}: grrg_chabauty.py in 2-torsion mode (J_H(Q)[2] = Z/2 = <T>, T = [(-33, 0) - inf]) with the degree-2
  generator B = (X^2 - 1023X - 82764; -44286X - 3354120) decides BOTH classes eps = 0, 1 (out_grrg_H1011001101_e{0,1}.txt); B and T
  are independent in J/2J and red_descent gives dim Sel^2(J_H) = 2 (out_red_descent_H1011001101.txt), so rank J_H(Q) = 1.
  Negative control: class 1 with (-33, 0) hidden is NOT decided (out_negctl_grrg_H1011001101_e1.txt). Class 0 contains only inf, which
  cannot be hidden; as a consistency check class 0 is decided again without p = 5 (at p = 17; out_grrg_H1011001101_e0_no5.txt).
  No rational point of H has X > 0, so the branch d = 11 is empty. CONDITIONAL on dim Sel^2(J_H) = 2 (in-house 2-descent).
Usage: quot_branches.py   (run from anywhere; prints checks and '=> ...' verdict lines)
"""
import os
import re
from math import isqrt
import cypari2

pari = cypari2.Pari()
HERE = os.path.dirname(os.path.abspath(__file__))
L10 = os.path.dirname(HERE)
RB = open(f"{L10}/out_red_branches_L10.txt").read()


def fpat(pat):
    n = len(pat) - 1
    return pari("+".join(f"x^{n - i}" for i, c in enumerate(pat) if c == "1"))


def check_common(pat, g_str, R):
    f = fpat(pat)
    g = pari(g_str)
    assert f == pari("x + 1") * g, "factorisation"
    assert pari.polisirreducible(g) and pari.pollead(g) == 1 and pari.poldegree(g) == 8
    assert int(pari.subst(g, "x", -1)) == R == int(pari.polresultant(pari("x + 1"), g)), "resultant"
    assert pari.isprime(R), "R prime: the branches are d = 1 and d = R"
    blk = RB.split(f"pattern {pat}:")[1].split("\npattern ")[0]
    m = re.search(re.escape(f"A = {g_str} (Res = {R}): d = 1: Runge") + r" \(.*?Kmax = (\d+)\); d = " + str(R) + ": OPEN", blk)
    assert m, "red_branches line for d = 1 (Runge) not found"
    kmax = int(m.group(1))
    sq = [k for k in range(5, kmax + 1) if isqrt(int(pari.subst(f, "x", k))) ** 2 == int(pari.subst(f, "x", k))]
    assert not sq, f"direct check found squares at {sq}"
    print(f"{pat}: f = (x + 1)({g_str}), R = {R}; branch d = 1 closed by red_branches (Runge, Kmax = {kmax}; direct check k in [5, {kmax}]: "
          f"no square, re-checked); remaining branch d = {R}: {R} b^2 = g(k)")
    return f, g


# ---------- case 1100000011 ----------
f, g = check_common("1100000011", "x^8 + 1", 2)
assert g == pari.subst(pari("v^4 + 1"), "v", pari("x^2"))
E = pari.ellinit(pari.ellfromeqn(pari("Y^2 - (2*v^4 + 2)")))
rk = pari.ellrank(E)
lo, hi = int(rk[0]), int(rk[1])
tors = int(pari.elltors(E)[0])
an = int(pari.ellanalyticrank(E)[0])
pts = sorted({(int(P[0]), int(P[1])) for P in pari.hyperellratpoints(pari("2*v^4 + 2"), 10**4)})
print(f"  C: Y^2 = 2 v^4 + 2 (v = k^2, Y = 2b); Jacobian E = {[int(c) for c in E[:5]]}: ellrank bounds [{lo}, {hi}], analytic rank {an}, "
      f"#E(Q)_tors = {tors}; points found: {pts}")
ok1 = hi == 0 and len(pts) == tors and pari.issquarefree(pari("2*v^4 + 2"))
vs = sorted({v for v, _ in pts})
ok1 = ok1 and all(not (v >= 25 and isqrt(v) ** 2 == v) for v in vs)
print(f"=> 1100000011: {'EXCLUDED (unconditional: rank E(Q) = 0, C(Q) = the ' + str(tors) + ' points found, v = k^2 in ' + str(vs) + ' gives k = +-1)' if ok1 else 'NOT closed'}")

# ---------- case 1011001101 ----------
gs = "x^8 - x^7 + 2*x^6 - x^5 + x^4 - x^3 + 2*x^2 - x + 1"
f, g = check_common("1011001101", gs, 11)
P = pari("w^4 - w^3 - 2*w^2 + 2*w - 1")
assert pari.simplify(pari.subst(P, "w", pari("x + 1/x")) * pari("x^4") - g) == 0, "g(k) = k^4 P(k + 1/k)"
Q4 = pari.simplify(pari.subst(P, "w", pari("2 + 1/s")) * pari("s^4"))
R5 = Q4 * pari("4*s + 1")
assert pari.simplify(pari.subst(P * pari("w^2 - 4"), "w", pari("2 + 1/s")) * pari("s^6") - R5) == 0
FH = pari.simplify(pari.subst(11 * R5, "s", pari("X/132")) * 132 ** 4)
FH_str = "X^5 + 649*X^4 + 113256*X^3 + 8433216*X^2 + 278296128*X + 3339553536"
assert FH == pari(FH_str) and pari.pollead(FH) == 1
fa = pari.factor(FH)
assert len(fa[0]) == 2 and fa[0][0] == pari("X + 33") and pari.poldisc(FH) != 0
# the map k -> X = 132 k/(k-1)^2 sends every solution of 11 b^2 = g(k) to H: F_H(X(k)) = 132^4 11 g(k) (k+1)^2/(k-1)^10
lhs = pari.subst(FH, "X", pari("132*x/(x-1)^2"))
rhs = 132 ** 4 * 11 * g * pari("(x+1)^2/(x-1)^10")
assert pari.simplify(lhs - rhs) == 0, "map identity"
print(f"  H: Y^2 = {FH_str} = {fa[0][0]} * ({fa[0][1]}); identity F_H(132k/(k-1)^2) = 132^4*11*g(k)(k+1)^2/(k-1)^10 checked; "
      f"k >= 5 gives X in (0, 41.25]")
rd = open(f"{HERE}/out_red_descent_H1011001101.txt").read()
ok_rd = re.search(r"^=> F = " + re.escape(FH_str) + r": dim Sel\^2 = 2, dim J\(Q\)\[2\] = 1; 0 <= rank J\(Q\) <= 1", rd, re.M)
dec = {}
for e in (0, 1):
    t = open(f"{HERE}/out_grrg_H1011001101_e{e}.txt").read()
    assert ("F = " + FH_str) in t
    dec[e] = re.search(rf"^=> CLASS eps = {e}: every rational point of class {e} is in \{{inf\}} \+ \[\] \+ Weierstrass \[\('-33', '0'\)\]", t, re.M)
    assert re.search(r"^=> B1\.\.B1, T independent in J\(Q\)/2J\(Q\)", t, re.M)
ctl = re.search(r"^=> CLASS eps = 1: NOT decided", open(f"{HERE}/out_negctl_grrg_H1011001101_e1.txt").read(), re.M)
cons = re.search(r"^=> CLASS eps = 0: every rational point", open(f"{HERE}/out_grrg_H1011001101_e0_no5.txt").read(), re.M)
print(f"  dim Sel^2(J_H) = 2 (red_descent): {bool(ok_rd)}; class 0 decided: {bool(dec[0])}; class 1 decided: {bool(dec[1])}; "
      f"control (class 1, (-33,0) hidden) NOT decided: {bool(ctl)}; class 0 again without p = 5: {bool(cons)}")
ok2 = all([ok_rd, dec[0], dec[1], ctl, cons])
print(f"=> 1011001101: {'EXCLUDED (conditional on dim Sel^2(J_H) = 2: H(Q) = {inf, (-33, 0)} has no point with X > 0)' if ok2 else 'NOT closed'}")
