#!/usr/bin/env python3
"""Session 28 (claude-1): L = 12 reducible patterns closed through a QUOTIENT of their last open branch curve (UNCONDITIONAL part).

Branch lemma (red_branches.py; L12/out_red_branches_L12.txt): for a sub-product A of the Q-factors of f, B = f/A, and k >= 5 with f(k) a
square, A(k) = d a^2 and B(k) = d b^2 with d squarefree, d | rad Res(A, B). A pattern is excluded once, for ONE choice of A, every
branch d is shown to contain no k >= 5 (and red_branches' direct check of small k passed).

Here A = Phi14 = x^6 - x^5 + x^4 - x^3 + x^2 - x + 1 (palindromic). red_branches closes d = 1 (Runge); the line must show exactly one
other open branch, d = 7. On  7 a^2 = Phi14(k):  Phi14(k) = k^3 P3(w), w = k + 1/k, P3(w) = w^3 - w^2 - 2w + 1. The function
c = a (k + 1)/k^2 is invariant under (k, a) -> (1/k, a/k^3), and 7 c^2 = P3(w) (w + 2), so (w, Y) = (w, 7c) lies on
    C: Y^2 = 7 P3(w) (w + 2)     (quartic, squarefree; leading coefficient 7 is not a square, so no rational point at infinity).
C(Q) contains (-2, 0), so C is isomorphic over Q to its Jacobian E = ellfromeqn(C). PARI: ellrank(E) = [0, 0] (2-descent upper bound
0) and #E(Q)_tors = 1, so #C(Q) = 1 and C(Q) = {(-2, 0)}. Then w = k + 1/k = -2, i.e. k = -1: no k >= 5 in the branch d = 7.
(The other quotient, Y^2 = 7 P3(w)(w - 2), has rank 1 and is not used.) Also checked: the identity 7 c^2 = P3(w)(w+2) symbolically.
Also: 100000000001 (f(k) = k^11 + 1): y^2 - k^11 = 1 has no solution with k >= 2 by Mihailescu's theorem (Catalan's conjecture,
J. reine angew. Math. 572 (2004) 167-195; the only solution of x^a - y^b = 1 in integers > 1 is 3^2 - 2^3), as used at L = 10 for
1000000001.
Usage: quot_branches_L12.py   -> '=> <pattern>: EXCLUDED ...' lines (out_quot_branches_L12.txt)
"""
import os
import re
from math import isqrt
import cypari2

pari = cypari2.Pari()
HERE = os.path.dirname(os.path.abspath(__file__))
L12 = os.path.join(os.path.dirname(os.path.dirname(HERE)), "L12")
RB = open(f"{L12}/out_red_branches_L12.txt").read()
PHI14 = "x^6 - x^5 + x^4 - x^3 + x^2 - x + 1"
A = pari(PHI14)
P3 = pari("w^3 - w^2 - 2*w + 1")
assert pari.simplify(pari.subst(P3, "w", pari("x + 1/x")) * pari("x^3") - A) == 0
# 7 c^2 = P3(w)(w + 2) for c = a (k+1)/k^2 and 7 a^2 = A(k):  c^2 = A(k)/7 * (k+1)^2/k^4
assert pari.simplify(A / 7 * pari("(x+1)^2/x^4") - pari.subst(P3 * pari("w + 2"), "w", pari("x + 1/x")) / 7) == 0
q = 7 * P3 * pari("w + 2")
assert pari.issquarefree(q) and not pari.issquare(pari.pollead(q))
E = pari.ellinit(pari.ellfromeqn(pari("Y^2") - q))
rk = pari.ellrank(E)
tors = int(pari.elltors(E)[0])
pts = sorted({(str(P[0]), str(P[1])) for P in pari.hyperellratpoints(q, 10**4)})
an = int(pari.ellanalyticrank(E)[0])
okC = int(rk[1]) == 0 and len(pts) == tors and pts == [("-2", "0")]
print(f"C: Y^2 = {q}; Jacobian {[int(c) for c in E[:5]]}: ellrank bounds [{int(rk[0])}, {int(rk[1])}], analytic rank {an}, "
      f"#tors = {tors}; C(Q) found: {pts} -> C(Q) = {{(-2, 0)}}: {okC} (w = -2 <=> k = -1)")
n = 0
for blk in re.split(r"\n(?=pattern )", RB):
    m = re.match(r"pattern (\d{12}): f = \[(.*?)\]: OPEN", blk)
    if not m:
        continue
    pat = m.group(1)
    mm = re.search(re.escape(f"A = {PHI14} (Res = ") + r"(\d+)\): (.*)", blk)
    if not mm:
        continue
    st = dict(re.findall(r"d = (\d+): ([A-Za-z]+)", mm.group(2)))
    opn = [d for d, s in st.items() if s == "OPEN"]
    f = pari("Pol([" + ",".join(pat) + "])")
    assert pari.subst(f, "x", 0) == 1 and pari.divrem(f, A)[1] == 0
    kmax = max([int(x) for x in re.findall(r"Kmax = (\d+)", mm.group(2))] + [5])
    small = [k for k in range(5, kmax + 1) if isqrt(int(pari.subst(f, "x", k))) ** 2 == int(pari.subst(f, "x", k))]
    ok = okC and opn == ["7"] and st.get("1") == "Runge" and not small
    print(f"{pat}: A = Phi14, Res = {mm.group(1)}, branches {st}; direct check k in [5, {kmax}]: {small or 'no square'}")
    if ok:
        n += 1
        print(f"=> {pat}: EXCLUDED (unconditional: A = Phi14, d = 1 Runge, d = 7 via the rank-0 quotient C)")
# Mihailescu
assert pari("Pol([1,0,0,0,0,0,0,0,0,0,0,1])") == pari("x^11 + 1")
print("=> 100000000001: EXCLUDED (unconditional: k^11 + 1 = y^2 contradicts Mihailescu's theorem for k >= 2)")
n += 1

# ---------- E10 (session 28, CONDITIONAL part): A = g10 EVEN, g10(x) = G(x^2), deg G = 5 ----------
# Branch d (prime, the only open one besides d = 1 Runge): d a^2 = G(v), v = k^2. With U = d v and V = d^3 a:
#   H: V^2 = F_H(U) = d^5 G(U/d)   (monic integral quintic; genus 2).
# grrg_chabauty.py (rank 1, generator [(d, d^3) - inf], the image of k = +-1) gives H(Q) = {inf, (d, +-d^3)}, conditional on
# dim Sel^2(J_H) = 1 (red_descent; J_H(Q)[2] = 0 since F_H is irreducible). So v = 1, k = +-1: the branch has no k >= 5.
# Each decision has a negative control (x = d hidden) that must say NOT decided.
for pat, Gs, d in [("110000110011", "v^5 + v^2 + 1", 3), ("111100111111", "v^5 + v^4 + v^2 + v + 1", 5),
                   ("111111001111", "v^5 + v^4 + v^3 + v + 1", 5), ("111111110011", "v^5 + v^4 + v^3 + v^2 + 1", 5)]:
    f = pari("Pol([" + ",".join(pat) + "])")
    G = pari(Gs)
    g10 = pari.subst(G, "v", pari("x^2"))
    assert pari.divrem(f, g10)[1] == 0 and pari.divrem(f, g10)[0] == pari("x + 1") and pari.polisirreducible(G)
    blk = RB.split(f"pattern {pat}:")[1].split("\npattern ")[0]
    mm = re.search(re.escape(f"A = {g10} (Res = ") + r"(\d+)\): (.*)", blk)
    st = dict(re.findall(r"d = (\d+): ([A-Za-z]+)", mm.group(2)))
    kmax = max([int(x) for x in re.findall(r"Kmax = (\d+)", mm.group(2))] + [5])
    small = [k for k in range(5, kmax + 1) if isqrt(int(pari.subst(f, "x", k))) ** 2 == int(pari.subst(f, "x", k))]
    FH = pari.simplify(pari.subst(G, "v", pari("X") / d) * d ** 5)
    assert pari.pollead(FH) == 1 and all(pari.denominator(c) == 1 for c in pari.Vec(FH)) and pari.polisirreducible(FH)
    assert pari.subst(FH, "X", d) == d ** 6 * pari.subst(G, "v", 1) / d and pari.subst(G, "v", 1) == d  # (d, d^3) on H
    FHs = str(FH)
    rd = open(f"{HERE}/out_red_descent_E{pat}.txt").read()
    ok_rd = re.search(r"^=> F = " + re.escape(FHs) + r": dim Sel\^2 = 1, dim J\(Q\)\[2\] = 0; 1 <= rank J\(Q\) <= 1", rd, re.M)
    dec = re.search(r"^=> C\(Q\) = \{inf\} \+ \[\('" + str(d) + r"', '" + str(d ** 3) + r"'\), \('" + str(d) + r"', '-" + str(d ** 3) + r"'\)\]",
                    open(f"{HERE}/out_grrg_E{pat}.txt").read(), re.M)
    assert ("F = " + FHs) in open(f"{HERE}/out_grrg_E{pat}.txt").read()
    ctl = re.search(r"^=> NOT decided", open(f"{HERE}/out_negctl_grrg_E{pat}.txt").read(), re.M)
    ok = st.get("1") == "Runge" and [k for k, s in st.items() if s == "OPEN"] == [str(d)] and not small and ok_rd and dec and ctl
    print(f"{pat}: A = g10 = {g10} = G(x^2), Res = {mm.group(1)}, branches {st}; direct check [5, {kmax}]: {small or 'no square'}; "
          f"H: V^2 = {FHs}; dim Sel^2 = 1: {bool(ok_rd)}; H(Q) = {{inf, ({d}, +-{d ** 3})}}: {bool(dec)}; control NOT decided: {bool(ctl)}")
    if ok:
        n += 1
        print(f"=> {pat}: EXCLUDED (conditional on dim Sel^2(J_H) = 1: d = 1 Runge, d = {d} via the genus-2 curve H, H(Q) gives k = +-1 only)")
print(f"=> {n} L = 12 patterns excluded by this script")
