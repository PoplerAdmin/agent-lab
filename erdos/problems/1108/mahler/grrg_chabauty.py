#!/usr/bin/env python3
"""grrg (session 26, claude-1): rank-r Chabauty-Coleman + r-dimensional Mordell-Weil sieve for y^2 = F(X), F monic of odd
degree 2g+1 >= 7, irreducible over Q (so J(Q)[2] = 0), when dim Sel^2(J/Q) = r < g. Generalises the rank-2 part of
gr2g_chabauty.py (same method, steps 1-6 there) to any r; lines 37-369 (Jacobian arithmetic, logs at inf / pairs) and the
padic_sat_mod_p .. log_any block (general log_trace) are copied VERBATIM from gr2g_chabauty.py; only the argv positions
changed. New rank-r code: grr_part.py + grr_main.py are the sources of the corresponding blocks (assembled by
build_grrg.py).
  1. B1..Br: every nonzero combination has non-square x - theta image in L = Q[t]/F => independent in J(Q)/2J(Q); with
     dim Sel^2 = r: rank J(Q) = r and G = <B1..Br> has odd index m. Odd torsion excluded by gcd #J(F_l).
  2. Group data at l < GRR_LMAX (default 80): tower H^(1) = <B1> < ... < H^(r) = H_l, d_i = least d with d B_i in
     H^(i-1), canonical coordinates 0 <= c_i < d_i (triangular relation basis), table of AJ(C(F_l)) in H_l. Self-checked.
  3. Sieve as gr2g (pure filters with cofactors, sampled lifts), but in Smith coordinates at p: w = U v with
     U Lambda_p V = diag(D), one modulus per coordinate (D_i | M_i), filter cofactor c_l = lcm_i ord_l(B'_i)/gcd(., M_i).
  4. Chabauty at p: LLL basis E_1..E_r of Lambda_p, logs of small combinations, log E_i solved from r of them (det prime
     to p), linearity checked on >= 1 more (v_p >= 30); Vbar = reduction of the saturated span; some annihilating
     omega-bar (dimension g - r) is nonvanishing at Q-bar iff w(Q-bar) not in Vbar.
  5. Odd saturation at q: functionals v -> (N/q)(v . B) from primes l with v_q(#J(F_l)) = 1 spanning (F_q^r)^*.
Output: C(Q) = {inf} + known points (PARI hyperellratpoints, height <= 1000), conditional on dim Sel^2 = r.
Usage: [GRR_LMAX=80] grrg_chabauty.py 'F(X)' 'u1;v1|u2;v2|...' [p1,p2,... [M]]
Opt-in GRR_WDISC=1: Weierstrass discs as targets (as gr2g GR2_WDISC).
Opt-in GRR_PCOF=q1,..: at the Chabauty prime sieve on cp H_p (cp = q-parts of e_p) so that no saturation at these q is
  needed (requires the q-parts of J(F_p) inside H_p and bad classes separate from known ones mod cp); filters kill q-parts.
Opt-in GRR_PCOF_AUTO=1: if saturation fails at p only at some q, re-sieve at p with those q divided out (PCOF).
Session 26: F with exactly TWO Q-factors (J(Q)[2] = Z/2 = <T>, T = (f0, 0)) is the torsion mode of gr2tg: set
  GRR_EPS = 0 / 1; a run decides one coset class; the pattern needs both classes decided ('=> CLASS eps = e: every ...').
Opt-in GRR_NMAX=N: groups with ord B1 in (GRR_CMAX, N] via baby-step giant-step membership (budget GRR_BSGS_OPS).
Negative control: GRR_DROP_X=x1,x2 hides the known points with these x (the run must then NOT decide).
Regression: with r = 2 it must reproduce gr2g decisions (see L10/out_grrg_regress_*.txt).
"""
import math
import sys
from fractions import Fraction
import cypari2

pari = cypari2.Pari()
pari.allocatemem(2 * 10**9)
FQ = pari(sys.argv[1])
DEG = int(pari.poldegree(FQ))
assert DEG % 2 == 1 and DEG >= 5 and pari.pollead(FQ) == 1
G = (DEG - 1) // 2
NMAX = 40000
X = pari("X")
PRIMES = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else [l for l in range(3, 60) if pari.isprime(l)]
M = int(sys.argv[4]) if len(sys.argv) > 4 else 200
discF = pari.poldisc(FQ)
print(f"F = {FQ}; disc = {pari.factor(discF)}")


def PX(x):
    """simplify, but keep a t_POL in X (simplify turns constant polynomials into scalars)"""
    return pari.Pol(pari.simplify(x), "X")


class Jac:
    """Mumford pairs (u, v), deg v < deg u <= G, v^2 = F mod u; Cantor's algorithm; F monic odd degree."""

    def __init__(self, F):
        self.F = F
        self.ZERO = (pari.Pol(pari.pollead(F), "X"), pari.Pol(0 * pari.pollead(F), "X"))

    def reduce(self, u, v):
        F = self.F
        while pari.poldegree(u) > G:
            u = PX((F - v * v) / u)
            v = (-v) % u
        u = u / pari.pollead(u)
        if pari.poldegree(u) == 0:
            return self.ZERO
        return (u, v % u)

    def add(self, A, B):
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
        u = PX((u1 * u2) / (d * d))
        vv = PX((s1 * u1 * v2 + s2 * u2 * v1 + s3 * (v1 * v2 + self.F)) / d) % u
        out = self.reduce(u, vv)
        assert PX((out[1] ** 2 - self.F) % out[0]) == 0
        return out

    def neg(self, D):
        return (D[0], (-D[1]) % D[0]) if pari.poldegree(D[0]) > 0 else self.ZERO

    def iszero(self, D):
        return pari.poldegree(D[0]) == 0

    def mul(self, n, D):
        if n < 0:
            return self.neg(self.mul(-n, D))
        R, Q = self.ZERO, D
        while n:
            if n & 1:
                R = self.add(R, Q)
            n >>= 1
            if n:
                Q = self.add(Q, Q)
        return R

    def key(self, D):
        return (str(D[0]), str(D[1]))




def jac_mod(l):
    return Jac(FQ * pari.Mod(1, l))


def reduce_mod(Dq, l):
    return (Dq[0] * pari.Mod(1, l), Dq[1] * pari.Mod(1, l))


def nJ(l):
    return int(pari.subst(pari(f"hyperellcharpoly(Mod(1,{l})*({FQ}))"), "x", 1))


def order(J, P, N):
    """order of P given that N*P = 0"""
    assert J.iszero(J.mul(N, P))
    n = N
    for q in map(int, pari.factor(N)[0]):
        while n % q == 0 and J.iszero(J.mul(n // q, P)):
            n //= q
    return n


def curve_points(l):
    pts = []
    for x in range(l):
        fx = int(pari.lift(pari.subst(FQ * pari.Mod(1, l), "X", x)))
        pts += [(x, y) for y in range(l) if (y * y - fx) % l == 0]
    return pts


def aj_images(l, J):
    imgs = {J.key(J.ZERO): "inf"}
    for (x, y) in curve_points(l):
        imgs[J.key(J.reduce(pari(f"Mod(1,{l})*(X-{x})"), pari.Pol(pari(f"Mod({y},{l})"), "X")))] = (x, y)
    return imgs




# ---- step 4 machinery: logs in the disc at inf ----
coef = [int(pari.polcoef(FQ, DEG - i, "X")) for i in range(DEG + 1)]
pari("Gs = " + " + ".join(f"({coef[i]})*S^{i}" for i in range(DEG + 1)))
pari(f"ss = t^2 + O(t^{M + 4}); for(k = 1, {M}, ss = t^2 * subst(Gs, S, ss))")
pari(f"ss2 = t^2 * subst(Gs, S, ss) + O(t^{M + 4}); if(valuation(ss2 - ss, t) < {M + 4}, error(\"s(t) not converged\"))")
Phis = [pari(f"intformal(-ss^({G - 2 - i}) * t * deriv(ss, t), t)") for i in range(G)]
MM = M - 4
cPhi = [[pari.polcoef(Phis[i], m, "t") for m in range(MM + 1)] for i in range(G)]
print("Phi_i leading terms:", [str(pari.truncate(Phis[i] + pari('O(t^6)'))) for i in range(G)])
PP = 120


def log_inf(Dd, p):
    u, v = Dd
    d = int(pari.poldegree(u))
    if d == 0:
        return None, "zero"
    rootv = [Fraction(str(x)) for x in pari.newtonpoly(u, p)]
    if not all(r < 0 for r in rootv):
        return None, f"x-valuations {[str(r) for r in rootv]}"
    tau = pari.Mod(X ** G * pari.lift(pari.Mod(v, u) ** -1), u)
    cp = pari.charpoly(tau)
    tv = [Fraction(str(x)) for x in pari.newtonpoly(cp, p)]
    assert all(x > 0 for x in tv)
    mu = min(tv)
    e = [pari(1)] + [pari((-1) ** k * pari.polcoef(cp, d - k)) + pari(f"O({p}^{PP})") for k in range(1, d + 1)]
    ps = []
    for m in range(1, MM + 1):
        val = pari(0)
        for j in range(1, min(m, d) + 1):
            val += (-1) ** (j - 1) * (e[j] * ps[m - j - 1] if m - j >= 1 else e[j] * m)
        ps.append(val)
    for i in range(G):
        for m in range(1, MM + 1):
            c = cPhi[i][m]
            assert c == 0 or int(pari.valuation(c, p)) >= -int(pari.valuation(m, p)), "unexpected denominator"
    out = [sum(cPhi[i][m] * ps[m - 1] for m in range(1, MM + 1) if cPhi[i][m] != 0) for i in range(G)]
    tail = min(float(m * mu) - math.log(m, p) for m in range(MM + 1, 50 * MM))
    prec = min(int(pari.padicprec(x, p)) for x in out)
    return (out, min(tail, prec)), [str(x) for x in tv]


def log_affine_pair(Dd, p):
    """log(D) = int_{iota P2}^{P1} omega when D = [P1 + P2 - 2 inf], u splits over Q_p into distinct unit roots and
    P1, P2 reduce to Q-bar, iota Q-bar (Q-bar affine, non-Weierstrass). Tiny integral on the branch through a p-adic
    base point Q0 = (x0, Y0) of that disc: x0 = integer lift, Y0 = p-adic sqrt F(x0) = y(P1) mod p. The unknown
    int_inf^Q0 omega cancels: int_inf^P1 + int_inf^P2 = int_Q0^P1 - int_Q0^(iota P2)."""
    u, v = Dd
    if int(pari.poldegree(u)) != 2:
        return None, "deg u != 2 (split-pair log implemented for two points only)"
    fac = pari.factorpadic(u, p, PP)
    if int(pari.matsize(fac)[0]) != 2 or any(int(pari.poldegree(fac[0][j])) != 1 for j in range(2)):
        return log_conj_pair(Dd, p)
    pts_ = []
    for j in range(2):
        fj = fac[0][j]
        x = -pari.polcoef(fj, 0) / pari.polcoef(fj, 1)
        if x != 0 and int(pari.valuation(x, p)) < 0:
            return None, "a point in the disc at inf"
        pts_.append((x, pari.subst(v, "X", x)))
    (x1, y1), (x2, y2) = pts_
    xr = [int(pari.lift(pari.Mod(pari.truncate(x), p))) for x in (x1, x2)]
    yr = [int(pari.lift(pari.Mod(pari.truncate(y), p))) for y in (y1, y2)]
    if xr[0] != xr[1] or (yr[0] + yr[1]) % p != 0 or yr[0] % p == 0:
        return None, f"reductions {list(zip(xr, yr))} not a non-Weierstrass pair Q, iota Q"
    x0 = xr[0]
    F0 = int(pari.subst(FQ, "X", x0))
    Y0 = pari.sqrt(pari(F0) + pari(f"O({p}^{PP})"))
    if int(pari.lift(pari.Mod(pari.truncate(Y0), p))) != yr[0]:
        Y0 = -Y0
    key = (p, x0)
    if key not in _affser:
        sq = pari(f"sqrt(subst({FQ}, X, {x0} + z) / {F0} + O(z^{MM + 2}))")
        _affser[key] = ([[pari(f"polcoef(intformal(({x0} + z)^{i} / ({sq}), z), {m}, z)") for m in range(MM + 1)]
                         for i in range(G)], sq)
    R, sq = _affser[key]
    z1, z2 = x1 - x0, x2 - x0
    v1, v2 = int(pari.valuation(z1, p)), int(pari.valuation(z2, p))
    assert v1 >= 1 and v2 >= 1
    # branch checks: P1 = (x1, y1) and iota P2 = (x2, -y2) lie on Y = Y0 sqrt(F(x0+z)/F0)
    assert int(pari.valuation(Y0 * pari.subst(pari.truncate(sq), "z", z1) - y1, p)) >= 40
    assert int(pari.valuation(Y0 * pari.subst(pari.truncate(sq), "z", z2) + y2, p)) >= 40
    out = [(evalser(R[i], z1) - evalser(R[i], z2)) / Y0 for i in range(G)]
    tail = min(m * min(v1, v2) - math.log(m, p) for m in range(MM + 1, 50 * MM))
    prec = min(int(pari.padicprec(x, p)) for x in out)
    return (out, min(tail, prec)), f"pair in disc x = {x0} mod {p} (v_z = {v1}, {v2})"


_affser = {}


def aff_series(p, x0):
    """(session 23: each intformal computed once, not once per coefficient; same output as gr1's aff_series)"""
    key = (p, x0)
    if key not in _affser:
        F0 = int(pari.subst(FQ, "X", x0))
        sq = pari(f"sqrt(subst({FQ}, X, {x0} + z) / {F0} + O(z^{MM + 2}))")
        ints = [pari(f"intformal(({x0} + z)^{i} / ({sq}), z)") for i in range(G)]
        _affser[key] = ([[pari.polcoef(ints[i], m, "z") for m in range(MM + 1)] for i in range(G)], sq)
    return _affser[key]


def modp(c, p):
    """residue mod p of a p-integral rational or p-adic number (truncate only p-adics: on a t_FRAC it is the integer part)"""
    return int(pari.lift(pari.Mod(pari.truncate(c) if str(pari.type(c)) == "t_PADIC" else c, p)))


def log_conj_pair(Dd, p):
    """D = [P1 + P2 - 2 inf] with u irreducible over Q_p, u = (X - x0)^2 mod p, F(x0) a non-square unit mod p:
    P1, P2 are conjugate over the unramified quadratic extension, P2-bar = iota P1-bar (a point over F_{p^2} above
    x0 in F_p). log D = int_{iota P2}^{P1} omega = (R(z1) - R(z2)) / Y0 on the branch Y = Y0 sqrt(F(x0+z)/F(x0)) through
    P1 (both P1 and iota P2 lie on it). With z1 - z2 = w, w^2 = Delta = disc u(x0 + z), and S_m = (z1^m - z2^m)/w
    (S_0 = 0, S_1 = 1, S_m = -b S_(m-1) - c S_(m-2)): R_i(z1) - R_i(z2) = w sum_m c_im S_m. Arithmetic in
    Q_p[w]/(w^2 - Delta); the result must lie in Q_p (checked)."""
    u, v = Dd
    ub = [modp(pari.polcoef(u, i, "X"), p) for i in range(3)]
    x0 = None
    for xx in range(p):
        if all(int(pari.lift(pari.Mod(pari.polcoef(pari(f"(X-{xx})^2"), i, "X"), p))) == ub[i] for i in range(3)):
            x0 = xx
    if x0 is None:
        return None, "u mod p is not (X - x0)^2 with x0 in F_p"
    F0 = int(pari.subst(FQ, "X", x0))
    if F0 % p == 0 or int(pari.kronecker(F0, p)) != -1:
        return None, f"F(x0) mod p is not a non-square unit (x0 = {x0})"
    ut = pari.subst(u, "X", pari(f"X + {x0}"))
    b, c = pari.polcoef(ut, 1, "X"), pari.polcoef(ut, 0, "X")
    vb, vc = int(pari.valuation(b, p)), int(pari.valuation(c, p))
    assert vb >= 1 and vc >= 1
    O = pari(f"O({p}^{PP})")
    bp, cp = b + O, c + O
    Delta = bp * bp - 4 * cp
    W = pari.Mod(pari("w"), pari("w^2") - Delta)
    z1, z2 = (W - bp) / 2, (-W - bp) / 2
    R, sq = aff_series(p, x0)

    def ev(coefs, z):
        acc = pari(0)
        for m in range(len(coefs) - 1, -1, -1):
            acc = acc * z + coefs[m]
        return acc
    sqc = [pari.polcoef(sq, m, "z") for m in range(MM + 1)]
    y1 = pari.subst(v, "X", z1 + x0)
    y2 = pari.subst(v, "X", z2 + x0)
    Y0 = y1 / ev(sqc, z1)
    chk = pari.lift(Y0 * ev(sqc, z2) + y2)
    assert min(int(pari.valuation(pari.polcoef(chk, i, "w"), p)) for i in range(2)) >= 40, "iota P2 not on the branch"
    chk2 = pari.lift(Y0 * Y0 - F0)
    assert min(int(pari.valuation(pari.polcoef(chk2, i, "w"), p)) for i in range(2)) >= 40
    S = [pari(0) + O, pari(1) + O]
    for m in range(2, MM + 1):
        S.append(-bp * S[-1] - cp * S[-2])
    out = []
    for i in range(G):
        T = sum(R[i][m] * S[m] for m in range(1, MM + 1) if R[i][m] != 0)
        val = pari.lift(W * T / Y0)
        im, re = pari.polcoef(val, 1, "w"), pari.polcoef(val, 0, "w")
        assert int(pari.valuation(im, p)) >= 40, "log not in Q_p"
        out.append(re)
    vz = vc / 2
    tail = min(m * vz - math.log(m, p) for m in range(MM + 1, 50 * MM))
    prec = min(int(pari.padicprec(x, p)) for x in out)
    return (out, min(tail, prec)), f"conjugate pair over F_{p}^2 above x = {x0} (v(z) = {vz})"


def evalser(coefs, z):
    acc = pari(0)
    for m in range(len(coefs) - 1, 0, -1):
        acc = (acc + coefs[m]) * z
    return acc




def log_mixed(Dd, p):
    """deg u = 3 (genus 3): one point in the disc at inf plus two affine points. On a genus-3 hyperelliptic curve
    L(3 inf) = <1, x>, so a kernel element of degree 3 reduces to inf + Q-bar + iota Q-bar. Factor u over Q_p (Newton
    polygon): the root with v_p(x) < 0 contributes Phi(t), t = x^g/y; the quadratic factor u2 of the other two roots, with
    v2 = v mod u2, is a pair handled by the split-pair / conjugate-pair logs."""
    u, v = Dd
    if int(pari.poldegree(u)) != 3:
        return None, "deg u != 3"
    fac = pari.factorpadic(u, p, PP)
    lin_inf, rest = None, pari.Pol(pari(1) + pari(f"O({p}^{PP})"), "X")
    for j in range(int(pari.matsize(fac)[0])):
        fj = fac[0][j]
        for _ in range(int(fac[1][j])):
            if int(pari.poldegree(fj)) == 1:
                x = -pari.polcoef(fj, 0) / pari.polcoef(fj, 1)
                if x != 0 and int(pari.valuation(x, p)) < 0 and lin_inf is None:
                    lin_inf = x
                    continue
            rest = rest * fj
    if lin_inf is None or int(pari.poldegree(rest)) != 2:
        return None, "not (one point at inf) + (two affine points)"
    rest = rest / pari.pollead(rest)
    y_inf = pari.subst(v, "X", lin_inf)
    t = lin_inf ** G / y_inf
    vt = int(pari.valuation(t, p))
    assert vt >= 1
    out_inf = [evalser(cPhi[i], t) for i in range(G)]
    v2 = v % rest
    res, info = log_affine_pair((rest, v2), p)
    if res is None:
        return None, "pair part: " + info
    out = [out_inf[i] + res[0][i] for i in range(G)]
    tail = min(m * vt - math.log(m, p) for m in range(MM + 1, 50 * MM))
    prec = min(int(pari.padicprec(x, p)) for x in out)
    return (out, min(tail, prec, res[1])), f"inf-disc point (v_t = {vt}) + {info}"


# ======================= rank-r part (grrg, session 26; generalises the rank-2 part of gr2g_chabauty.py) =======================
import numpy as np
import os
import time

CMAX = int(os.environ.get("GRR_CMAX", "400000"))  # cap on Jacobian operations per sieve prime


def parse_cls(s):
    us, vs = s.split(";")
    u = pari.Pol(pari(us), "X")
    v = pari.Pol(pari(vs), "X")
    u = u / pari.pollead(u)
    assert PX((FQ - v * v) % u) == 0, f"u does not divide F - v^2 for {s}"
    return JQ.reduce(u, v % u)


_fa = pari.factor(FQ)
FAC = sorted([_fa[0][i] for i in range(int(pari.matsize(_fa)[0]))], key=lambda f: int(pari.poldegree(f)))
assert all(int(_fa[1][i]) == 1 for i in range(int(pari.matsize(_fa)[0]))), "F not squarefree"
TORS = len(FAC) == 2  # session 26: 2-torsion mode (as gr2tg): F = f0 f1, J(Q)[2] = Z/2 = <T>, T = (f0, 0), deg f0 <= g
assert len(FAC) <= 2, "at most two Q-factors supported"
EPS = int(os.environ.get("GRR_EPS", "-1"))
if TORS:
    assert EPS in (0, 1), "two Q-factors: set GRR_EPS = 0 or 1 (one run per coset class)"
    assert int(pari.poldegree(FAC[0])) <= G
else:
    EPS = 0
FAC_T = [pari.subst(f, "X", "t") for f in FAC]
for _i, _f in enumerate(FAC_T):
    pari(f"nfK{_i} = nfinit({_f})")


def is_sq_L(cs):
    """cs = components in L = prod K_i (K_i = Q[t]/f_i); square iff square in every component"""
    for i, (x, f) in enumerate(zip(cs, FAC_T)):
        if int(pari.poldegree(f)) == 1:
            if not pari.issquare(pari(f"Mod({x},{f})").lift()):
                return False
        elif int(pari.matsize(pari(f"nffactor(nfK{i}, y^2 - ({x}))"))[0]) == 1:
            return False
    return True


def cmul(a, b):
    return [pari(f"lift(Mod(({x})*({y}),{f}))") for x, y, f in zip(a, b, FAC_T)]


def ximg(Dd):
    u = Dd[0]
    assert int(pari.poldegree(pari.gcd(u, FQ))) == 0, "class support meets a Weierstrass point"
    e = pari.subst(u, "X", pari("t")) * (-1) ** int(pari.poldegree(u))
    return [pari(f"lift(Mod({e},{f}))") for f in FAC_T]


JQ = Jac(FQ)
BS = [parse_cls(s) for s in sys.argv[2].split("|")]
R = len(BS)
assert 1 <= R < G, "need 1 <= rank < genus"
IM = [ximg(B) for B in BS]
for i, B in enumerate(BS):
    print(f"B{i + 1} = {B}")
GENS = list(BS)
if TORS:
    f0 = FAC[0]
    d0 = int(pari.poldegree(f0))
    TQ = JQ.reduce(pari.Pol(f0, "X"), pari.Pol(0 * f0, "X"))
    assert not JQ.iszero(TQ) and JQ.iszero(JQ.add(TQ, TQ))
    # image of T (support at the roots of f0): component 0 uses (-1)^(d0-1) f1, component 1 uses (-1)^d0 f0 (as gr2tg)
    imgT = [pari(f"lift(Mod(({(-1) ** (d0 - 1)})*({FAC_T[1]}),{FAC_T[0]}))"), pari(f"lift(Mod(({(-1) ** d0})*({FAC_T[0]}),{FAC_T[1]}))")]
    assert pari.issquare(pari(f"norm(Mod({imgT[0]},{FAC_T[0]}))") * pari(f"norm(Mod({imgT[1]},{FAC_T[1]}))"))
    IM.append(imgT)
    print(f"T = {TQ} (Weierstrass divisor of {f0})")
# independence in J(Q)/2J(Q): the x - theta map is an injective homomorphism to L*/L*^2; no nonzero combination may be a square
NG = len(IM)
for mask in range(1, 2 ** NG):
    prod = [pari(1)] * len(FAC_T)
    S = JQ.ZERO
    for i in range(NG):
        if mask >> i & 1:
            prod = cmul(prod, IM[i])
            if i < R:
                S = JQ.add(S, BS[i])
    sq1 = is_sq_L(prod)
    if not TORS:
        sq2 = is_sq_L(ximg(S)) if not JQ.iszero(S) else True
        assert sq1 == sq2, "x - theta image of the sum disagrees with the product of the images"
    assert not sq1, f"combination {mask:b} of the generators is in 2J(Q): not independent in J(Q)/2J(Q)"
if TORS:
    print(f"=> B1..B{R}, T independent in J(Q)/2J(Q) (all {2 ** NG - 1} nonzero combinations non-square); with dim Sel^2 = {R + 1} "
          f"and J(Q)[2] = Z/2: rank J(Q) = {R} and G = <B1..B{R}, T> has odd index m in J(Q)")
    print(f"CLASS eps = {EPS}: this run treats the rational points Q with m[Q - inf] in eps T + <B1..B{R}>")
else:
    print(f"=> B1..B{R} independent in J(Q)/2J(Q) (all {2 ** R - 1} nonzero combinations have non-square x - theta image); "
          f"with dim Sel^2 = {R} and J(Q)[2] = 0: rank J(Q) = {R} and G = <B1..B{R}> has odd index m in J(Q)")
rp = pari.hyperellratpoints(FQ, 1000)
known = [(pari(P[0]), pari(P[1])) for P in rp if pari(P[1]) != 0]
knownW = [pari(P[0]) for P in rp if pari(P[1]) == 0]
if os.environ.get("GRR_DROP_X"):  # NEGATIVE CONTROL ONLY: pretend the points with these x are unknown (the run must then fail)
    drop = [pari(t) for t in os.environ["GRR_DROP_X"].split(",")]
    known = [(x, y) for x, y in known if x not in drop]
    knownW = [x for x in knownW if x not in drop]
    print(f"NEGATIVE CONTROL: known points with x in {[str(t) for t in drop]} hidden; a correct run must NOT decide C(Q)")
print("known affine rational points (naive height <= 1000):", [(str(x), str(y)) for x, y in known], "+ inf; Weierstrass:",
      [str(x) for x in knownW])
assert TORS or not knownW

DEN = 1  # session 26: primes dividing a denominator of some generator's Mumford coefficients are skipped (no reduction there)
for _B in BS:
    for _pol in _B:
        _d = int(pari.denominator(pari.content(_pol)))
        DEN = DEN * _d // math.gcd(DEN, _d)
if DEN > 1:
    print(f"generator coefficients have denominators: primes dividing {DEN} are not used")
good_l = [l for l in range(3, 400) if pari.isprime(l) and discF % l != 0 and DEN % l != 0]
tors = 0
for l in good_l[:12]:
    tors = math.gcd(tors, nJ(l))
while tors % 2 == 0:
    tors //= 2
print(f"odd part of gcd of #J(F_l), l in {good_l[:12]}: {tors} (J(Q)[2] = {'Z/2' if TORS else '0'} from the factorisation of F)")
assert tors == 1, "odd torsion not excluded"


class GData:
    pass


def oddpart(n):
    while n % 2 == 0:
        n //= 2
    return n


class Budget(Exception):
    pass


NMAX_BSGS = int(os.environ.get("GRR_NMAX", "0"))  # opt-in: ord B1 up to GRR_NMAX handled by BSGS (default off)
BSGS_OPS = int(os.environ.get("GRR_BSGS_OPS", "4000000"))  # Jacobian-operation budget per prime in BSGS mode


# session 27, opt-in GRR_INTEGRAL=1: decide only the INTEGRAL points (x in Z), which is all that Mahler's question needs. An integral
# point never reduces to inf mod l, so every sieve FILTER uses only the AJ images of affine points of C(F_l) (table_aff); the
# Chabauty prime's bad/target classes are unchanged (inf stays a target there). The final line then claims only integral points.
INTEGRAL = os.environ.get("GRR_INTEGRAL") == "1"
CUR_P = [None]  # prime currently being sieved (sieve_for), for GRR_MULTI
TABMAX = int(os.environ.get("GRR_TABMAX", "0"))  # session 27: opt-in cap on |H_l| (bytes of the AJ table); 0 = no cap


def group_data(l, cmax=CMAX, S=None):
    """H_l = <B1-bar..Br-bar> in J(F_l) as a tower H^(1) = <B1> < H^(2) < ... < H^(r): d_i = least d >= 1 with
    d B_i in H^(i-1) (d_1 = ord B1), and d_i B_i = sum_{j<i} t_ij B_j with 0 <= t_ij < d_j. Every element of H_l is
    uniquely sum c_i B_i with 0 <= c_i < d_i (canonical coordinates); the relation lattice has the triangular basis
    rel_i = d_i e_i - sum_{j<i} t_ij e_j. table[c] = 1 iff sum c_i B_i = AJ(Q) = [Q - inf] for some Q in C(F_l)."""
    J = jac_mod(l)
    N = nJ(l)
    cof, Nn = 1, N
    if S is not None:
        # S-primary part only (as gr2g smooth_data): c = N / (S-part of N); generators c B_i, points c AJ(Q); valid under
        # saturation at the primes of S dividing N (recorded in Nneed = S-part)
        Ns = 1
        for q in S:
            while N % (Ns * q) == 0:
                Ns *= q
        if Ns < 40:
            return None
        cof, Nn = N // Ns, Ns
    Bl = [J.mul(cof, J.reduce(*reduce_mod(B, l))) for B in BS]
    nB = [J.neg(B) for B in Bl]
    ords = [order(J, B, Nn) for B in Bl]
    n1 = ords[0]
    bsgs = n1 > cmax
    if bsgs and not (NMAX_BSGS and n1 <= NMAX_BSGS):
        return None
    budget = BSGS_OPS if bsgs else cmax
    ops = [0]
    d1 = {}
    P = J.ZERO
    if not bsgs:
        for a in range(n1):
            d1[J.key(P)] = a
            P = J.add(P, Bl[0])
        assert J.iszero(P)
        ops[0] += n1
    else:
        # session 26 (opt-in GRR_NMAX): baby-step giant-step membership in <B1>: baby steps j B1 (0 <= j < mstep),
        # giant steps T - i mstep B1 (0 <= i <= mstep); a hit gives T = (i mstep + j) B1
        mstep = math.isqrt(n1) + 1
        for j in range(mstep):
            d1[J.key(P)] = j
            P = J.add(P, Bl[0])
        giant = J.neg(P)
        ops[0] += mstep
    d = [n1]
    t = [[]]

    def loc1(T):
        if not bsgs:
            return d1.get(J.key(T))
        Q = T
        for i in range(mstep + 1):
            j = d1.get(J.key(Q))
            if j is not None:
                return (i * mstep + j) % n1
            Q = J.add(Q, giant)
        ops[0] += mstep + 1
        if ops[0] > budget:
            raise Budget()
        return None

    def locate(T, i):
        """canonical coordinates of T in H^(i) = <B_1..B_i> (tuple of length i), or None"""
        if i == 1:
            a = loc1(T)
            return None if a is None else (a,)
        for c in range(d[i - 1]):
            res = locate(T, i - 1)
            if res is not None:
                return res + (c,)
            T = J.add(T, nB[i - 1])
            ops[0] += 1
            if ops[0] > budget:
                raise Budget()
        return None

    try:
        for i in range(1, R):
            T = J.ZERO
            for dd in range(1, ords[i] + 1):
                T = J.add(T, Bl[i])
                ops[0] += 1
                res = locate(T, i)
                if res is not None:
                    d.append(dd)
                    t.append(list(res))
                    break
            else:
                raise AssertionError("ord B_i * B_i not located (impossible)")
        pts = curve_points(l)
        if TABMAX and math.prod(d) > TABMAX:  # session 27, opt-in GRR_TABMAX: skip l rather than allocate a huge table
            return None
        table = np.zeros(tuple(d), dtype=bool)
        table_aff = np.zeros(tuple(d), dtype=bool) if INTEGRAL else None  # session 27: hits of AFFINE points only (GRR_INTEGRAL)
        who = {}
        Tl = J.reduce(*reduce_mod(TQ, l)) if TORS else None
        for Q in ["inf"] + pts:
            T = J.ZERO if Q == "inf" else J.reduce(pari(f"Mod(1,{l})*(X-{Q[0]})"), pari.Pol(pari(f"Mod({Q[1]},{l})"), "X"))
            if EPS:
                T = J.add(T, Tl)  # AJ(Q) - eps T-bar = AJ(Q) + eps T-bar (2T = 0)
            T = J.mul(cof, T)
            c = locate(T, R)
            if c is not None:
                table[c] = True
                who[c] = Q
                if INTEGRAL and Q != "inf":
                    table_aff[c] = True
    except Budget:
        return None
    g = GData()
    g.l, g.N, g.J, g.Bl, g.ords, g.d, g.t, g.table, g.who = l, N, J, Bl, ords, d, t, table, who
    g.table_aff = table_aff
    g.H = int(np.prod(d))
    g.e = 1
    for o in ords:
        g.e = g.e * o // math.gcd(g.e, o)
    g.dens = table.sum() / table.size
    g.Nneed = Nn
    g.cof = cof
    if S is not None and g.H < 40:
        return None
    g.rel = []
    for i in range(R):
        v = [0] * R
        v[i] = d[i]
        for j in range(i):
            v[j] = -t[i][j]
        g.rel.append(v)
    return g


def canon(g, V):
    """canonical coordinates of the rows of V (int64 array, shape (n, R)); returns a tuple of R index arrays"""
    V = V.copy()
    for i in range(R - 1, -1, -1):
        q = V[:, i] // g.d[i]
        V[:, i] -= q * g.d[i]
        for j in range(i):
            V[:, j] += q * g.t[i][j]
    return tuple(V[:, i] for i in range(R))


def check_group(g):
    """self-test: d_i B_i = sum t_ij B_j, sum ords = 0, canonical coordinates of the relation vectors are 0"""
    J = g.J
    for i in range(R):
        S = J.ZERO
        for j in range(R):
            S = J.add(S, J.mul(g.rel[i][j], g.Bl[j]))
        assert J.iszero(S), "relation vector not a relation"
    Z = canon(g, np.array(g.rel, dtype=np.int64))
    assert all((z == 0).all() for z in Z)


SIEVE_L = [l for l in good_l if l < int(os.environ.get("GRR_LMAX", "80"))]
data = {}
for l in SIEVE_L:
    g = group_data(l)
    if g is None:
        print(f"  l = {l}: skipped (group too large for the enumeration cap)")
        continue
    check_group(g)
    data[l] = g
    print(f"  l = {l}: #J = {g.N}, ords {g.ords}, tower d = {g.d}, |H| = {g.H}, exponent {g.e}, "
          f"AJ hits {int(g.table.sum())}, density {g.dens:.4f}", flush=True)
LMAX2 = int(os.environ.get("GRR_LMAX2", "0"))
if LMAX2:
    Sset = {2, 3, 5, 7, 11, 13}
    for p_ in PRIMES:
        if p_ in data:
            Sset |= set(int(q) for q in pari.factor(data[p_].e)[0])
    Sset = sorted(Sset)
    nsm = 0
    for l in good_l:
        if l < int(os.environ.get("GRR_LMAX", "80")) or l > LMAX2:
            continue
        g = group_data(l, S=Sset)
        if g is None:
            continue
        check_group(g)
        data[("s", l)] = g
        nsm += 1
    print(f"S-primary sieve data (S = {Sset}): {nsm} primes l in [{os.environ.get('GRR_LMAX', '80')}, {LMAX2}]", flush=True)
SIEVE = sorted(data, key=lambda k: (0, k) if isinstance(k, int) else (1, k[1]))


def known_keys(p):
    """canonical coordinates (at p) of AJ(P-bar) for the known points P (inf included); None if two collide mod p or a
    known point reduces to a Weierstrass point or to inf"""
    g = data[p]
    J = g.J
    tgt = {}
    keys = {}
    for Q, xy in [("inf", "inf")] + [(None, P) for P in known] + [("W", (xW, pari(0))) for xW in knownW]:
        if Q == "inf":
            D, red = J.ZERO, "inf"
        else:
            x, y = xy
            if x != 0 and int(pari.valuation(x, p)) < 0:
                return None, "a known affine point reduces to inf"
            xb, yb = int(pari.lift(pari.Mod(x, p))), int(pari.lift(pari.Mod(y, p)))
            if yb == 0 and Q != "W":
                return None, "a known point reduces to a Weierstrass point"
            D, red = J.reduce(pari(f"Mod(1,{p})*(X-{xb})"), pari.Pol(pari(f"Mod({yb},{p})"), "X")), (xb, yb)
        k = J.key(D)
        if k in keys:
            return None, "two known points collide mod p"
        keys[k] = red
    reds = [r if r == "inf" else tuple(r) for r in keys.values()]
    for c, Q in g.who.items():
        if (Q if Q == "inf" else tuple(Q)) in reds:
            tgt[c] = Q
    if TORS:
        print(f"    p = {p}: {len(tgt)} of {len(keys)} known reductions have AJ - {EPS} T-bar in H_p (targets of class {EPS})")
    elif len(tgt) != len(keys):
        return None, "a known point's AJ image not found in H_p (inconsistent)"
    return tgt, "ok"


EFFECTIVE = set()


def filter_sound(gl, c):
    """every odd prime q | Nneed with v_q(Nneed) <= v_q(c) (not saturation-checked for this filter) has v_q(|H_l|) = v_q(Nneed)"""
    for q in map(int, pari.factor(gl.Nneed)[0]):
        if q == 2:
            continue
        vN = int(pari.valuation(gl.Nneed, q))
        if vN <= int(pari.valuation(c, q)) and int(pari.valuation(gl.H, q)) < vN:
            return False
    return True


def cof_table(gl, c):
    """table of canon(c * AJ(Q)), Q in C(F_l) (inf included), in the canonical coordinates of H_l"""
    t = np.zeros(tuple(gl.d), dtype=bool)
    tb = getattr(gl, "table_bad", None)
    if tb is not None and gl.l != CUR_P[0]:
        hits = np.array(np.nonzero(tb), dtype=np.int64).T  # GRR_MULTI (session 27): Chabauty holds at l, so only l-bad classes
    else:
        hits = np.array(np.nonzero(gl.table_aff if INTEGRAL else gl.table), dtype=np.int64).T  # INTEGRAL: no Q = inf (session 27)
    t[canon(gl, ((c % gl.e) * hits) % gl.e)] = True  # session 27: c mod e first (same value; no int64 overflow if c >> e)
    return t


PCOF_ENV = [int(q) for q in os.environ.get("GRR_PCOF", "").split(",") if q]
assert all(q % 2 == 1 and pari.isprime(q) for q in PCOF_ENV)


def elem_order(gl, vec):
    """order in H_l of the element sum vec_j B_j-bar"""
    n = gl.e
    for q in map(int, pari.factor(gl.e)[0]):
        while n % q == 0 and all((z == 0).all() for z in canon(gl, np.array([[((n // q) * x) % gl.e for x in vec]], dtype=np.int64))):
            n //= q
    return n


TLIFT = os.environ.get("GRR_TLIFT") == "1"  # session 27, opt-in: targeted + chunked lifts (tlift_loop); default off
TL_GMAX = int(os.environ.get("GRR_TL_GMAX", "4096"))  # max modulus growth of one lift step
TL_MAXW = int(os.environ.get("GRR_TL_MAXW", str(12 * 10**6)))  # max candidates kept (24 bytes each at R = 3)
TL_CHUNK = int(os.environ.get("GRR_TL_CHUNK", str(2 * 10**6)))  # max lifted rows held at once
TL_SAMPLE = int(os.environ.get("GRR_TL_SAMPLE", "20000"))  # lifted rows per option estimate
TL_SECS = float(os.environ.get("GRR_TL_SECS", "600"))  # wall-clock budget per sieve_for call
TL_QSMALL = int(os.environ.get("GRR_TL_QSMALL", "50"))  # primes allowed in partial-target lifts
TL_GFREE = int(os.environ.get("GRR_TL_GFREE", "16"))  # lifts with growth <= this may be pure growth (exploration)
TL_SCMAX = float(os.environ.get("GRR_TL_SCMAX", "0.6"))  # larger lifts need score <= this
TL_MAXMOD = 10**17  # moduli stay < 2^63 / 16 (lift adds Mv_i * k < TL_MAXMOD; filters use W mod e_l first)


def tlift_loop(p, cp, W, Mv, used, cl, filt, lift, ordB, PCOF, rng):
    """GRR_TLIFT=1 replacement for the greedy one-coordinate lift loop of sieve_for (session 27). Same candidates, same
    filters (filt, so the same filter_sound rule and the same EFFECTIVE bookkeeping); only the CHOICE of lifts and the
    memory handling differ, so soundness is unchanged: a candidate is removed only by a filt() call, exactly as before.
    Options per step: (a) one coordinate times a prime q (as before); (b) for each sieve prime l, all coordinates at once to
    M_i' = lcm(M_i, ord_l(B'_i) with the PCOF primes removed), which makes l's filter as strong as possible. Each option's
    survivor count is estimated on a random sample; the option with the least log(est / |W|) / log(growth) is taken (shrink
    per unit of modulus growth; pure growth scores 1). Lifts are applied in chunks, filtering each chunk before the next."""
    t0 = time.time()

    def apply(X, Mfrom, Mto):
        Mc = list(Mfrom)
        for i in range(R):
            m = Mto[i] // Mc[i]
            if m > 1:
                X = lift(X, Mc, i, m)
                Mc[i] *= m
        return X

    def lift_filter(W, Mv, Mv2):
        G = math.prod(Mv2[i] // Mv[i] for i in range(R))
        step = max(1, TL_CHUNK // G)
        out, tot = [], 0
        for s in range(0, len(W), step):
            X = filt(apply(W[s:s + step], Mv, Mv2), Mv2, dict(used), verbose=False)
            out.append(X)
            tot += len(X)
            if tot > TL_MAXW:
                return None
            if time.time() - t0 > TL_SECS:
                return "time"
        for l in SIEVE:  # every applicable filter at Mv2 has now been applied to every chunk
            c = cl(l, Mv2)
            if c % data[l].e != 0 and filter_sound(data[l], c):
                used[l] = c
        return np.concatenate(out) if out else W[:0]

    nstep = 0
    while len(W) > 0:
        if time.time() - t0 > TL_SECS:
            print(f"      tlift: time budget {TL_SECS:.0f} s used up with {len(W)} candidates mod {Mv}")
            return None
        opts = {}
        for l in SIEVE:
            Mt = list(Mv)
            for i in range(R):
                f = ordB[l][i] // math.gcd(ordB[l][i], Mv[i])
                for q in map(int, pari.factor(f)[0]) if f > 1 else []:
                    if q not in PCOF:
                        M1 = list(Mv)
                        M1[i] *= q
                        opts.setdefault(tuple(M1), ("single", i, q))
                        while f % q == 0:
                            Mt[i] *= q
                            f //= q
            if Mt != Mv:
                opts.setdefault(tuple(Mt), ("target", l))
            Ms = list(Mv)  # partial target: only the part of ord_l(B'_i) / gcd made of primes <= TL_QSMALL
            for i in range(R):
                f = ordB[l][i] // math.gcd(ordB[l][i], Mv[i])
                for q in map(int, pari.factor(f)[0]) if f > 1 else []:
                    if q <= TL_QSMALL and q not in PCOF:
                        while f % q == 0:
                            Ms[i] *= q
                            f //= q
            if Ms != Mv and Ms != Mt:
                opts.setdefault(tuple(Ms), ("ptarget", l))
        best = None
        for Mt, why in sorted(opts.items(), key=lambda kv: str(kv[1])):
            Mt = list(Mt)
            G = math.prod(Mt[i] // Mv[i] for i in range(R))
            if G > TL_GMAX or max(Mt) > TL_MAXMOD:
                continue
            s = min(len(W), max(8, TL_SAMPLE // G))
            idx = rng.choice(len(W), size=s, replace=False)
            keepeff = set(EFFECTIVE)
            sw = filt(apply(W[idx], Mv, Mt), Mt, dict(used), verbose=False)
            EFFECTIVE.clear()
            EFFECTIVE.update(keepeff)
            est = len(W) * len(sw) / s
            if est > TL_MAXW:
                continue
            score = math.log(max(est, 0.5) / len(W)) / math.log(G)
            if G > TL_GFREE and score > TL_SCMAX:
                continue  # a large lift that is mostly pure growth (e.g. one coordinate times a big prime) is never taken
            if best is None or (score, G) < (best[0], best[1]):
                best = (score, G, est, Mt, why)
        if best is None:
            print(f"      tlift stuck: {len(W)} candidates mod {Mv}, no admissible lift")
            return None
        score, G, est, Mt, why = best
        W2 = lift_filter(W, Mv, Mt)
        if W2 is None or isinstance(W2, str):
            print(f"      tlift: lift {why} to {Mt} exceeded {'the time budget' if W2 else f'{TL_MAXW} candidates'}; not conclusive")
            return None
        nstep += 1
        print(f"      tlift {nstep}: {why} growth {G}: moduli {Mt}, {len(W)} -> {len(W2)} candidates (estimate {est:.0f}, "
              f"score {score:.2f}, {time.time() - t0:.0f} s)", flush=True)
        W, Mv = W2, Mt
    use = sorted(EFFECTIVE | {(p, cp)}, key=str)
    return Mv, use


def sieve_for(p, tgt, maxcand=int(os.environ.get("GRR_MAXCAND", 6 * 10**6)), maxmod=10**12, pcof=None):
    """bad candidates as in gr2g, but in Smith coordinates at p (session 26): U Lambda_p-matrix V = diag(D), new coordinates
    w = U v (v = U^-1 w, i.e. generators B'_i = sum_j (U^-1)_ji B_j), so that Lambda_p = {w : w_i = 0 mod D_i} and the bad
    classes at p are exactly #bad vectors w mod D. Candidates are w mod Mv (one modulus per coordinate, D_i | M_i).
    Filter at l: c_l = lcm_i ord_l(B'_i) / gcd(ord_l(B'_i), M_i), so c_l M_i B'_i = 0 in J(F_l) and c_l (w . B') depends
    only on w mod Mv; require c_l (w . B') in c_l AJ(C(F_l)) (same soundness rule filter_sound as gr2g). Lifts: one
    coordinate modulus M_i -> q M_i at a time (sampled estimate)."""
    PCOF = PCOF_ENV if pcof is None else pcof
    CUR_P[0] = p  # session 27 (GRR_MULTI): the filter at l = p itself keeps its full table
    g = data[p]
    bad = [tuple(int(x) for x in c) for c in zip(*np.nonzero(g.table)) if tuple(int(x) for x in c) not in tgt]
    print(f"    sieve at p = {p}: {len(bad)} bad AJ classes in H_p (points of C(F_p) that are not reductions of known points)")
    if os.environ.get("GRR_DUMP_DIR"):
        # session 27, opt-in: dump the sieve's numeric inputs (no PARI objects) for the offline harness L10/sieve_harness.py
        import pickle
        dd = os.environ["GRR_DUMP_DIR"]
        os.makedirs(dd, exist_ok=True)
        tag = "".join(str(abs(int(c))) for c in pari.Vec(FQ)) + f"_x{os.environ.get('GRR_DROP_X', '')}_e{EPS}_p{p}_pc{'-'.join(map(str, PCOF_ENV if pcof is None else pcof))}"
        with open(f"{dd}/{tag}.pkl", "wb") as fh:
            pickle.dump({"R": R, "p": p, "tgt": sorted(tgt), "bad": bad, "pcof": pcof, "PCOF_ENV": PCOF_ENV, "SIEVE": SIEVE,
                         "data": {l: {k: getattr(data[l], k) for k in ("l", "N", "ords", "d", "t", "e", "H", "Nneed", "cof", "rel")}
                                  | {"hits": np.array(np.nonzero(data[l].table), dtype=np.int64).T}
                                  | ({"hits_aff": np.array(np.nonzero(data[l].table_aff), dtype=np.int64).T} if INTEGRAL else {})
                                  for l in SIEVE}, "INTEGRAL": INTEGRAL}, fh)
    if not bad:
        return p, [(p, 1)]
    lat = pari.matrix(R, R, [g.rel[j][i] for i in range(R) for j in range(R)])  # columns rel_j
    U, Vm, Dm = pari.matsnf(lat, 1)[:3]
    assert U * lat * Vm == Dm and abs(int(pari.matdet(U))) == 1
    Ui = U ** -1
    Dg = [abs(int(Dm[i, i])) for i in range(R)]
    assert math.prod(Dg) == g.H
    UI = [[int(Ui[i, j]) for j in range(R)] for i in range(R)]  # v = UI w
    Uz = [[int(U[i, j]) for j in range(R)] for i in range(R)]
    Mv = list(Dg)
    W = np.array([[sum(Uz[i][j] * c[j] for j in range(R)) % max(Mv[i], 1) for i in range(R)] for c in bad], dtype=np.int64)
    # check: v = UI w reduces to the bad class at p
    UIp = np.array([[x % g.e for x in row] for row in UI], dtype=np.int64)
    cc = canon(g, (W % g.e) @ UIp.T % g.e)
    assert [tuple(int(z[k]) for z in cc) for k in range(len(W))] == bad, "Smith coordinates inconsistent"
    cp = 1
    if PCOF:
        # session 26 (opt-in GRR_PCOF=q1,q2,..): work with cp H_p, cp = the PCOF-part of e_p, so that no saturation at these q
        # is needed. Rational points reduce into H_p if the q-parts of J(F_p) lie in H_p (filter_sound(g, cp)). A rational
        # point Q-bar that is not a known reduction has cp AJ(Q-bar) in cp AJ(bad); in Smith coordinates cp (v - c) in
        # Lambda_p iff U (v - c) = 0 mod D_i / gcd(D_i, cp). Every bad class must stay separate from every known class.
        for q in PCOF:
            while g.e % (cp * q) == 0:
                cp *= q
        if cp > 1:
            if not filter_sound(g, cp):
                print(f"      PCOF: a q-part (cp = {cp}) of J(F_p) is not inside H_p; p not usable")
                return None
            Mv = [Dg[i] // math.gcd(Dg[i], cp) for i in range(R)]
            Wb = {tuple(sum(Uz[i][j] * c[j] for j in range(R)) % max(Mv[i], 1) for i in range(R)) for c in bad}
            Wk = {tuple(sum(Uz[i][j] * c[j] for j in range(R)) % max(Mv[i], 1) for i in range(R)) for c in tgt}
            if Wb & Wk:
                print(f"      PCOF: cp = {cp} merges a bad class with a known class; p not usable")
                return None
            W = np.array(sorted(Wb), dtype=np.int64)
            print(f"      PCOF: working with cp H_p, cp = {cp}: moduli {Mv}, {len(W)} bad classes (separate from the {len(Wk)} known)")
    UIl = {l: np.array([[x % data[l].e for x in row] for row in UI], dtype=np.int64) for l in SIEVE}
    ordB = {l: [elem_order(data[l], [UI[j][i] for j in range(R)]) for i in range(R)] for l in SIEVE}
    print(f"      Smith invariants of Lambda_p: {Dg}; start: moduli {Mv}, {len(W)} bad candidates", flush=True)

    def cl(l, Mv_):
        c = 1
        for i in range(R):
            o = ordB[l][i]
            f = o // math.gcd(o, Mv_[i])
            c = c * f // math.gcd(c, f)
        for q in PCOF:  # PCOF: kill the q-part, so that this filter never needs saturation at q
            k = int(pari.valuation(data[l].Nneed, q)) - int(pari.valuation(c, q))
            if k > 0:
                c *= q ** k
        return c

    def filt(W, Mv_, used, verbose=True):
        changed = True
        while changed and len(W):
            changed = False
            for l in SIEVE:
                gl = data[l]
                c = cl(l, Mv_)
                if c % gl.e == 0 or used.get(l) == c:
                    continue
                if not filter_sound(gl, c):
                    continue
                t = cof_table(gl, c)
                v = (W % gl.e) @ UIl[l].T % gl.e
                keep = t[canon(gl, ((c % gl.e) * v) % gl.e)]  # session 27: c mod e first (same value, no overflow)
                used[l] = c
                if not keep.all():
                    W = W[keep]
                    changed = True
                    EFFECTIVE.add((l, c))
                    if verbose:
                        print(f"      filter l = {l} (cofactor {c}): {len(W)} left", flush=True)
                    if not len(W):
                        break
        return W

    def lift(W, Mv_, i, q):
        k = np.arange(q, dtype=np.int64)
        W2 = np.repeat(W, q, axis=0)
        W2[:, i] += Mv_[i] * np.tile(k, len(W))
        return W2

    used = {}
    EFFECTIVE.clear()
    W = filt(W, Mv, used)
    rng = np.random.default_rng(1)
    if TLIFT:
        return tlift_loop(p, cp, W, Mv, used, cl, filt, lift, ordB, PCOF, rng)
    while len(W) > 0:
        opts = set()
        for l in SIEVE:
            for i in range(R):
                f = ordB[l][i] // math.gcd(ordB[l][i], Mv[i])
                for q in map(int, pari.factor(f)[0]) if f > 1 else []:
                    if q not in PCOF:
                        opts.add((i, q))
        best = None
        for (i, q) in sorted(opts):
            if Mv[i] * q > maxmod or len(W) * q > maxcand:
                continue
            Mv2 = list(Mv)
            Mv2[i] *= q
            idx = rng.choice(len(W), size=min(len(W), 300), replace=False)
            sw = lift(W[idx], Mv, i, q)
            keepeff = set(EFFECTIVE)
            sw = filt(sw, Mv2, dict(used), verbose=False)
            EFFECTIVE.clear()
            EFFECTIVE.update(keepeff)
            est = len(W) * len(sw) / len(idx)
            if best is None or est < best[0]:
                best = (est, i, q)
        if best is None:
            print(f"      stuck: {len(W)} candidates mod {Mv}, no admissible lift")
            return None
        est, i, q = best
        W = lift(W, Mv, i, q)
        Mv[i] *= q
        print(f"      lift coordinate {i} by {q}: moduli {Mv}, {len(W)} candidates (estimate after filters {est:.0f})", flush=True)
        W = filt(W, Mv, used)
    use = sorted(EFFECTIVE | {(p, cp)}, key=str)
    return Mv, use


def functional(l, q):
    """for v_q(#J(F_l)) = 1: the functional v -> (N/q)(v . B) in J(F_l)[q] = Z/q, as a vector in F_q^R (w.r.t. some
    generator), "skip" if v_q(N) != 1, None if it is zero"""
    J = jac_mod(l)
    N = nJ(l)
    if N % q or (N // q) % q == 0:
        return "skip"
    gs = [J.mul(N // q, J.reduce(*reduce_mod(B, l))) for B in BS]
    nz = [i for i in range(R) if not J.iszero(gs[i])]
    if not nz:
        return None
    gen = gs[nz[0]]
    dl = {}
    T = J.ZERO
    for c in range(q):
        dl[J.key(T)] = c
        T = J.add(T, gen)
    assert J.iszero(T)
    return tuple(dl[J.key(x)] for x in gs)


import functools
nJ = functools.lru_cache(maxsize=None)(nJ)  # session 26: cache #J(F_l) (rebinds the global used by group_data / functional)
SAT_L = None


def saturated_at(q, lmax=None, qmax=30000):
    """q does not divide [J(Q) : G] if the functionals from primes l with v_q(#J(F_l)) = 1 span the dual of F_q^R:
    if q P = v . B with v not in q Z^R, then v mod q lies in the kernel of every such functional."""
    if q > qmax:
        return None
    if lmax is None:
        lmax = int(os.environ.get("GRR_SATLMAX", "400"))  # larger values need hyperellcharpoly at large l (slow: ~1 s per prime at l ~ 800)
    global SAT_L
    if SAT_L is None or SAT_L[-1] < lmax:
        SAT_L = [l for l in range(3, lmax + 1) if pari.isprime(l) and discF % l != 0 and DEN % l != 0]
    rows, ls = [], []
    for l in SAT_L:
        if l > lmax:
            break
        w = functional(l, q)
        if w == "skip" or w is None:
            continue
        cand = rows + [list(w)]
        if int(pari.matrank(pari.matrix(len(cand), R, [x for r_ in cand for x in r_]) * pari.Mod(1, q))) > len(rows):
            rows, ls = cand, ls + [l]
            if len(rows) == R:
                return tuple(ls)
    return None


def padic_sat_mod_p(vecs, p):
    """F_p-reduction of the saturation in Z_p^G of the Q_p-span of vecs (independent)"""
    vecs = [list(v) for v in vecs]
    for _ in range(200):
        red = []
        for v in vecs:
            mv = min(int(pari.valuation(x, p)) for x in v)
            red.append([x / pari(p) ** mv for x in v])
        vecs = red
        Mb = pari.matrix(len(vecs), G, [modp(x, p) for v in vecs for x in v]) * pari.Mod(1, p)
        if int(pari.matrank(Mb)) == len(vecs):
            return [[modp(x, p) for x in v] for v in vecs]
        ker = pari.matker(pari.mattranspose(Mb))  # combination of rows that vanishes mod p
        c = [int(pari.lift(ker[i, 0])) for i in range(len(vecs))]
        j = max(i for i in range(len(vecs)) if c[i] % p)
        cj_inv = pow(c[j], -1, p)
        newv = [sum(c[i] * cj_inv * vecs[i][k] for i in range(len(vecs))) / p for k in range(G)]
        vecs[j] = newv
    raise AssertionError("saturation did not terminate (precision?)")


def _trace(a, U):
    """trace of the polynomial a in the etale Q_p-algebra Q_p[X]/U"""
    return pari.trace(pari.Mod(a, U))


def _charpoly_alg(Y):
    """Session 25: charpoly of a polmod Y = Mod(a, U) over Q_p via the matrix of multiplication by Y in the basis 1, X, ...
    PARI's charpoly on p-adic polmods can lose precision badly or raise 'incorrect priority in RgXQ_charpoly' when U has an
    inexact zero coefficient (e.g. O(3^120)*X^2). Tested against the exact rational charpoly: agreement to v_p >= 112, where
    PARI's polmod charpoly agreed only to v_p >= 1 (or worse). Used only for Newton polygons (disc check + series tails)."""
    U = Y.mod()
    d = int(pari.poldegree(U))
    Xv = pari.variable(U)
    cols = [pari.lift(Y * pari.Mod(Xv ** j, U)) for j in range(d)]
    return pari.charpoly(pari.matrix(d, d, [pari.polcoef(cols[j], i, Xv) for i in range(d) for j in range(d)]))


def _ev_alg(coefs, Z):
    """sum_m coefs[m] Z^m in the algebra (Horner)"""
    acc = pari(0)
    for m in range(len(coefs) - 1, -1, -1):
        acc = acc * Z + coefs[m]
    return acc


def log_trace(Dd, p):
    """log_trace0 at working precision PP; if cancellation leaves < 60 digits, retry at 4x and 16x the precision"""
    for wp in (PP, 4 * PP, 16 * PP):
        res, info = log_trace0(Dd, p, wp)
        if res is None:
            return res, info
        out, (tmin, prec) = res
        if prec >= 60 or prec >= tmin:  # retry only if the p-adic working precision (not the series tail) is the limit
            return (out, min(tmin, prec)), info + (f" [working precision {wp}]" if wp != PP else "")
    return None, info + f" (precision {prec} even at working precision {wp})"


def log_trace0(Dd, p, PP):
    """GENERAL log (session 23): K = [D - d inf] with D = div(u, v) in the kernel of reduction at p, any shape, any genus.
    Factor u over Q_p and group the roots: (a) roots with v_p(x) < 0 lie in the disc at inf: contribution
    Tr_{Q_p[X]/U_inf} Phi_i(t), t = X^g / v(X); (b) roots reducing to x0 in F_p with F(x0) a unit mod p (non-Weierstrass;
    F(x0) square or not): on the branch Y = Y0 sq(z), z = X - x0, sq = sqrt(F(x0 + z)/F(x0)), a point P = (r, v(r)) has
    sign s_r = v(r) / (Y0 sq(z_r)) and int_inf^P omega_i = s_r (c_i + R_i(z_r) / Y0), c_i = int_inf^Q0 omega_i. The c_i
    cancel iff sum_r s_r = 0, i.e. Tr(v / sq(z)) = 0 (checked), and then the contribution is Tr(v R_i(z) / sq(z)) / F(x0)
    (Y0 drops out because Y0^2 = F(x0)). Unsupported (returns None): roots reducing to a Weierstrass x0, to points over
    F_(p^f) with f > 1 in x, or repeated factors. This subsumes log_inf / log_affine_pair / log_conj_pair / log_mixed
    (cross-checked against them in chabauty())."""
    u, v = Dd
    d = int(pari.poldegree(u))
    if d == 0:
        return None, "zero"
    fac = pari.factorpadic(u, p, PP)
    groups = {}
    for j in range(int(pari.matsize(fac)[0])):
        if int(fac[1][j]) != 1:
            return None, "repeated p-adic factor"
        fj = fac[0][j]
        fj = fj / pari.pollead(fj)
        rv = [Fraction(str(x)) for x in pari.newtonpoly(fj, p)]
        if all(r < 0 for r in rv):
            key = "inf"
        elif all(r >= 0 for r in rv):
            dj = int(pari.poldegree(fj))
            key = None
            for x0 in range(p):
                sh = pari.subst(fj, "X", pari(f"X + {x0}"))
                if all(int(pari.valuation(pari.polcoef(sh, i, "X"), p)) >= 1 for i in range(dj)):
                    key = x0
                    break
            if key is not None and FORCE_EXT and int(pari.valuation(pari.subst(FQ, "X", key), p)) == 0:
                key = ("ext", f"X - {key}")  # test only: route an F_p group through the Q_q code (f = 1)
            if key is None:
                # session 23: reduction = hbar^e with hbar irreducible of degree f > 1 (x-coordinates in F_(p^f))
                fint = pari.Pol([pari.truncate(pari.polcoef(fj, dj - i, "X")) for i in range(dj + 1)], "X")
                fb = pari.factormod(fint, p)
                if int(pari.matsize(fb)[0]) != 1:
                    return None, "reduction of an irreducible factor is not a prime power"
                key = ("ext", str(pari.lift(fb[0][0])))
        else:
            return None, "mixed root valuations in an irreducible factor"
        groups[key] = groups.get(key, pari.Pol(pari(1) + pari(f"O({p}^{PP})"), "X")) * fj
    out = [pari(0)] * G
    tails = []
    desc = []
    O = pari(f"O({p}^{PP})")
    for key, U in groups.items():
        dU = int(pari.poldegree(U))
        if key == "inf":
            vinv = pari.lift(pari.Mod(v * (1 + O), U) ** -1)
            T = pari.Mod(X ** G * vinv, U)
            cp = _charpoly_alg(T)
            tv = [Fraction(str(x)) for x in pari.newtonpoly(cp, p)]
            assert all(x > 0 for x in tv)
            mu = min(tv)
            for i in range(G):
                out[i] += pari.trace(_ev_alg(cPhi[i], T))
            tails.append(min(float(m * mu) - math.log(m, p) for m in range(MM + 1, 50 * MM)))
            desc.append(f"inf x{dU} (v_t >= {mu})")
            continue
        if isinstance(key, tuple):
            # roots reduce to x0-bar in F_q, q = p^f, f > 1. Q_q = Q_p[w]/T, T = (lift of hbar)(w), x0 = w. Hensel-lift the
            # factorisation U = prod_i (X - w^(p^i))^E over Z_q (polhensellift with [p, T]); U0 = the factor near x0 = w. The
            # branch formula of (b) applies verbatim over Q_q (contribution C0 in Q_q); the conjugate factors give sigma^i(C0),
            # so the total is Tr_{Q_q/Q_p} C0. Sign-sum condition Tr_{Q_q[X]/U0}(v / sq(z)) = 0 checked in Q_q. Tail bound: the
            # roots of U0 satisfy v_p(r - x0) >= 1/E (ramification index <= E = deg U0).
            hb = pari(key[1])
            f = int(pari.poldegree(hb))
            T = pari.subst(hb, "X", WQ)
            E = dU // f
            Uint = pari.Pol([pari.truncate(pari.polcoef(U, dU - i, "X")) for i in range(dU + 1)], "X")
            Bs = []
            for i in range(f):
                wi = pari.lift(pari.Mod(WQ, T) ** (p ** i))
                Bs.append(pari.lift((X - pari.Mod(wi, T)) ** E))
            lifts = pari.polhensellift(Uint, Bs, pari([p, T]), PP) if f > 1 else [Uint]
            U0 = sum(pari.Mod(pari.polcoef(lifts[0], k, "X") * (1 + O), T) * X ** k for k in range(E + 1))
            rem = pari.lift(pari.Mod(pari.Pol([pari.polcoef(U, dU - i, "X") for i in range(dU + 1)], "X"), U0))
            vrem = int(pari.valuation(pari.lift(rem), p))  # min over all p-adic coefficients (an O(p^k) zero counts as k)
            assert vrem >= PP - 10, f"Hensel factor U0 does not divide U (v = {vrem})"
            x0q = pari.Mod(WQ, T)
            F0q = pari.subst(FQ, "X", x0q)
            if int(pari.valuation(pari.norm(F0q), p)) > 0:
                return None, "roots in a Weierstrass disc over F_(p^f)"
            sser = pari.Ser(pari.subst(FQ, "X", x0q + ZV) / F0q, ZV, MM + 2)  # constant term 1
            sqq = pari.Ser(pari(1), ZV, MM + 2)
            for _ in range(10):  # Newton: the square root with constant term 1 (PARI's sqrt returns both roots here)
                sqq = (sqq + sser / sqq) / 2
            chk = sqq * sqq - sser
            assert all(pari.polcoef(chk, m, ZV) == 0 for m in range(MM + 1)), "Newton square root not converged"
            isqq = 1 / sqq
            isqc = [pari.polcoef(isqq, m, ZV) for m in range(MM + 1)]
            Rq = [pari.intformal((x0q + ZV) ** i / sqq, ZV) for i in range(G)]
            Rc = [[pari.polcoef(Rq[i], m, ZV) for m in range(MM + 1)] for i in range(G)]
            Z = pari.Mod(X - x0q, U0)
            vU = pari.Mod(v * (1 + O), U0)
            wel = vU * _ev_alg(isqc, Z)
            ssum = pari.trace(wel)
            if DEBUG:
                print("      [ext] T =", T, "E =", E, "ssum =", ssum, "types:", pari.type(sser), pari.type(isqc[1]))
            assert pari.lift(ssum) == 0 or int(pari.valuation(pari.lift(ssum), p)) >= 40, f"sum of branch signs != 0 over F_{p}^{f}"
            for i in range(G):
                C0 = pari.trace(wel * _ev_alg(Rc[i], Z)) / F0q
                out[i] += pari.trace(C0)
            vz = Fraction(1, E)
            tails.append(min(float(m * vz) - math.log(m, p) for m in range(MM + 1, 50 * MM)))
            desc.append(f"x0 in F_{p}^{f} ({key[1]}) x{dU} (v_z >= {vz})")
            continue
        x0 = key
        F0 = int(pari.subst(FQ, "X", x0))
        if F0 % p == 0:
            # Weierstrass disc around W = (e, 0), e in Z_p the Hensel root of F at x0 (simple: p is good). [W - inf] is
            # 2-torsion, so int_inf^P omega_i = int_W^P omega_i = S_i(y), with x = e + h(y^2), F(e + h(s)) = s and
            # omega_i = x^i dx / y = 2 (e + h(y^2))^i h'(y^2) dy. No sign condition is needed. Contribution: Tr S_i(v(X)).
            roots = [r for r in pari.polrootspadic(FQ, p, PP) if int(pari.valuation(r - x0, p)) >= 1]
            assert len(roots) == 1, "Weierstrass root not unique mod p"
            e = roots[0]
            if (p, x0, PP) not in _wser:
                Fpol = pari.subst(FQ, "X", e + pari("hh"))  # drop the constant F(e) = O(p^PP): build the series from k >= 1
                Fh = sum(pari.polcoef(Fpol, k, "hh") * pari("hh") ** k for k in range(1, DEG + 1)) + pari(f"O(hh^{MM + 3})")
                hs = pari.serreverse(Fh)  # h as a series in s (Fh(0) = F(e) = 0 to working precision)
                hs = pari.subst(hs, "hh", pari("s"))
                hsy = pari.subst(hs, "s", pari("yy^2"))
                dh = pari.subst(pari.deriv(hs, "s"), "s", pari("yy^2"))
                Ssers = [pari.intformal(2 * (e + hsy) ** i * dh, "yy") for i in range(G)]
                _wser[(p, x0, PP)] = [[pari.polcoef(S, m, "yy") for m in range(2 * MM + 1)] for S in Ssers]
            Sc = _wser[(p, x0, PP)]
            Yel = pari.Mod(v * (1 + O), U)
            cpY = _charpoly_alg(Yel)
            vy = min(Fraction(str(x)) for x in pari.newtonpoly(cpY, p))
            assert vy > 0, "points not in the Weierstrass disc"
            for i in range(G):
                out[i] += pari.trace(_ev_alg(Sc[i], Yel))
            tails.append(min(float(m * vy) - math.log(m, p) for m in range(2 * MM + 1, 50 * MM)))
            desc.append(f"Weierstrass x0 = {x0} x{dU} (v_y >= {vy})")
            continue
        R, sq = aff_series(p, x0)
        isq = pari(f"1/({sq})")
        isqc = [pari.polcoef(isq, m, "z") for m in range(MM + 1)]
        Z = pari.Mod(pari(f"X - {x0}") * (1 + O), U)
        vU = pari.Mod(v * (1 + O), U)
        w = vU * _ev_alg(isqc, Z)  # = s_r Y0 at each root
        ssum = pari.trace(w)
        assert int(pari.valuation(ssum, p)) >= 40, f"sum of branch signs != 0 at x0 = {x0}"
        for i in range(G):
            out[i] += pari.trace(w * _ev_alg(R[i], Z)) / F0
        vz = min(Fraction(str(x)) for x in pari.newtonpoly(pari.subst(U, "X", pari(f"X + {x0}")), p))
        assert vz > 0
        tails.append(min(float(m * vz) - math.log(m, p) for m in range(MM + 1, 50 * MM)))
        desc.append(f"x0 = {x0} x{dU} (v_z >= {vz}{', F(x0) non-square' if int(pari.kronecker(F0, p)) == -1 else ''})")
    prec = min(int(pari.padicprec(x, p)) for x in out)
    if DEBUG:
        print(f"      [log_trace0 wp={PP}] groups {desc}, tails {[round(t, 1) for t in tails]}, padicprec {prec}", flush=True)
    return (out, (min(tails), prec)), "trace log: " + " + ".join(desc)


_wser = {}
WQ = pari('varlower("wq")')  # session 23: variable of Q_q = Q_p[wq]/T, lower priority than X and z
FORCE_EXT = __import__("os").environ.get("GR1G_FORCE_EXT", "") == "1"  # test only: F_p groups via the Q_q branch with f = 1
ZV = pari('varhigher("zq")')  # series variable for the F_(p^f) branch series (must outrank WQ)
DEBUG = __import__("os").environ.get("GR1G_DEBUG") == "1"
TRACE_ONLY = __import__("os").environ.get("GR1G_TRACE_ONLY") == "1"


def log_any(Dd, p):
    """session 23 (gr2g): old log formulas first; log_trace always as cross-check (must agree) and as fallback"""
    res, info = (None, "trace only") if TRACE_ONLY else log_inf(Dd, p)
    if res is None and not TRACE_ONLY:
        res, info2 = log_affine_pair(Dd, p)
        info = info2 if res is not None else info + "; " + str(info2)
    if res is None and int(pari.poldegree(Dd[0])) == 3 and not TRACE_ONLY:
        res, info3 = log_mixed(Dd, p)
        info = info3 if res is not None else info + "; " + str(info3)
    rt, it = log_trace(Dd, p)
    if res is not None and rt is not None:
        agree = min(int(pari.valuation(res[0][i] - rt[0][i], p)) for i in range(G))
        assert agree >= min(res[1], rt[1]) - 5, f"old and trace logs disagree (v_p = {agree})"
        info = f"{info} [trace log agrees to v_p >= {agree}]"
    if res is None and rt is not None:
        res, info = rt, it
    elif res is None:
        info = f"{info}; trace: {it}"
    return res, info



def chabauty_r(p):
    """E_1..E_r = LLL-short basis of the kernel lattice Lambda_p = {v: v . B-bar = 0 in J(F_p)} (determinant |H_p|), so the
    E_i lie in the kernel of reduction and have small height. Logs of small combinations c . E; log E_i solved from R of
    them (det prime to p), linearity verified on the others (v_p >= 30)."""
    g = data[p]
    lat = pari.matrix(R, R, [g.rel[j][i] for i in range(R) for j in range(R)])  # columns rel_j
    bas = lat * pari.qflll(lat)
    E = [[int(bas[i, j]) for i in range(R)] for j in range(R)]
    Z = canon(g, np.array(E, dtype=np.int64))
    assert all((z == 0).all() for z in Z)
    assert abs(int(pari.matdet(bas))) == g.H
    print(f"    p = {p}: short kernel vectors v with v . B = 0 mod p: {E}")
    combos = [tuple(1 if j == i else 0 for j in range(R)) for i in range(R)]
    extra = []
    for s in range(2, 2 + R):
        pass
    import itertools
    for c in itertools.product([0, 1, -1, 2], repeat=R):
        if any(c) and c not in combos and sum(abs(x) for x in c) >= 2:
            extra.append(c)
    extra.sort(key=lambda c: (sum(abs(x) for x in c), c))
    logs = {}
    for c in combos + extra:
        v = [sum(c[i] * E[i][k] for i in range(R)) for k in range(R)]
        D = JQ.ZERO
        for k in range(R):
            D = JQ.add(D, JQ.mul(v[k], BS[k]))
        if JQ.iszero(D):
            continue
        res, info = log_any(D, p)
        if res is not None:
            logs[c] = res
            print(f"    p = {p}: {c} . E = {v} . B: {info}, precision {res[1]:.1f}, "
                  f"v_p(log) = {[int(pari.valuation(x, p)) for x in res[0]]}", flush=True)
        else:
            print(f"    p = {p}: {c} . E skipped ({info})", flush=True)
        if len(logs) >= R + 2:
            break
    ks = sorted(logs)
    basis = None
    for sub in itertools.combinations(ks, R):
        C = pari.matrix(R, R, [x for c in sub for x in c])  # rows = combos
        dC = int(pari.matdet(C))
        if dC != 0 and dC % p != 0:
            basis = (sub, C)
            break
    if basis is None:
        return None
    sub, C = basis
    Ci = pari.matsolve(C, pari.matid(R))  # C^-1
    Lsub = [logs[c][0] for c in sub]
    LE = [[sum(Ci[i, j] * Lsub[j][k] for j in range(R)) for k in range(G)] for i in range(R)]  # log E_i
    worst = 10**9
    nchk = 0
    for c, (Lc, ec) in logs.items():
        if c in sub:
            continue
        nchk += 1
        dv = min(int(pari.valuation(Lc[k] - sum(c[i] * LE[i][k] for i in range(R)), p)) for k in range(G))
        worst = min(worst, dv)
    print(f"    p = {p}: log E_i from combos {list(sub)}; linearity on {nchk} further combos: v_p >= {worst}")
    if nchk < 1 or worst < 30:
        return None
    mv = min(int(pari.valuation(x, p)) for v in LE for x in v)
    assert min(logs[c][1] for c in sub) > mv + 20, "insufficient precision"
    Vbar = padic_sat_mod_p(LE, p)
    print(f"    p = {p}: reduction of the saturated span of log J(Q) mod p: {Vbar}")
    return Vbar


def nonvanishing(Vbar, xy, p):
    w = [0] * (G - 1) + [1] if xy == "inf" else [pow(int(xy[0]), i, p) for i in range(G)]
    Mb = pari.matrix(len(Vbar) + 1, G, [x for v in Vbar for x in v] + w) * pari.Mod(1, p)
    return int(pari.matrank(Mb)) == len(Vbar) + 1


if os.environ.get("GRR_CHAB_ONLY"):  # TEST ONLY: Chabauty step at the given primes, no sieve, never decides
    for p in PRIMES:
        if p in data:
            tgt, why = known_keys(p)
            Vb = chabauty_r(p)
            if Vb is not None and tgt is not None:
                print(f"    TEST p = {p}: nonvanishing at known reductions: {[nonvanishing(Vb, xy, p) for xy in tgt.values()]}")
    print("=> TEST ONLY (GRR_CHAB_ONLY): no decision")
    sys.exit(0)
CHAB = {}
PSECS = float(os.environ.get("GRR_MULTI_PSECS", "0"))  # session 28, opt-in: time limit (s) for ONE prime's Chabauty data; 0 = no limit


def chab_limited(p):
    """chabauty_r(p), or None if GRR_MULTI_PSECS > 0 and it takes longer (cysignals alarm). Skipping a prime only removes
    information (no MULTI filter at p; p cannot decide), so it is always sound. Without the env var this is chabauty_r(p)."""
    if PSECS <= 0:
        return chabauty_r(p)
    from cysignals.alarm import alarm, cancel_alarm, AlarmInterrupt
    try:
        alarm(PSECS)
        try:
            return chabauty_r(p)
        finally:
            cancel_alarm()
    except AlarmInterrupt:
        print(f"    p = {p}: Chabauty data not obtained within GRR_MULTI_PSECS = {PSECS:.0f} s; prime skipped", flush=True)
        return None


def decide_at(p, tgt, mod, use):
    """Chabauty + saturation (+ PCOF_AUTO re-sieve) at p for a conclusive sieve; True iff decided (session 27: was the body of
    the candidate loop; same statements, 'continue' -> return False, 'done = True; break' -> return True)"""
    print(f"Chabauty at p = {p} (sieve modulus {mod}, primes {use})", flush=True)
    Vbar = CHAB[p] if p in CHAB else chab_limited(p)  # session 27: cached by the GRR_MULTI pre-pass (session 28: opt-in time limit)
    if Vbar is None:
        print(f"    p = {p}: Chabauty data not obtained")
        return False
    nz = all(nonvanishing(Vbar, xy, p) for xy in tgt.values())
    print(f"    some annihilating omega-bar is nonvanishing at each of the {len(tgt)} known reductions: {nz}")
    if not nz:
        return False
    if use == [(p, 1)] and data[p].H == data[p].N:
        print("    no bad class and H_p = J(F_p): every point of C(F_p) is the reduction of a known rational point; no saturation needed")
        need = []
    else:
        need = sorted(set(q for (l, c) in use for q in map(int, pari.factor(data[l].Nneed)[0])
                          if int(pari.valuation(data[l].Nneed, q)) > int(pari.valuation(c, q))) - {2})
    sat = {q: saturated_at(q) for q in need}
    print(f"    odd saturation needed at {need}: {sat}")
    if all(sat[q] is not None for q in need):
        return True
    failed = [q for q in need if sat[q] is None]
    if os.environ.get("GRR_PCOF_AUTO") == "1" and failed:
        # opt-in: redo the sieve at p with the unwitnessed q divided out (see PCOF in sieve_for); Chabauty data unchanged
        print(f"    PCOF_AUTO: re-sieving at p = {p} with cp = parts of e_p at {failed}", flush=True)
        sv2 = sieve_for(p, tgt, pcof=failed)
        if sv2 is None:
            print(f"    PCOF_AUTO: sieve at p = {p} not conclusive")
            return False
        use2 = sv2[1]
        need2 = sorted(set(q for (l, c) in use2 for q in map(int, pari.factor(data[l].Nneed)[0])
                           if int(pari.valuation(data[l].Nneed, q)) > int(pari.valuation(c, q))) - {2})
        sat2 = {q: (sat[q] if q in sat and sat[q] is not None else saturated_at(q)) for q in need2}
        print(f"    PCOF_AUTO: sieve primes {use2}; odd saturation needed at {need2}: {sat2}")
        if all(sat2[q] is not None for q in need2):
            return True
    return False


def targets_at(p):
    """targets (known reductions, plus WDISC discs) at p, or None (session 27: was the head of the main loop, same statements)"""
    if p not in data or p == 2:
        return None
    tgt, why = known_keys(p)
    if tgt is None:
        print(f"p = {p}: skipped ({why})")
        return None
    if os.environ.get("GRR_WDISC") == "1":
        # opt-in, as gr2g GR2_WDISC: F irreducible, p does not divide disc F, so a root x0 of F mod p lifts to a NON-rational
        # Weierstrass point W with int_inf^W omega = 0 (2-torsion); if some annihilating omega-bar is nonzero at (x0, 0) (the
        # nonvanishing() test, required below for every target), Strassmann in the uniformizer y shows that W is the only
        # zero in its disc, so the disc has no rational point; its class is treated as a target.
        # torsion mode: roots of a LINEAR Q-factor lift to rational Weierstrass points (knownW targets), not used here
        assert discF % p != 0 and p >= 3 and all(pari.polisirreducible(f) for f in FAC)
        lin_roots = [int(pari.lift(pari.Mod(-pari.polcoef(f, 0, "X"), p))) for f in FAC if int(pari.poldegree(f)) == 1]
        for c, Q in data[p].who.items():
            if Q != "inf" and int(Q[1]) % p == 0 and c not in tgt and int(Q[0]) % p not in lin_roots:
                tgt[c] = Q
                print(f"p = {p}: Weierstrass point ({Q[0]}, 0) mod p has AJ in H_p: its disc is a target (nonvanishing checked later)")
    return tgt


MULTI = os.environ.get("GRR_MULTI") == "1"
TGT = {}
if MULTI:
    # session 27, opt-in GRR_MULTI=1: Chabauty at EVERY prime first. Where an annihilating omega-bar is nonvanishing at all targets of
    # p2 (each target disc then holds no rational point other than its known point, or none for a WDISC disc), an unknown rational
    # point reduces mod p2 to a p2-BAD point. So the sieve filter at l = p2 (when sieving at another prime p) may use the bad classes
    # only (data[p2].table_bad = AJ hits minus target classes; full data at p2, AJ injective on C(F_p2)). Any decision that used such a
    # filter rests on Chabauty at p2 as well; those primes are listed in 'primes' (EFFECTIVE) and in the MULTI line printed here.
    MULTI_SECS = float(os.environ.get("GRR_MULTI_SECS", "480"))  # pre-pass budget; later primes keep their normal filters
    t0m = time.time()
    for p2 in PRIMES:
        if time.time() - t0m > MULTI_SECS:
            print(f"MULTI: pre-pass budget {MULTI_SECS:.0f} s used; primes from {p2} on keep their normal filters", flush=True)
            break
        t2 = targets_at(p2)
        if t2 is None:
            continue
        TGT[p2] = t2
        Vb2 = chab_limited(p2)  # session 28: = chabauty_r(p2) unless GRR_MULTI_PSECS > 0
        if Vb2 is None:
            print(f"MULTI: p = {p2}: Chabauty data not obtained")
            continue
        CHAB[p2] = Vb2
        nz2 = all(nonvanishing(Vb2, xy, p2) for xy in t2.values())
        if nz2:
            assert data[p2].cof == 1
            tb = data[p2].table.copy()
            for c in t2:
                tb[c] = False
            data[p2].table_bad = tb
        print(f"MULTI: p = {p2}: nonvanishing at all {len(t2)} targets: {nz2}" + (f"; its filter keeps only the {int(tb.sum())} bad classes" if nz2 else ""), flush=True)
done = False
cands = []
tried = set()
for p in PRIMES:
    tgt = TGT[p] if p in TGT else targets_at(p)
    if tgt is None:
        continue
    print(f"sieve for p = {p} (#J = {data[p].N}, ords {data[p].ords}, |H_p| = {data[p].H}, "
          f"{int(data[p].table.sum())} points of C(F_p) with AJ in H_p)", flush=True)
    sv = sieve_for(p, tgt)
    if sv is None:
        print(f"    sieve for p = {p}: not conclusive")
        continue
    cands.append((len(sv[1]), p, tgt, sv))
    if TLIFT:  # session 27: interleave (stop at the first prime that decides; later primes are not sieved)
        tried.add(p)
        if decide_at(p, tgt, *sv):
            done = True
            break
for _, p, tgt, (mod, use) in sorted(cands, key=lambda x: (x[0], x[1])):
    if done:
        break
    if p in tried:
        continue
    done = decide_at(p, tgt, mod, use)
if TORS:
    if done:
        print(f"=> CLASS eps = {EPS}: every {'INTEGRAL' if INTEGRAL else 'rational'} point of class {EPS} is in {{inf}} + {[(str(x), str(y)) for x, y in known]} + "
              f"Weierstrass {[(str(x), '0') for x in knownW]} (conditional on dim Sel^2 = {R + 1}, i.e. rank J(Q) = {R})")
    else:
        print(f"=> CLASS eps = {EPS}: NOT decided by this run")
elif done and INTEGRAL:  # session 27 (GRR_INTEGRAL=1): only integral points were sieved
    print(f"=> INTEGRAL POINTS: every point of C with x in Z is in {[(str(x), str(y)) for x, y in known if pari(x).denominator() == 1]} "
          f"(conditional on rank J(Q) <= {R}, i.e. dim Sel^2 = {R})")
elif done:
    print(f"=> C(Q) = {{inf}} + {[(str(x), str(y)) for x, y in known]} (conditional on rank J(Q) <= {R}, i.e. dim Sel^2 = {R})")
else:
    print("=> NOT decided by this run")
