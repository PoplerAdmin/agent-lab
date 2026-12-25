#!/usr/bin/env python3
"""Chabauty-Coleman at p = 5 for C7: Y^2 = F(X) = X^7 - 28X^5 + 224X^3 - 448X + 320  (= 64(4T_7(X/4)+5), Y = 8w).

Goal (Conjecture (U_7)): C7(Q) = {inf, (4, +-24), (-4, +-8)}, i.e. 4T_7(v)+5 is a square only for v = +-1.
(Rewritten in session 19: the session-18 draft was left half-edited and failed its own linearity check.)

Input claimed elsewhere:
  (R) rank J(Q) = 2: cp_descent.py 7 gives dim Sel^2(J/Q) = 2 and J(Q)[2] = 0 (F irreducible), and E1, E2 are
      independent in J(Q)/2J(Q).  [CLAIMED]
  D1 = [(4,24) - inf] = -2 E1 and D2 = [(-4,8) - inf] = -2 E2 (checked here), so D1, D2 generate a finite-index
  subgroup of J(Q).
Method (exact rational arithmetic for the divisors; 5-adic numbers with explicit precision for the logs):
  1. #J(F_5) = 106 (PARI hyperellcharpoly). D_j = -2E_j reduces into 2J(F_5), which has order 53, so 53 D_j lies in
     the kernel of reduction. K1 = 53 D1, K2 = 53 D2 are computed exactly by Cantor's algorithm.
  2. For a kernel element K = c1 K1 + c2 K2 whose Mumford pair [u, v] has ALL its points in the residue disc of inf
     (every root of u has v_5(x) < 0), log_i(K) = sum_k Phi_i(t_k), t = X^3/Y (a uniformiser at inf), where
     Phi_i(t) = int_0^t omega_i, omega_i = X^i dX/Y = -s^(1-i) t (ds/dt) dt, s = 1/X = t^2 G(s),
     G(s) = 1 - 28s^2 + 224s^4 - 448s^6 + 320s^7 (s in Z[[t]], so Phi_i has coefficients of valuation >= -log_5 m).
     sum_k t_k^m = Tr(tau^m), tau = X^3/v(X) mod u, from the characteristic polynomial of tau by Newton's identities
     in Q_5 (division-free). Tail beyond M terms: v_5 >= m*mu - log_5(m), mu = min v_5(t_k) (Newton polygon).
     Only elements of this shape are used (no other residue discs are needed for the logs).
  3. Pick two such elements A, B with independent (c1, c2). Then omega = a0 w0 + a1 w1 + a2 w2, a = log A x log B
     (cross product), annihilates log(J(Q)) (by (R)). Linearity check: for every further element C of the right shape,
     log C must equal alpha log A + beta log B to the working precision.
  4. C7(F_5) by brute force = {inf, (4,+-24), (-4,+-8) mod 5, Weierstrass (0,0)}. omega-bar = reduction of the
     5-primitive a. The x^i dX/Y (i = 0, 1, 2) are a Z_5-basis of the regular differentials (odd degree, monic, p odd).
     Residue-disc bound (Coleman; McCallum-Poonen survey, section 5; we only need n = 0, proved directly): let z be a
     local coordinate on the disc of Q-bar with the disc's Q_5-points <-> z in 5Z_5 and omega = (b0 + b1 z + ...) dz,
     b_k in Z_5 (z = x - x0 at affine non-Weierstrass points, z = y at a Weierstrass point, z = t at inf). If omega-bar
     does not vanish at Q-bar, b0 is a unit, and lambda(5 tau) = c + 5 b0 tau + sum_{k>=1} b_k 5^(k+1) tau^(k+1)/(k+1)
     with v_5(5^(k+1)/(k+1)) >= 2 > 1 for k >= 1; by Strassmann lambda has at most ONE zero with tau in Z_5.
     Affine non-Weierstrass discs: each contains a known rational point. Weierstrass disc: the Q_5-point W (Hensel)
     has 2[W - inf] = 0, so lambda(W) = 0, and W is irrational (F irreducible), so the disc has no rational point.
  5. Disc at inf: omega-bar may vanish to order 4 there (4 >= p - 2), so it is done by hand: rational points have
     t in 5Z_5; lambda(5 tau) = sum_m lambda_m 5^m tau^m, and its Newton polygon / Strassmann bound counts the zeros
     with tau in Z_5 (tau = 0 is inf). Only zeros of integral valuation can be Q_5-points.
Usage: c7_chabauty.py [M [BOX]]   (M = number of series terms, default 260; kernel elements c1 K1 + c2 K2 with
       0 <= c1 <= BOX, |c2| <= BOX, default 2)
"""
import sys
from fractions import Fraction
import cypari2

pari = cypari2.Pari()
pari.allocatemem(2 * 10**9)
F = pari("X^7-28*X^5+224*X^3-448*X+320")
assert F == pari("2^6*(4*subst(polchebyshev(7,1,v),v,X/4)+5)")
assert pari.polisirreducible(F), "F reducible"
G = 3
p = 5
X = pari("X")
M = int(sys.argv[1]) if len(sys.argv) > 1 else 260
PP = 160  # 5-adic working precision (absolute) for the power sums
print(f"F = {F}; disc F = {pari.factor(pari.poldisc(F))}; irreducible over Q: True")


# ---------------- Jacobian group law (Cantor) ----------------
def monic(u):
    return u / pari.pollead(u)


def reduce_div(u, v):
    while pari.poldegree(u) > G:
        u = pari.simplify((F - v * v) / u)
        v = (-v) % u
    u = monic(u)
    return u, v % u


def compose(A, B):
    u1, v1 = A
    u2, v2 = B
    r = pari.gcdext(u1, u2)
    e1, e2, d0 = r[0], r[1], r[2]
    lc = pari.pollead(d0)
    e1, e2, d0 = e1 / lc, e2 / lc, d0 / lc
    r2 = pari.gcdext(d0, v1 + v2)
    c1, c2, d = r2[0], r2[1], r2[2]
    lc = pari.pollead(d)
    c1, c2, d = c1 / lc, c2 / lc, d / lc
    s1, s2, s3 = c1 * e1, c1 * e2, c2
    u = pari.simplify((u1 * u2) / (d * d))
    vv = pari.simplify((s1 * u1 * v2 + s2 * u2 * v1 + s3 * (v1 * v2 + F)) / d) % u
    return reduce_div(u, vv)


ZERO = (pari(1), pari(0))


def check(D):
    u, v = D
    assert pari.simplify((v * v - F) % u) == 0, "not a valid Mumford pair"
    assert pari.poldegree(u) == 0 or pari.poldegree(v) < pari.poldegree(u)


def neg(D):
    return (D[0], (-D[1]) % D[0]) if pari.poldegree(D[0]) > 0 else ZERO


def mul(n, D):
    if n < 0:
        return neg(mul(-n, D))
    R, Q = ZERO, D
    while n:
        if n & 1:
            R = compose(R, Q)
            check(R)
        n >>= 1
        if n:
            Q = compose(Q, Q)
            check(Q)
    return R


E1 = (pari("X^3+2*X^2-8*X-8"), pari(24))
E2 = (pari("X^3-2*X^2-8*X+8"), pari(8))
D1 = (pari("X-4"), pari(24))
D2 = (pari("X+4"), pari(8))
for D in (E1, E2, D1, D2):
    check(D)
assert compose(D1, mul(2, E1)) == ZERO and compose(D2, mul(2, E2)) == ZERO
assert compose(compose(D1, D2), E1) == compose(D1, compose(D2, E1)) and compose(D1, D2) == compose(D2, D1)
print("group law: D1 + 2E1 = 0, D2 + 2E2 = 0 exactly; associativity/commutativity spot checks OK")

nJ = int(pari.subst(pari(f"hyperellcharpoly(Mod(1,{p})*({F}))"), "x", 1))
print(f"#J(F_5) = {nJ}")
assert nJ == 106
K1, K2 = mul(53, D1), mul(53, D2)

# ---------------- local series at infinity ----------------
pari("Gs = 1 - 28*S^2 + 224*S^4 - 448*S^6 + 320*S^7")
pari(f"ss = t^2 + O(t^{M + 4}); for(k = 1, {M}, ss = t^2 * subst(Gs, S, ss))")
pari(f"ss = ss + O(t^{M + 4}); ss2 = t^2 * subst(Gs, S, ss) + O(t^{M + 4}); if(valuation(ss2 - ss, t) < {M + 4}, error(\"s(t) not converged\"))")
Phis = [pari(f"intformal(-ss^(1-{i}) * t * deriv(ss, t), t)") for i in range(G)]
MM = M - 4  # coefficients 1..MM are exact
for i in range(G):
    lead = [(m, pari.polcoef(Phis[i], m, "t")) for m in range(1, 8) if pari.polcoef(Phis[i], m, "t") != 0][:2]
    print(f"Phi_{i}(t) = " + " + ".join(f"({c}) t^{m}" for m, c in lead) + " + ...")
cPhi = [[pari.polcoef(Phis[i], m, "t") for m in range(MM + 1)] for i in range(G)]
for i in range(G):  # Phi_i is odd, coefficients have v_5 >= -log_5 m (integrality check)
    for m in range(1, MM + 1):
        c = cPhi[i][m]
        if c != 0:
            assert m % 2 == 1, "Phi not odd"
            assert int(pari.valuation(c, p)) >= -int(pari.valuation(m, p)), "unexpected denominator"
print(f"Phi_i: {MM} exact coefficients; odd; v_5(coefficient of t^m) >= -v_5(m)")


def padic(x):
    return pari(x) + pari(f"O({p}^{PP})")


def log_inf(D):
    """log(D) for D whose points all lie in the residue disc of inf; returns (log, mu, tail, prec) or (None, reason)."""
    u, v = D
    d = int(pari.poldegree(u))
    if d == 0:
        return None, "zero"
    rootv = [Fraction(str(x)) for x in pari.newtonpoly(u, p)]
    if not all(r < 0 for r in rootv):
        return None, f"x-valuations {[str(r) for r in rootv]}"
    tau = pari.Mod(X**3 * pari.lift(pari.Mod(v, u) ** -1), u)
    cp = pari.charpoly(tau)
    tv = [Fraction(str(x)) for x in pari.newtonpoly(cp, p)]
    assert all(x > 0 for x in tv)
    mu = min(tv)
    e = [pari(1)] + [padic((-1) ** k * pari.polcoef(cp, d - k)) for k in range(1, d + 1)]
    ps = []
    for m in range(1, MM + 1):
        val = pari(0)
        for j in range(1, min(m, d) + 1):
            val += (-1) ** (j - 1) * (e[j] * ps[m - j - 1] if m - j >= 1 else e[j] * m)
        ps.append(val)
    out = []
    for i in range(G):
        out.append(sum(cPhi[i][m] * ps[m - 1] for m in range(1, MM + 1) if cPhi[i][m] != 0))
    import math
    tail = min(float(m * mu) - math.log(m, p) for m in range(MM + 1, 50 * MM))
    prec = min(int(pari.padicprec(x, p)) for x in out)
    return (out, mu, tail, prec), [str(x) for x in tv]


# Tiny integrals in the affine discs of the known points Q0 = (x0, Y0): local parameter z = x - x0 on the branch
# Y(z) = Y0 sqrt(F(x0 + z)/F(x0)) (5-integral coefficients since Y0 is a 5-unit), I_i(z) = int_0^z (x0+z)^i dz / Y(z).
BASES = {4: (4, 24), 1: (-4, 8)}  # residue of x -> base point
Iser = {}
for xr, (x0, Y0) in BASES.items():
    assert int(pari.subst(F, "X", x0)) == Y0 * Y0
    pari(f"Yz = {Y0} * sqrt(subst({F}, X, {x0} + z) / {Y0 * Y0} + O(z^{MM + 2}))")
    Iser[xr] = [[pari(f"polcoef(intformal(({x0} + z)^{i} / Yz, z), {m}, z)") for m in range(MM + 1)] for i in range(G)]
    Iser[xr].append(pari("Yz"))
    for i in range(G):
        for m in range(1, MM + 1):
            c = Iser[xr][i][m]
            assert c == 0 or int(pari.valuation(c, p)) >= -int(pari.valuation(m, p))


def evalser(coefs, z):
    acc = pari(0)
    for m in range(len(coefs) - 1, 0, -1):
        acc = (acc + coefs[m]) * z
    return acc


def log_split(D):
    """log(D) when u splits over Q_5 and every point is in the disc at inf or in a non-Weierstrass affine disc;
    affine points must come in pairs P, P' with P-bar' = iota(P-bar), and contribute int_{iota P'}^{P} omega
    = I(x_P - x0) - I(x_P' - x0) (base Q0 in the same disc, y_P = Y0 mod 5)."""
    import math
    u, v = D
    fac = pari.factorpadic(u, p, PP)
    pts_ = []
    for j in range(int(pari.matsize(fac)[0])):
        fj = fac[0][j]
        if int(fac[1][j]) != 1 or int(pari.poldegree(fj)) != 1:
            return None, "u does not split into distinct linear factors over Q_5"
        x = -pari.polcoef(fj, 0) / pari.polcoef(fj, 1)
        pts_.append((x, pari.subst(v, "X", x)))
    out = [pari(0)] * G
    shape, tails = [], []
    aff = []
    for x, y in pts_:
        vx = int(pari.valuation(x, p))
        if vx < 0:
            t = x**3 / y
            vt = int(pari.valuation(t, p))
            assert vt >= 1
            for i in range(G):
                out[i] += evalser(cPhi[i], t)
            tails.append(min(m * vt - math.log(m, p) for m in range(MM + 1, 50 * MM)))
            shape.append(f"inf(v_t={vt})")
        elif vx > 0:
            return None, "point in the Weierstrass disc"
        else:
            aff.append((x, y))
    if len(aff) == 2:
        (xa, ya), (xb, yb) = aff
        xr = int(pari.lift(pari.Mod(pari.truncate(xa), p)))
        assert int(pari.lift(pari.Mod(pari.truncate(xb), p))) == xr and xr in BASES
        x0, Y0 = BASES[xr]
        ra, rb = [int(pari.lift(pari.Mod(pari.truncate(yy), p))) for yy in (ya, yb)]
        assert (ra + rb) % p == 0 and ra % p != 0, "affine pair does not reduce to iota-conjugate points"
        if ra != Y0 % p:
            (xa, ya), (xb, yb) = (xb, yb), (xa, ya)
        za, zb = xa - x0, xb - x0
        va_, vb_ = int(pari.valuation(za, p)), int(pari.valuation(zb, p))
        assert va_ >= 1 and vb_ >= 1
        Yc = Iser[xr][G]
        assert int(pari.valuation(pari.subst(pari.truncate(Yc), "z", za) - ya, p)) >= 30, "branch mismatch at P"
        assert int(pari.valuation(pari.subst(pari.truncate(Yc), "z", zb) + yb, p)) >= 30, "branch mismatch at iota P'"
        for i in range(G):
            out[i] += evalser(Iser[xr][i], za) - evalser(Iser[xr][i], zb)
        tails.append(min(m * min(va_, vb_) - math.log(m, p) for m in range(MM + 1, 50 * MM)))
        shape.append(f"pair in disc x={xr} (v_z={va_},{vb_})")
    elif aff:
        return None, f"{len(aff)} affine points"
    prec = min(int(pari.padicprec(x, p)) for x in out)
    return (out, min(tails), prec), shape


elems = {}
BOX = int(sys.argv[2]) if len(sys.argv) > 2 else 2
for c1 in range(0, BOX + 1):
    for c2 in range(-BOX, BOX + 1):
        if c1 == 0 and c2 <= 0:  # log(-K) = -log(K): one of each pair +-K suffices
            continue
        K = compose(mul(c1, K1), mul(c2, K2))
        res, info = log_inf(K)
        if res is not None:
            L, mu, tail, prec = res
            elems[(c1, c2)] = (L, min(tail, prec))
            print(f"  {c1:+d}K1 {c2:+d}K2: all points at inf, t-valuations {info}, tail v >= {tail:.1f}, precision {prec}; "
                  f"v_5(log) = {[int(pari.valuation(x, p)) for x in L]}")
            # cross-check the trace method against the split method when u splits over Q_5
            r2, sh2 = log_split(K)
            if r2 is not None:
                print(f"     split-method cross-check: v_5(difference) = {[int(pari.valuation(L[i] - r2[0][i], p)) for i in range(G)]}")
            continue
        res, info = log_split(K)
        if res is None:
            print(f"  {c1:+d}K1 {c2:+d}K2: skipped ({info})")
            continue
        L, tail, prec = res
        elems[(c1, c2)] = (L, min(tail, prec))
        print(f"  {c1:+d}K1 {c2:+d}K2: {info}, tail v >= {tail:.1f}, precision {prec}; "
              f"v_5(log) = {[int(pari.valuation(x, p)) for x in L]}")
keys = sorted(elems, key=lambda k: (abs(k[0]) + abs(k[1]), k))
A = keys[0]
B = next(k for k in keys[1:] if A[0] * k[1] - A[1] * k[0] != 0)
LA, eA = elems[A]
LB, eB = elems[B]
print(f"basis elements A = {A}, B = {B} (coefficients of K1, K2)")
a = [LA[1] * LB[2] - LA[2] * LB[1], LA[2] * LB[0] - LA[0] * LB[2], LA[0] * LB[1] - LA[1] * LB[0]]
va = [int(pari.valuation(x, p)) for x in a]
mv = min(va)
minlog = min(int(pari.valuation(x, p)) for x in LA + LB)
err = min(eA, eB) + minlog
print(f"annihilator a = log A x log B: v_5 = {va}; known to v_5 >= {err:.1f}")
assert err > mv + 20, "insufficient precision"
an = [x / pari(p) ** mv for x in a]
abar = [int(pari.lift(pari.Mod(pari.truncate(x), p))) for x in an]  # x in Z_5
print(f"omega-bar = ({abar[0]} + {abar[1]} x + {abar[2]} x^2) dx/y over F_5")

# linearity check on every further element of the right shape
det = A[0] * B[1] - A[1] * B[0]
worst = 10**9
for k, (Lk, ek) in elems.items():
    if k in (A, B):
        continue
    alpha = Fraction(k[0] * B[1] - k[1] * B[0], det)
    beta = Fraction(A[0] * k[1] - A[1] * k[0], det)
    diff = [Lk[i] - pari(alpha.numerator) / alpha.denominator * LA[i] - pari(beta.numerator) / beta.denominator * LB[i]
            for i in range(G)]
    dv = min(int(pari.valuation(x, p)) for x in diff)  # for a p-adic zero O(5^k), valuation = k (its precision)
    annv = int(pari.valuation(sum(an[i] * Lk[i] for i in range(G)), p))
    print(f"  linearity {k}: v_5(log - (alpha logA + beta logB)) >= {dv}; v_5(omega . log) = {annv}; "
          f"(element precision {ek:.1f})")
    worst = min(worst, dv)
assert len(elems) >= 3, "no element left for the linearity check"
assert worst >= 30, "log machinery inconsistent"
print(f"linearity holds for all {len(elems) - 2} further elements to v_5 >= {worst}")

# ---------------- residue discs ----------------
pts = [(x, y) for x in range(p) for y in range(p) if (y * y - int(pari.subst(F, "X", x))) % p == 0]
print("C7(F_5) affine points:", pts, "+ inf")
H = 2000
rp = pari.hyperellratpoints(F, H)
print(f"sanity: rational points of naive height <= {H} (PARI hyperellratpoints): {rp}")
assert sorted(str(x) for x in rp) == sorted(["[-4, -8]", "[-4, 8]", "[4, -24]", "[4, 24]"]), "unexpected small points"
known = {(4, 24 % p), (4, -24 % p), (-4 % p, 8 % p), (-4 % p, -8 % p)}
weier = [(x, y) for (x, y) in pts if y == 0]
assert set(pts) == known | set(weier) and weier == [(0, 0)], "unexpected points mod 5"
ok_aff = True
for (x, y) in pts:
    val = (abar[0] + abar[1] * x + abar[2] * x * x) % p
    kind = "Weierstrass" if y == 0 else "known rational point"
    if y == 0:
        assert int(pari.subst(pari.deriv(F, "X"), "X", x)) % p != 0  # dx/y = 2dy/F'(x) is regular nonvanishing
    print(f"  ({x},{y}) [{kind}]: omega-bar coefficient {val} -> order {'0' if val else '>= 1'}")
    ok_aff &= val != 0
print(f"  affine discs: omega-bar nonvanishing at all of them: {ok_aff}")

# disc at infinity
Lam = [sum(an[i] * cPhi[i][m] for i in range(G)) for m in range(MM + 1)]
import math
gpts = []
for m in range(1, MM + 1):
    if Lam[m] != 0:
        gpts.append((m, int(pari.valuation(Lam[m], p)) + m))
vmin = min(v for m, v in gpts)
Nstr = max(m for m, v in gpts if v == vmin)
tailv = min(m - math.log(m, p) for m in range(MM + 1, 50 * MM))  # a normalised: v(an_i) >= 0
print("disc at inf: (m, v_5(lambda_m 5^m)) for m <= 15:", [g for g in gpts if g[0] <= 15])
print(f"  min valuation {vmin}, attained last at m = {Nstr}; tail m > {MM}: v >= {tailv:.1f}")
assert tailv > vmin
# lower convex hull up to the last minimum
hull = []
for P_ in [g for g in gpts if g[0] <= Nstr]:
    while len(hull) >= 2 and (hull[-1][1] - hull[-2][1]) * (P_[0] - hull[-2][0]) >= (P_[1] - hull[-2][1]) * (hull[-1][0] - hull[-2][0]):
        hull.pop()
    hull.append(P_)
segs = [(Fraction(hull[i + 1][1] - hull[i][1], hull[i + 1][0] - hull[i][0]), hull[i + 1][0] - hull[i][0]) for i in range(len(hull) - 1)]
print(f"  Strassmann: at most {Nstr} zeros of lambda(5 tau) with tau in Z_5 (with multiplicity); tau = 0 (inf) is one")
print("  Newton polygon segments (slope, length):", [(str(s_), l_) for s_, l_ in segs],
      "(a segment of slope -k gives zeros with v_5(tau) = k)")
inf_ok = Nstr == 1
extra = [(s_, l_) for s_, l_ in segs if (-s_).denominator == 1]
if not inf_ok:
    for s_, l_ in segs:
        print(f"    zeros with v_5(tau) = {-s_}: {l_} (integral: {(-s_).denominator == 1})")
    inf_ok = not extra
print(f"  disc at inf contains no rational point other than inf: {inf_ok}")
if ok_aff and inf_ok:
    print("=> every residue disc of C7(F_5) has at most one rational point, so")
    print("=> C7(Q) = {inf, (4, +-24), (-4, +-8)}: 4T_7(v)+5 is a rational square only for v = +-1 "
          "(conditional on rank J(Q) = 2, cp_descent.py)")
else:
    print("=> NOT decided at p = 5 by this argument")
