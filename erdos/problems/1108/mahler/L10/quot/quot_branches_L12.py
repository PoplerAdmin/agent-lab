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
from math import gcd, isqrt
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

# ---------- P10 (CONDITIONAL part): f = (x + 1) g10, g10 PALINDROMIC of degree 10 (p10_models.py, p10_identities.py) ----------
# red_branches with A = g10: d = 1 Runge and exactly one other open branch d. On d a^2 = g10(k), w = k + 1/k, g10(k) = k^5 P5(w):
#   quotient w+2: s = 1/(w+2) = k/(k+1)^2, X = mu s, Y = mu^2 d (a (k+1)/k^3) s^3;  quotient w-2: s = 1/(w-2) = k/(k-1)^2, same with k-1;
#   H_q: Y^2 = F_H(X) (monic integral quintic, mu = d * lead(s^5 P5(-+2 + 1/s))); F_H(mu k/(k+-1)^2) = mu^4 d g10(k)/(k+-1)^10 (checked).
# A pattern is excluded when, for ONE quotient q: red_descent gives dim Sel^2(J_H) = 1 and J_H(Q)[2] = 0 (so rank <= 1), grrg_chabauty.py
# gives H(Q) = {inf} + [points], each point is checked on H and none has X = mu k/(k+-1)^2 with an integer k >= 5, and the decision is
# cross-checked: negative control (known point hidden) says NOT decided, or (degree-2 generator) the run without the deciding prime
# (_alt) gives the same H(Q). Missing or undecided outputs (job c1-quot-1, run_quot1.sh) are reported as 'pending'.
ns = {}
exec(open(f"{HERE}/p10_models.py").read().split("for pat,gs,d in specs:")[0], ns)
k = pari("k")
for pat, gs, d in ns["specs"]:
    g = pari(gs)
    f = pari("Pol([" + ",".join(pat) + "])")
    assert f == pari("x + 1") * g and pari.polisirreducible(g) and pari.polrecip(g) == g
    blk = RB.split(f"pattern {pat}:")[1].split("\npattern ")[0]
    mm = re.search(re.escape(f"A = {g} (Res = ") + r"(\d+)\): (.*)", blk)
    st = dict(re.findall(r"d = (\d+): ([A-Za-z]+)", mm.group(2)))
    kmax = max([int(x) for x in re.findall(r"Kmax = (\d+)", mm.group(2))] + [5])
    small = [kk for kk in range(5, kmax + 1) if isqrt(int(pari.subst(f, "x", kk))) ** 2 == int(pari.subst(f, "x", kk))]
    br_ok = st.get("1") == "Runge" and [dd for dd, s in st.items() if s == "OPEN"] == [str(d)] and not small
    P = ns["P5of"](g)
    msgs, ok, rank0 = [], False, False
    for sg, q in ((1, "w+2"), (-1, "w-2")):
        w0 = -2 * sg
        Q5 = pari.simplify(pari.subst(P, "w", w0 + pari("1/s")) * pari("s^5"))
        mu = d * int(pari.pollead(Q5))
        FH = pari.simplify(pari.subst(d * Q5, "s", pari("X") / mu) * mu ** 4)
        assert pari.pollead(FH) == 1 and all(pari.denominator(c) == 1 for c in pari.Vec(FH)) and pari.polisirreducible(FH)
        sk = k / (k + sg) ** 2
        assert pari.simplify(pari.subst(FH, "X", mu * sk) - mu ** 4 * d * pari.subst(g, "x", k) / (k + sg) ** 10) == 0
        FHs = str(FH)
        tag = "wm2" if (pat, q) == ("101001100101", "w-2") else q
        rdf, grf = f"{HERE}/out_red_descent_P{pat}_{q}.txt", f"{HERE}/out_grrg_P{pat}_{tag}.txt"
        rd = open(rdf).read() if os.path.exists(rdf) else ""
        gr = open(grf).read() if os.path.exists(grf) else ""
        # Rank-0 path (session 29): dim Sel^2(J_H) = 0 => J_H(Q)/2J_H(Q) = 0, so J_H(Q) is finite of odd order. For an odd prime p of
        # good reduction, J_H(Q)_tors injects into J_H(F_p), so #J_H(Q) | gcd_p #J_H(F_p). If that gcd is 1, J_H(Q) = 0 and every
        # P in H(Q) has [P - inf] = 0, i.e. P = inf (genus 2): H(Q) = {inf}, so the branch has no k (X = mu k/(k+-1)^2 is finite for k >= 5).
        if re.search(r"^=> F = " + re.escape(FHs) + r": dim Sel\^2 = 0, dim J\(Q\)\[2\] = 0; 0 <= rank J\(Q\) <= 0;", rd, re.M):
            DH, gg, used = pari.poldisc(FH), 0, []
            for p in range(3, 200):
                if pari.isprime(p) and DH % p:
                    nJ = int(pari.subst(pari.hyperellcharpoly(pari(f"Mod(1,{p})") * FH), "x", 1))
                    gg, used = gcd(gg, nJ), used + [(p, nJ)]
            aff = pari.hyperellratpoints(FH, 10**4)
            assert gg != 1 or len(aff) == 0, f"{pat} {q}: affine point on H although J_H(Q) = 0: bug"
            good = gg == 1
            msgs.append(f"{q}: mu = {mu}, H: Y^2 = {FHs}; dim Sel^2 = 0 (rank 0, J(Q)[2] = 0); #J(F_p) for p = 3, 5, 7, ...: "
                        f"{[nJ for _, nJ in used[:6]]}; gcd over {len(used)} odd good p < 200 = {gg}; affine points of height <= 1e4: "
                        f"{len(aff)} -> {'H(Q) = {inf}: decided' if good else 'not usable'}")
            ok, rank0 = ok or good, rank0 or good
            continue
        ok_rd = re.search(r"^=> F = " + re.escape(FHs) + r": dim Sel\^2 = 1, dim J\(Q\)\[2\] = 0;", rd, re.M)
        dec = re.search(r"^=> C\(Q\) = \{inf\} \+ \[(.*?)\] \(conditional on rank J\(Q\) <= 1", gr, re.M)
        if not (ok_rd and dec and ("F = " + FHs + ";") in gr):
            msgs.append(f"{q}: pending (dim Sel^2 = 1: {bool(ok_rd)}, H(Q) decided: {bool(dec)})")
            continue
        pts = re.findall(r"\('([^']*)', '([^']*)'\)", dec.group(1))
        assert all(pari.subst(FH, "X", pari(x0)) == pari(y0) ** 2 for x0, y0 in pts)
        bad = []
        for x0, _ in pts:
            X0 = pari(x0)
            rts = [k] if X0 == 0 else [r for r in pari.nfroots(None, X0 * (k + sg) ** 2 - mu * k)]
            bad += [int(r) for r in rts if r != k and pari.denominator(r) == 1 and r >= 5]
        ctlf, altf = f"{HERE}/out_negctl_grrg_P{pat}_{tag}.txt", f"{HERE}/out_grrg_P{pat}_{q}_alt.txt"
        ctl = os.path.exists(ctlf) and re.search(r"^=> NOT decided", open(ctlf).read(), re.M)
        alt = os.path.exists(altf) and re.search(r"^=> C\(Q\) = \{inf\} \+ \[" + re.escape(dec.group(1)) + r"\]", open(altf).read(), re.M)
        good = not bad and bool(ctl or alt)
        msgs.append(f"{q}: mu = {mu}, H: Y^2 = {FHs}; dim Sel^2 = 1; H(Q) = {{inf}} + {pts}; k >= 5 among them: {bad or 'none'}; "
                    f"control NOT decided: {bool(ctl)}; alt run agrees: {bool(alt)} -> {'decided' if good else 'not usable'}")
        ok = ok or good
    print(f"{pat}: A = g10 = {g} (palindromic), Res = {mm.group(1)}, branches {st}; direct check [5, {kmax}]: {small or 'no square'}; "
          + "; ".join(msgs))
    if br_ok and ok:
        n += 1
        cond = "dim Sel^2(J_H) = 0 (rank 0, J_H(Q) = 0 by #J_H(F_p))" if rank0 else "dim Sel^2(J_H) = 1"
        print(f"=> {pat}: EXCLUDED (conditional on {cond}: d = 1 Runge, d = {d} via a genus-2 quotient H of the branch curve, "
              f"H(Q) gives no k >= 5)")
print(f"=> {n} L = 12 patterns excluded by this script")
