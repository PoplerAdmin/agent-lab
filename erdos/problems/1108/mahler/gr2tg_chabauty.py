#!/usr/bin/env python3
"""Session 23 gr2tg = L8r2/gr2t_chabauty.py + log_trace (general p-adic log of kernel divisors, incl. F_(p^f) x-coordinates;
copied verbatim from gr2g_chabauty.py) + fast aff_series; log_any cross-checks the old formulas against log_trace (must agree).
gr2t (claude-1, session 22): copy of gr2_chabauty.py for F with EXACTLY TWO Q-irreducible factors, so J(Q)[2] = Z/2 = <T>,
T = (f0, 0) the Weierstrass divisor of the smaller factor f0 (deg f0 <= g). Input: dim Sel^2 = 3 (../red_descent.py).
Changes w.r.t. gr2 (everything else, incl. the log machinery, chabauty2, filters and filter_sound, is unchanged):
  - step 1: the 7 nonzero combinations of B1, B2, T have non-square x - theta images in L = prod K_i (componentwise), so
    J(Q)/2J(Q) = <B1, B2, T>, rank 2, and G = <B1, B2, T> has odd index m.
  - CLASS eps (env GR2T_EPS in {0, 1}): with m x = a' B1 + b' B2 + eps T for x = [Q - inf] (eps well defined), reduction
    gives m (x-bar - eps T-bar) = a' B1-bar + b' B2-bar ((1 - m) eps T-bar = 0, m odd). So x-bar - eps T-bar plays the role
    of x-bar in gr2: tables list AJ(Q) - eps T-bar (resp. c_s (AJ(Q) - eps T-bar)) when it lies in H_l (resp. c_s H_l), and
    filter_sound / saturation apply verbatim. A run with GR2T_EPS = e proves: every rational point of class e reduces mod
    p to the reduction of a known point (targets = known points whose shifted AJ lies in H_p); with the Chabauty disc
    argument, all rational points of class e are known. The full claim needs BOTH runs (e = 0 and e = 1) to decide.
  - known points include rational Weierstrass points (x0, 0); disc test as in gr1t (uniformizer y, same w(x0) condition).
Original gr2 header follows.
Rank-2 Chabauty-Coleman + 2-dimensional Mordell-Weil sieve for y^2 = F(X), F monic of odd degree 2g+1 >= 7, irreducible
over Q (so J(Q)[2] = 0), when dim Sel^2(J/Q) = 2 < g. Generalises ../gr1_chabauty.py (rank 1); the p-adic log machinery
(log_inf, log_affine_pair, log_conj_pair, log_mixed, Jacobian over Q and F_l) is copied from it verbatim (only argv
positions changed).
Inputs: F and two classes B1, B2 as Mumford pairs 'u;v' (u | F - v^2). Steps:
  1. B1, B2, B1+B2 have non-square x - theta images in L = Q[t]/F => independent in J(Q)/2J(Q); with dim Sel^2 = 2:
     rank J(Q) = 2 and G = <B1, B2> has odd index m. Odd torsion excluded by gcd #J(F_l).
  2. For good primes l < GR2_LMAX (default 80): H_l = <B1-bar, B2-bar> enumerated (canonical coordinates), and the set of
     (a, b) with a B1-bar + b B2-bar = [Q - inf], Q in C(F_l). For GR2_LMAX <= l <= GR2_LMAX2 (env; default off): the
     same for the S-primary part only (c = #J(F_l)/S-part; c B1, c B2, c AJ(Q)), S = {2..13} + primes of e_p.
  3. If m is prime to #J(F_l) for every used l (checked in step 6), every rational point Q has
     [Q - inf]-bar = a B1-bar + b B2-bar in all J(F_l) with ONE pair (a, b) in Z^2 (multiply by m^-1 mod the exponents).
     Sieve: (a, b) mod M whose image at the Chabauty prime p is AJ of a point of C(F_p) that is NOT the reduction of a
     known rational point. Pure filters: at l, with g = gcd(e_l, M), c = e_l/g, require c(a B1 + b B2) in c AJ(C(F_l))
     (depends on (a, b) mod g only); lifts M -> qM one prime at a time (sampled estimate). Until none survive => every
     rational point reduces mod p to the reduction of a known point. A filter (l, c) needs m prime to the exponent of
     c J(F_l): saturation is required at the primes q | #J(F_l) (S-part for smooth data) with v_q(#J) > v_q(c).
     A filter (l, c) is used only if every odd q | #J with v_q(#J) <= v_q(c) (not saturation-checked) has the full q-part
     in H_l (filter_sound), so that the reduction of every rational point lies in H_l and the table of c AJ(Q) is complete.
  4. Chabauty at p: E1, E2 = LLL-short basis of the lattice of (a, b) with a B1-bar + b B2-bar = 0 in J(F_p) (kernel
     of reduction, small height); logs of several small combinations c1 E1 + c2 E2 (disc at inf / split pair /
     conjugate pair / mixed), log E1, log E2 solved from two of them, linearity verified on the others (v_p >= 30). The
     annihilator of log J(Q) reduces mod p to Vbar^perp, Vbar = reduction of the saturated span of log E1, log E2.
  5. At each known point's reduction Q-bar (affine, non-Weierstrass, or inf; all distinct mod p) some annihilating
     omega-bar is nonvanishing iff w(Q-bar) not in Vbar (w = (1, x0, ..., x0^(g-1)) or (0, ..., 0, 1) at inf). Then that
     disc holds at most one rational point (Strassmann, p >= 3).
  6. Odd saturation: for every odd prime q required in step 3: two primes l', l'' with v_q(#J) = 1 whose
     functionals (a, b) -> (#J/q)(a B1 + b B2) have different kernel lines in F_q^2 => q does not divide m.
Output: C(Q) = {inf} + known points (PARI hyperellratpoints, height <= 1000), conditional on dim Sel^2 = 2 (certified
descent run separately: ../L8/l8_scan.py -> erdos/problems/686/cp_descent.py poly mode with bnfcertify).
Usage: [GR2_LMAX=60 GR2_LMAX2=300] gr2_chabauty.py 'F(X)' 'u1;v1' 'u2;v2' [p1,p2,... [M]]
Negative control: GR2_DROP_X=x1,x2 hides the known points with these x (the run must then NOT decide).
"""
import math
import sys
from fractions import Fraction
import cypari2

pari = cypari2.Pari()
pari.allocatemem(2 * 10**9)
FQ = pari(sys.argv[1])
DEG = int(pari.poldegree(FQ))
assert DEG % 2 == 1 and DEG >= 5 and pari.pollead(FQ) == 1 and pari.poldisc(FQ) != 0
import os
EPS = int(os.environ.get("GR2T_EPS", "0"))
assert EPS in (0, 1)
_fa = pari.factor(FQ)
FAC = sorted([_fa[0][i] for i in range(int(pari.matsize(_fa)[0]))], key=lambda f: int(pari.poldegree(f)))
assert len(FAC) == 2 and int(pari.poldegree(FAC[0])) <= (DEG - 1) // 2, "need exactly two Q-factors, the smaller of degree <= g"
G = (DEG - 1) // 2
NMAX = 40000
X = pari("X")
PRIMES = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 and sys.argv[4] else [l for l in range(3, 60) if pari.isprime(l)]
M = int(sys.argv[5]) if len(sys.argv) > 5 else 200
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


# ======================= rank-2 part (new in gr2_chabauty.py) =======================
import numpy as np
import os

CMAX = 400000  # cap on Jacobian operations per sieve prime


def parse_cls(s):
    us, vs = s.split(";")
    u = pari.Pol(pari(us), "X")
    v = pari.Pol(pari(vs), "X")
    u = u / pari.pollead(u)
    assert PX((FQ - v * v) % u) == 0, f"u does not divide F - v^2 for {s}"
    return JQ.reduce(u, v % u)


FAC_T = [pari.subst(f, "X", "t") for f in FAC]
for _i, _f in enumerate(FAC_T):
    pari(f"nfK{_i} = nfinit({_f})")


def is_sq_L(cs):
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
B1 = parse_cls(sys.argv[2])
B2 = parse_cls(sys.argv[3])
f0 = FAC[0]
d0 = int(pari.poldegree(f0))
TQ = JQ.reduce(pari.Pol(f0, "X"), pari.Pol(0 * f0, "X"))
assert not JQ.iszero(TQ) and JQ.iszero(JQ.add(TQ, TQ))
imgT = [pari(f"lift(Mod(({(-1) ** (d0 - 1)})*({FAC_T[1]}),{FAC_T[0]}))"), pari(f"lift(Mod(({(-1) ** d0})*({FAC_T[0]}),{FAC_T[1]}))")]
assert pari.issquare(pari(f"norm(Mod({imgT[0]},{FAC_T[0]}))") * pari(f"norm(Mod({imgT[1]},{FAC_T[1]}))"))
i1, i2 = ximg(B1), ximg(B2)
sq = []
for a in (0, 1):
    for b in (0, 1):
        for c in (0, 1):
            if a == b == c == 0:
                continue
            e = [pari(1), pari(1)]
            if a:
                e = cmul(e, i1)
            if b:
                e = cmul(e, i2)
            if c:
                e = cmul(e, imgT)
            sq.append(((a, b, c), is_sq_L(e)))
print(f"B1 = {B1}\nB2 = {B2}\nT = {TQ} (Weierstrass divisor of {f0})\nimages of a B1 + b B2 + c T squares in L? {sq}")
assert not any(v for _, v in sq), "B1, B2, T not independent in J(Q)/2J(Q)"
print("=> B1, B2, T independent in J(Q)/2J(Q); with dim Sel^2 = 3 and J(Q)[2] = Z/2: J(Q)/2J(Q) = <B1, B2, T>, rank J(Q) = 2,"
      " and G = <B1, B2, T> has odd index m in J(Q)")
print(f"CLASS eps = {EPS}: this run treats the rational points Q with m[Q - inf] in eps T + <B1, B2>")
rp = pari.hyperellratpoints(FQ, 1000)
known = [(pari(P[0]), pari(P[1])) for P in rp if pari(P[1]) != 0]
knownW = [pari(P[0]) for P in rp if pari(P[1]) == 0]
if os.environ.get("GR2_DROP_X"):  # NEGATIVE CONTROL ONLY: pretend the points with these x are unknown (the run must then fail)
    drop = [pari(t) for t in os.environ["GR2_DROP_X"].split(",")]
    known = [(x, y) for x, y in known if x not in drop]
    knownW = [x for x in knownW if x not in drop]
    print(f"NEGATIVE CONTROL: known points with x in {[str(t) for t in drop]} hidden; a correct run must NOT decide C(Q)")
print("known affine rational points (naive height <= 1000):", [(str(x), str(y)) for x, y in known], "+ inf; Weierstrass:",
      [str(x) for x in knownW])

good_l = [l for l in range(3, 400) if pari.isprime(l) and discF % l != 0]
tors = 0
for l in good_l[:12]:
    tors = math.gcd(tors, nJ(l))
while tors % 2 == 0:
    tors //= 2
print(f"odd part of gcd of #J(F_l), l in {good_l[:12]}: {tors}")
assert tors == 1, "odd torsion not excluded"


class GData:
    pass


def oddpart(n):
    while n % 2 == 0:
        n //= 2
    return n


def group_data(l):
    """image H_l = <B1-bar, B2-bar> in J(F_l): n1 = ord B1-bar, b0 = order of B2-bar mod <B1-bar>, b0 B2 = a0 B1.
    canonical coordinates of a B1 + b B2: ((a + (b div b0) a0) mod n1, b mod b0). table[a', b'] = 1 iff that element is
    AJ(Q) = [Q - inf] for some Q in C(F_l) (inf included)."""
    J = jac_mod(l)
    N = nJ(l)
    B1l = J.reduce(*reduce_mod(B1, l))
    B2l = J.reduce(*reduce_mod(B2, l))
    n1 = order(J, B1l, N)
    n2 = order(J, B2l, N)
    if n1 > CMAX:
        return None
    pts = curve_points(l)
    d1 = {}
    P = J.ZERO
    for a in range(n1):
        d1[J.key(P)] = a
        P = J.add(P, B1l)
    assert J.iszero(P)
    T = J.ZERO
    b0 = a0 = None
    for b in range(1, n2 + 1):
        T = J.add(T, B2l)
        if J.key(T) in d1:
            b0, a0 = b, d1[J.key(T)]
            break
        if n1 + b * (len(pts) + 1) > CMAX:
            return None
    if n1 + b0 * (len(pts) + 1) > CMAX:
        return None
    table = np.zeros((n1, b0), dtype=bool)
    who = {}
    nB2 = J.neg(B2l)
    Tl = J.reduce(*reduce_mod(TQ, l))
    assert not J.iszero(Tl) and J.iszero(J.add(Tl, Tl))
    for Q in ["inf"] + pts:
        T = J.ZERO if Q == "inf" else J.reduce(pari(f"Mod(1,{l})*(X-{Q[0]})"), pari.Pol(pari(f"Mod({Q[1]},{l})"), "X"))
        if EPS:
            T = J.add(T, Tl)  # AJ(Q) - T-bar = AJ(Q) + T-bar
        for b in range(b0):
            k = J.key(T)
            if k in d1:
                table[d1[k], b] = True
                who[(d1[k], b)] = Q
                break
            T = J.add(T, nB2)
    g = GData()
    g.l, g.N, g.J, g.B1l, g.B2l, g.n1, g.n2, g.b0, g.a0, g.table, g.who = l, N, J, B1l, B2l, n1, n2, b0, a0, table, who
    g.e = n1 * n2 // math.gcd(n1, n2)
    g.dens = table.sum() / table.size
    g.Nneed = N
    g.oddfull = oddpart(n1 * b0) == oddpart(N)
    return g


def canon(g, a, b):
    q = b // g.b0
    return (a + q * g.a0) % g.n1, b % g.b0


SIEVE_L = [l for l in good_l if l < int(os.environ.get("GR2_LMAX", "80"))]
data = {}
for l in SIEVE_L:
    g = group_data(l)
    if g is None:
        print(f"  l = {l}: skipped (group too large for the enumeration cap)")
        continue
    data[l] = g
    print(f"  l = {l}: #J = {g.N}, ord B1 = {g.n1}, ord B2 = {g.n2}, |H| = {g.n1 * g.b0}, exponent {g.e}, "
          f"AJ hits {int(g.table.sum())}, density {g.dens:.4f}", flush=True)
SIEVE = sorted(data)


def smooth_data(l, S, nmax=100000):
    """S-primary part only: c = #J(F_l) / (S-part); the filter uses c B1, c B2 and c AJ(Q). Valid under saturation at the
    primes of S dividing #J(F_l) (stored in Nneed)."""
    J = jac_mod(l)
    N = nJ(l)
    Ns = 1
    for q in S:
        while N % (Ns * q) == 0 and (N // Ns) % q == 0:
            Ns *= q
    if Ns < 40:
        return None
    c = N // Ns
    B1l = J.mul(c, J.reduce(*reduce_mod(B1, l)))
    B2l = J.mul(c, J.reduce(*reduce_mod(B2, l)))
    n1 = order(J, B1l, Ns)
    n2 = order(J, B2l, Ns)
    if n1 > nmax or n1 * n2 < 40:
        return None
    d1 = {}
    P = J.ZERO
    for a in range(n1):
        d1[J.key(P)] = a
        P = J.add(P, B1l)
    T = J.ZERO
    b0 = a0 = None
    for b in range(1, n2 + 1):
        T = J.add(T, B2l)
        if J.key(T) in d1:
            b0, a0 = b, d1[J.key(T)]
            break
    if n1 * b0 < 40 or b0 > 3000:
        return None
    table = np.zeros((n1, b0), dtype=bool)
    nB2 = J.neg(B2l)
    Tl = J.reduce(*reduce_mod(TQ, l))
    for Q in ["inf"] + curve_points(l):
        T = J.ZERO if Q == "inf" else J.reduce(pari(f"Mod(1,{l})*(X-{Q[0]})"), pari.Pol(pari(f"Mod({Q[1]},{l})"), "X"))
        if EPS:
            T = J.add(T, Tl)
        T = J.mul(c, T)
        for b in range(b0):
            k = J.key(T)
            if k in d1:
                table[d1[k], b] = True
                break
            T = J.add(T, nB2)
    g = GData()
    g.l, g.N, g.J, g.B1l, g.B2l, g.n1, g.n2, g.b0, g.a0, g.table, g.who = l, N, J, B1l, B2l, n1, n2, b0, a0, table, {}
    g.e = n1 * n2 // math.gcd(n1, n2)
    g.dens = table.sum() / table.size
    g.Nneed = Ns
    g.oddfull = oddpart(n1 * b0) == oddpart(Ns)
    return g


LMAX2 = int(os.environ.get("GR2_LMAX2", "0"))
if LMAX2:
    Sset = {2, 3, 5, 7, 11, 13}
    for p_ in PRIMES:
        if p_ in data:
            Sset |= set(int(q) for q in pari.factor(data[p_].e)[0])
    Sset = sorted(Sset)
    nsm = 0
    for l in good_l:
        if l < int(os.environ.get("GR2_LMAX", "80")) or l > LMAX2:
            continue
        g = smooth_data(l, Sset)
        if g is None:
            continue
        data[("s", l)] = g
        nsm += 1
    print(f"smooth-part sieve data (S = {Sset}): {nsm} primes l in [{os.environ.get('GR2_LMAX', '80')}, {LMAX2}]", flush=True)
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
    for c, Q in g.who.items():
        if (Q if Q == "inf" else tuple(Q)) in [r if r == "inf" else tuple(r) for r in keys.values()]:
            tgt[c] = Q
    print(f"    p = {p}: {len(tgt)} of {len(keys)} known reductions have AJ - {EPS} T-bar in H_p (targets of class {EPS})")
    return tgt, "ok"


EFFECTIVE = set()


def filter_sound(gl, c):
    """every odd prime q | Nneed with v_q(Nneed) <= v_q(c) (not saturation-checked for this filter) has v_q(|H_l|) = v_q(Nneed)"""
    Hord = gl.n1 * gl.b0
    for q in map(int, pari.factor(gl.Nneed)[0]):
        if q == 2:
            continue
        vN = int(pari.valuation(gl.Nneed, q))
        if vN <= int(pari.valuation(c, q)) and int(pari.valuation(Hord, q)) < vN:
            return False
    return True


def cof_table(gl, c):
    """table of canon(c * AJ(Q)), Q in C(F_l) (inf included), in the canonical coordinates of H_l"""
    t = np.zeros((gl.n1, gl.b0), dtype=bool)
    ca, cb = np.nonzero(gl.table)
    a2, b2 = canon(gl, (c * ca).astype(np.int64), (c * cb).astype(np.int64))
    t[a2, b2] = True
    return t


def apply_filters(A, Bv, M_, used, verbose=True):
    """pure filters (no lift): for every l, with g = gcd(e_l, M) and c = e_l / g, a candidate (a, b) mod M must satisfy
    c (a B1 + b B2) in c AJ(C(F_l)); this depends only on (a, b) mod g, which divides M."""
    changed = True
    while changed and len(A):
        changed = False
        for l in SIEVE:
            gl = data[l]
            g_ = math.gcd(gl.e, M_)
            if g_ == 1 or used.get(l) == g_:
                continue
            c = gl.e // g_
            if not filter_sound(gl, c):
                # soundness: the table only lists c AJ(Q) for Q with AJ(Q) in H_l (resp. c_s AJ(Q) in c_s H_l), so the reduction
                # D of a rational point must lie in H_l. Its 2-part does (m odd); its q-part does for every odd q that is
                # saturation-checked (all q with v_q(Nneed) > v_q(c) are); for the other odd q we need H_l's q-part to be full.
                continue
            t = cof_table(gl, c)
            ca, cb = canon(gl, (c * A) % gl.e, (c * Bv) % gl.e)
            keep = t[ca, cb]
            used[l] = g_
            if not keep.all():
                A, Bv = A[keep], Bv[keep]
                changed = True
                EFFECTIVE.add((l, c))
                if verbose:
                    print(f"      filter l = {l} (mod gcd(e_l, M) = {g_}): {len(A)} left", flush=True)
                if not len(A):
                    break
    return A, Bv


def sieve_for(p, tgt, maxcand=6 * 10**6, maxmod=10**9):
    """bad candidates: (a, b) mod M whose image at p is AJ of a point of C(F_p) that is NOT the reduction of a known point.
    Pure filters with cofactors (apply_filters) and lifts of M by one prime at a time (chosen by a sampled estimate).
    Success = no bad candidate survives. Every l whose filter removed something is recorded in 'used'."""
    g = data[p]
    bad = [c for c in zip(*np.nonzero(g.table)) if (int(c[0]), int(c[1])) not in tgt]
    print(f"    sieve at p = {p}: {len(bad)} bad AJ classes in H_p (points of C(F_p) that are not reductions of known points)")
    if not bad:
        return p, [(p, 1)]
    M_ = g.e
    A, Bv = [], []
    for (aa, bb) in bad:
        for q in range(M_ // g.b0):
            b = int(bb) + q * g.b0
            a_base = (int(aa) - q * g.a0) % g.n1
            for r in range(M_ // g.n1):
                A.append(a_base + r * g.n1)
                Bv.append(b)
    A = np.array(A, dtype=np.int64)
    Bv = np.array(Bv, dtype=np.int64)
    ca, cb = canon(g, A, Bv)
    assert g.table[ca, cb].all()
    used = {p: g.e}
    EFFECTIVE.clear()
    print(f"      start: modulus {M_}, {len(A)} bad candidates")
    A, Bv = apply_filters(A, Bv, M_, used)
    rng = np.random.default_rng(1)
    while len(A) > 0:
        qs = sorted(set(int(q) for l in SIEVE for q in pari.factor(data[l].e)[0]
                        if data[l].e % (int(q) ** (int(pari.valuation(M_, int(q))) + 1)) == 0))
        best = None
        for q in qs:
            newM = M_ * q
            if newM > maxmod or len(A) * q * q > maxcand:
                continue
            idx = rng.choice(len(A), size=min(len(A), 300), replace=False)
            sa, sb = A[idx], Bv[idx]
            ii, jj = np.meshgrid(np.arange(q), np.arange(q), indexing="ij")
            sa = (sa[:, None] + M_ * ii.reshape(1, -1)).reshape(-1)
            sb = (sb[:, None] + M_ * jj.reshape(1, -1)).reshape(-1)
            u2 = dict(used)
            keepeff = set(EFFECTIVE)
            sa, sb = apply_filters(sa, sb, newM, u2, verbose=False)
            EFFECTIVE.clear()
            EFFECTIVE.update(keepeff)
            est = len(A) * len(sa) / len(idx)
            if best is None or est < best[0]:
                best = (est, q)
        if best is None:
            print(f"      stuck: {len(A)} candidates mod {M_}, no admissible lift")
            return None
        est, q = best
        ii, jj = np.meshgrid(np.arange(q), np.arange(q), indexing="ij")
        A = (A[:, None] + M_ * ii.reshape(1, -1)).reshape(-1)
        Bv = (Bv[:, None] + M_ * jj.reshape(1, -1)).reshape(-1)
        M_ = M_ * q
        print(f"      lift by {q}: modulus {M_}, {len(A)} candidates (estimate after filters {est:.0f})", flush=True)
        A, Bv = apply_filters(A, Bv, M_, used)
    use = sorted(EFFECTIVE | {(p, 1)}, key=str)
    return M_, use


def functional(l, q):
    """for v_q(#J(F_l)) = 1: kernel of (a, b) -> (N/q)(a B1 + b B2) in J(F_l)[q] = Z/q, as a vector w in F_q^2 (kernel
    = F_q w), or None if the map is zero (kernel everything)"""
    J = jac_mod(l)
    N = nJ(l)
    if N % q or (N // q) % q == 0:
        return "skip"
    g1 = J.mul(N // q, J.reduce(*reduce_mod(B1, l)))
    g2 = J.mul(N // q, J.reduce(*reduce_mod(B2, l)))
    z1, z2 = J.iszero(g1), J.iszero(g2)
    if z1 and z2:
        return None
    if z1:
        return (1, 0)
    if z2:
        return (0, 1)
    T = J.ZERO
    for c in range(q):
        if J.key(T) == J.key(g2):
            return (-c % q, 1)  # g2 = c g1: a + c b = 0 on the kernel, kernel vector (-c, 1)
        T = J.add(T, g1)
    raise AssertionError("discrete log failed")


def saturated_at(q, lmax=400, qmax=30000):
    """q does not divide [J(Q) : G] if the kernels of the functionals from two primes l are different lines"""
    if q > qmax:
        return None
    ker = None
    for l in good_l:
        if l > lmax:
            break
        w = functional(l, q)
        if w == "skip" or w is None:
            continue
        if ker is None:
            ker = (w, l)
        elif (w[0] * ker[0][1] - w[1] * ker[0][0]) % q != 0:
            return (ker[1], l)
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


def chabauty2(p):
    """E1, E2 = LLL-short basis of the kernel lattice {(a, b): a B1-bar + b B2-bar = 0 in J(F_p)} (determinant |H_p|),
    so E1, E2 lie in the kernel of reduction and have small height. Logs of c1 E1 + c2 E2 for small (c1, c2)."""
    g = data[p]
    lat = pari.matrix(2, 2, [g.n1, -g.a0, 0, g.b0])  # columns (n1, 0), (-a0, b0)
    bas = lat * pari.qflll(lat)
    V = [(int(bas[0, j]), int(bas[1, j])) for j in range(2)]
    for (a, b) in V:
        assert canon(g, a, b) == (0, 0)
    print(f"    p = {p}: short kernel vectors (a, b) with a B1 + b B2 = 0 mod p: {V}")
    combos = [(1, 0), (0, 1), (1, 1), (1, -1), (2, 1), (1, 2), (2, -1), (1, -2)]
    logs = {}
    for c1, c2 in combos:
        a = c1 * V[0][0] + c2 * V[1][0]
        b = c1 * V[0][1] + c2 * V[1][1]
        E = JQ.add(JQ.mul(a, B1), JQ.mul(b, B2))
        if JQ.iszero(E):
            continue
        res, info = log_any(E, p)
        if res is not None:
            logs[(c1, c2)] = res
            print(f"    p = {p}: {c1}E1 + {c2}E2 = {a}B1 + {b}B2: {info}, precision {res[1]:.1f}, "
                  f"v_p(log) = {[int(pari.valuation(x, p)) for x in res[0]]}", flush=True)
        else:
            print(f"    p = {p}: {c1}E1 + {c2}E2 skipped ({info})", flush=True)
        if len(logs) >= 4:
            break
    ks = sorted(logs)
    pair = None
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            d = ks[i][0] * ks[j][1] - ks[i][1] * ks[j][0]
            if d != 0 and d % p != 0:
                pair = (ks[i], ks[j], d)
                break
        if pair:
            break
    if pair is None:
        return None
    (a1, b1), (a2, b2), d = pair
    La, ea = logs[(a1, b1)]
    Lb, eb = logs[(a2, b2)]
    L1 = [(b2 * La[k] - b1 * Lb[k]) / d for k in range(G)]  # log E1
    L2 = [(-a2 * La[k] + a1 * Lb[k]) / d for k in range(G)]  # log E2
    worst = 10**9
    for (c1, c2), (Lc, ec) in logs.items():
        if (c1, c2) in ((a1, b1), (a2, b2)):
            continue
        dv = min(int(pari.valuation(Lc[k] - c1 * L1[k] - c2 * L2[k], p)) for k in range(G))
        worst = min(worst, dv)
    nchk = len(logs) - 2
    print(f"    p = {p}: log E1, log E2 from combos {pair[0]}, {pair[1]}; linearity on {nchk} further combos: v_p >= {worst}")
    if nchk < 1 or worst < 30:
        return None
    mv = min(int(pari.valuation(x, p)) for x in L1 + L2)
    assert min(ea, eb) > mv + 20, "insufficient precision"
    Vbar = padic_sat_mod_p([L1, L2], p)
    print(f"    p = {p}: reduction of the saturated span of log J(Q) mod p: {Vbar}")
    return Vbar


def nonvanishing(Vbar, xy, p):
    w = [0] * (G - 1) + [1] if xy == "inf" else [pow(int(xy[0]), i, p) for i in range(G)]
    Mb = pari.matrix(len(Vbar) + 1, G, [x for v in Vbar for x in v] + w) * pari.Mod(1, p)
    return int(pari.matrank(Mb)) == len(Vbar) + 1


done = False
cands = []
for p in PRIMES:
    if p not in data or p == 2:
        continue
    tgt, why = known_keys(p)
    if tgt is None:
        print(f"p = {p}: skipped ({why})")
        continue
    if os.environ.get("GR2T_WDISC") == "1":
        # session 25 (opt-in): Weierstrass discs as in gr1g (GR1G_WDISC) / gr2g (GR2_WDISC). p does not divide disc F, so the
        # roots of F mod p are simple and the factors of F stay coprime mod p; a root x0 that is not the root of a LINEAR
        # Q-factor lifts to a root theta of an irreducible factor of degree >= 2, i.e. to a NON-rational W = (theta, 0) in
        # C(Q_p) with int_inf^W = 0 (2-torsion). If some annihilating omega-bar is nonzero at (x0, 0) (nonvanishing(),
        # required below for every target), Strassmann in the uniformizer y shows that W is the only zero in its disc, so the
        # disc has no rational point; its class is treated as a target. (Rational Weierstrass points are knownW targets.)
        assert discF % p != 0 and p >= 3 and all(pari.polisirreducible(f) for f in FAC)
        lin_roots = [int(pari.lift(pari.Mod(-pari.polcoef(f, 0, "X"), p))) for f in FAC if int(pari.poldegree(f)) == 1]
        for c, Q in data[p].who.items():
            if Q != "inf" and int(Q[1]) % p == 0 and c not in tgt and int(Q[0]) % p not in lin_roots:
                tgt[c] = Q
                print(f"p = {p}: non-rational Weierstrass point ({Q[0]}, 0) mod p in this class: its disc is a target (nonvanishing checked later)")
    print(f"sieve for p = {p} (#J = {data[p].N}, ord B1 = {data[p].n1}, ord B2 = {data[p].n2}, |H_p| = {data[p].n1 * data[p].b0}, "
          f"{int(data[p].table.sum())} points of C(F_p) with AJ in H_p)", flush=True)
    sv = sieve_for(p, tgt)
    if sv is None:
        print(f"    sieve for p = {p}: not conclusive")
        continue
    cands.append((len(sv[1]), p, tgt, sv))
for _, p, tgt, (mod, use) in sorted(cands):
    print(f"Chabauty at p = {p} (sieve modulus {mod}, primes {use})", flush=True)
    Vbar = chabauty2(p)
    if Vbar is None:
        print(f"    p = {p}: Chabauty data not obtained")
        continue
    nz = all(nonvanishing(Vbar, xy, p) for xy in tgt.values())
    print(f"    some annihilating omega-bar is nonvanishing at each of the {len(tgt)} known reductions: {nz}")
    if not nz:
        continue
    if use == [(p, 1)] and data[p].n1 * data[p].b0 == data[p].N:
        print("    no bad class and H_p = J(F_p): every point of C(F_p) is the reduction of a known rational point, so the"
              " Mordell-Weil group is not needed for the disc argument; no saturation needed")
        need = []
    elif use == [(p, 1)] and os.environ.get("GR2T_IDXSAT") == "1":
        # session 25 (opt-in): single-prime sieve with no bad class. The image Im of J(Q) in J(F_p) contains H'_p = H_p +
        # <T-bar>, and Im / H'_p is a quotient of J(Q)/G, so its order divides both m = [J(Q) : G] and [J(F_p) : H'_p],
        # which divides idx = #J(F_p) / |H_p|. m is odd, so if no odd prime factor of idx divides m, then Im = H'_p, and
        # m x = a B1 + b B2 + eps T gives x-bar in eps T-bar + H_p (m odd, T-bar of order <= 2). Every point of C(F_p) with
        # AJ in that coset is the reduction of a known point (no bad class), so saturation is needed only at the odd
        # primes dividing idx (not at the primes dividing |H_p|, which only matter when several primes are combined).
        idx = data[p].N // (data[p].n1 * data[p].b0)
        assert idx * data[p].n1 * data[p].b0 == data[p].N
        need = sorted(set(map(int, pari.factor(idx)[0])) - {2}) if idx > 1 else []
        print(f"    single prime, no bad class: saturation needed only at odd q | [J(F_p) : H_p] = {idx}")
    else:
        # a filter at l with cofactor c only sees c J(F_l): m must be invertible modulo its exponent, so saturation is
        # needed at the primes q | Nneed_l with v_q(Nneed_l) > v_q(c) (conservative: c kills the q-part otherwise)
        need = sorted(set(q for (l, c) in use for q in map(int, pari.factor(data[l].Nneed)[0])
                          if int(pari.valuation(data[l].Nneed, q)) > int(pari.valuation(c, q))) - {2})
    sat = {q: saturated_at(q) for q in need}
    print(f"    odd saturation needed at {need}: {sat}")
    if all(sat[q] is not None for q in need):
        done = True
        break
if done:
    print(f"=> CLASS eps = {EPS}: every rational point of class {EPS} is in {{inf}} + {[(str(x), str(y)) for x, y in known]} + "
          f"Weierstrass {[(str(x), '0') for x in knownW]} (conditional on dim Sel^2 = 3, i.e. rank J(Q) = 2)")
else:
    print(f"=> CLASS eps = {EPS}: NOT decided by this run")
