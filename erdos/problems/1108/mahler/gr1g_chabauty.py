#!/usr/bin/env python3
"""gr1g (session 23) = gr1 + log_trace (general p-adic log of kernel divisors via traces in Q_p[X]/U, any shape and genus;
cross-checked against the old log formulas whenever both apply) + env GR1G_LMAX (sieve primes l < GR1G_LMAX, default 110),
GR1G_TRACE_ONLY=1 (use only the trace log). Rank-1 Chabauty-Coleman + Mordell-Weil sieve for y^2 = F(X), F monic of odd degree 2g+1, irreducible over Q, any genus g
(generalises L6/g2r1_chabauty.py: t = X^g/y, omega_i = X^i dX/y = -s^(g-2-i) t ds, s = 1/X; annihilator space of dim g-1;
at a disc with reduction Q-bar some annihilating omega-bar is nonvanishing iff w(Q-bar) is not parallel to log K mod p, where
w = (1, x0, ..., x0^(g-1)) at an affine point and w = (0, ..., 0, 1) at inf; sieve primes restricted to ord(B-bar) <= NMAX).
Claim produced: C(Q) = {inf} + (the rational points of naive height <= 1000 found by PARI), conditional on rank J(Q) <= 1
(input: dim Sel^2 = 1 from erdos/problems/686/cp_descent.py poly mode; J(Q)[2] = 0 since F is irreducible).
Steps:
  1. Torsion: J(Q)[2] = 0 (F irreducible) and the odd part of gcd #J(F_l) over small good l must be 1 (else abort).
  2. Base class B: the first known class [P - inf] or [P - inf] + [Q - inf] whose x - theta image is NOT a square in L.
     Then B is not in 2J(Q), so with rank 1: J(Q) = Z G, B = m G with m odd.
  3. Odd saturation: for every odd q dividing #J(F_l) of a sieve prime l, a prime l' with v_q(#J(F_l')) = 1 and
     (#J(F_l')/q) B-bar != 0 (so q does not divide m). Then every rational point Q has [Q - inf] -> k B-bar in all J(F_l)
     with ONE integer k.
  4. Sieve: survivors k (k B-bar in AJ(C(F_l)) for all used l) must satisfy k B-bar = AJ(P-bar) in J(F_p) for a KNOWN point P
     (p = Chabauty prime); AJ is injective, so every rational point reduces mod p to the reduction of a known point.
  5. Chabauty at p (good, odd): annihilator omega from log K, K = ord(B-bar) B (disc at inf / split pair / conjugate pair
     logs); linearity log(cK) = c log K for c = 1..4; the known points must reduce to DISTINCT points mod p, none in a
     Weierstrass disc, and omega-bar must not vanish at any of them (at inf: coefficient of X dX/y; at an affine point x0:
     a0 + a1 x0). Then each such disc holds at most one rational point (Strassmann, p >= 3).
Usage: gr1_chabauty.py 'F(X)' [p1,p2,... [M]]
"""
import math
import sys
from fractions import Fraction
import cypari2

pari = cypari2.Pari()
pari.allocatemem(2 * 10**9)
FQ = pari(sys.argv[1])
DEG = int(pari.poldegree(FQ))
assert DEG % 2 == 1 and DEG >= 5 and pari.pollead(FQ) == 1 and pari.polisirreducible(FQ)
G = (DEG - 1) // 2
NMAX = int(__import__("os").environ.get("GR1G_NMAX", "40000"))  # session 25: env override; orders > 40000 use BSGS
MAXMOD = int(__import__("os").environ.get("GR1G_MAXMOD", str(3 * 10**6)))  # session 25: sieve modulus cap (default as before)
LIFTCAP = int(__import__("os").environ.get("GR1G_LIFTCAP", "0"))  # session 25: cap on len(cand) * (new/mod) per sieve step (0 = none)
X = pari("X")
PRIMES = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [l for l in range(3, 60) if pari.isprime(l)]
M = int(sys.argv[3]) if len(sys.argv) > 3 else 200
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


def goodk_bsgs(J, Bl, n, l):
    """session 25: {k mod n : k*Bl in AJ(C(F_l))} by baby-step giant-step, one discrete log per F_l-point (the brute loop
    over k < n is O(n) Cantor steps; this is O(sqrt(#pts * n))). Identical output to the brute loop (val_goodk_bsgs.py)."""
    divs = [J.ZERO] + [J.reduce(pari(f"Mod(1,{l})*(X-{x})"), pari.Pol(pari(f"Mod({y},{l})"), "X")) for (x, y) in curve_points(l)]
    mb = min(n, int(math.isqrt(len(divs) * n)) + 1)
    baby = {}
    P = J.ZERO
    for j in range(mb):
        baby.setdefault(J.key(P), j)
        P = J.add(P, Bl)
    step = J.neg(P)  # -mb * Bl
    out = set()
    for Q in divs:
        R = Q
        for i in range((n + mb - 1) // mb):
            j = baby.get(J.key(R))
            if j is not None:
                k = i * mb + j
                assert k < n and J.key(J.mul(k, Bl)) == J.key(Q)
                out.add(k)
                break
            R = J.add(R, step)
    return out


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




def is_sq_L(elt):
    return int(pari.matsize(pari(f"nffactor(nfL, y^2 - ({elt}))"))[0]) > 1


pari(f"nfL = nfinit(subst({FQ}, X, t))")
JQ = Jac(FQ)
rp = pari.hyperellratpoints(FQ, 1000)
known = [(pari(P[0]), pari(P[1])) for P in rp]
print("known affine rational points (naive height <= 1000):", [(str(x), str(y)) for x, y in known], "+ inf")
assert all(y != 0 for x, y in known)
cls = [(f"[({x},{y}) - inf]", JQ.reduce(pari.Pol(pari(f"X - ({x})"), "X"), pari.Pol(y, "X"))) for x, y in known]
B = None
cands = cls + [(a[0] + " + " + b[0], JQ.add(a[1], b[1])) for i, a in enumerate(cls) for b in cls[i + 1:]]
for name, Dd in cands:
    if JQ.iszero(Dd):
        continue
    u, v = Dd
    img = pari.subst(u, "X", pari("t")) * (-1) ** int(pari.poldegree(u))
    if not is_sq_L(img):
        B, Bname = Dd, name
        break
assert B is not None, "no known class outside 2J(Q)"
print(f"base class B = {Bname} = {B}: x - theta image not a square in L, so B is not in 2J(Q)")

good_l = [l for l in range(3, 140) if pari.isprime(l) and discF % l != 0]
tors = 0
for l in good_l[:12]:
    tors = math.gcd(tors, nJ(l))
while tors % 2 == 0:
    tors //= 2
print(f"odd part of gcd of #J(F_l), l in {good_l[:12]}: {tors} (J(Q)[2] = 0 since F is irreducible)")
assert tors == 1, "odd torsion not excluded"
SIEVE = [l for l in good_l if l < int(__import__("os").environ.get("GR1G_LMAX", "110"))]
data = {}
for l in SIEVE:
    J = jac_mod(l)
    N = nJ(l)
    Bl = J.reduce(*reduce_mod(B, l))
    n = order(J, Bl, N)
    if n > NMAX:
        continue
    imgs = aj_images(l, J)
    if n > 40000:  # session 25 (only reachable with GR1G_NMAX > 40000)
        goodk = goodk_bsgs(J, Bl, n, l)
    else:
        goodk = set()
        P = J.ZERO
        for k in range(n):
            if J.key(P) in imgs:
                goodk.add(k)
            P = J.add(P, Bl)
    data[l] = (N, n, goodk, J, Bl, imgs)
SIEVE = sorted(data)
print(f"sieve primes (ord B-bar <= {NMAX}): {[(l, data[l][1]) for l in SIEVE]}")
qs = sorted(set(q for l in SIEVE for q in map(int, pari.factor(data[l][0])[0])) - {2})
sat = {}
for q in qs:
    for l in SIEVE:
        N, n, goodk, J, Bl, imgs = data[l]
        if N % q == 0 and (N // q) % q != 0 and not J.iszero(J.mul(N // q, Bl)):
            sat[q] = l
            break


def sat_search(q, lmax=3000):
    """same criterion as above (v_q(#J(F_l)) = 1 and (#J/q) B-bar != 0 => q does not divide m), over good primes beyond the
    sieve range (copied from gr1t_chabauty.py in session 23)"""
    for l in range(max(SIEVE) + 1, lmax):
        if not pari.isprime(l) or discF % l == 0:
            continue
        N = nJ(l)
        if N % q == 0 and (N // q) % q != 0:
            J = jac_mod(l)
            if not J.iszero(J.mul(N // q, J.reduce(*reduce_mod(B, l)))):
                return l
    return None


def known_keys(p):
    """J(F_p)-keys of AJ(P-bar) for the known points P (inf included); None if two known points collide mod p"""
    N, n, goodk, J, Bl, imgs = data[p]
    keys = {J.key(J.ZERO): "inf"}
    for x, y in known:
        if x != 0 and int(pari.valuation(x, p)) < 0:
            return None, "a known affine point reduces to inf"
        xb = int(pari.lift(pari.Mod(x, p)))
        yb = int(pari.lift(pari.Mod(y, p)))
        if yb == 0:
            return None, "a known point reduces to a Weierstrass point"
        kk = J.key(J.reduce(pari(f"Mod(1,{p})*(X-{xb})"), pari.Pol(pari(f"Mod({yb},{p})"), "X")))
        if kk in keys:
            return None, "two known points collide mod p"
        keys[kk] = (xb, yb)
    return keys, "ok"


def sieve_for(p, keys, maxmod=MAXMOD):
    np_ = data[p][1]
    J = data[p][3]
    Bl = data[p][4]
    targets = set()
    P = J.ZERO
    for k in range(np_):
        if J.key(P) in keys:
            targets.add(k)
        P = J.add(P, Bl)
    mod, use = np_, [p]
    cand = sorted(data[p][2])

    def nbad(cs):
        return len(set(k % np_ for k in cs if k % np_ not in targets))
    while True:
        if nbad(cand) == 0:
            return mod, use, cand
        best = None
        for l in SIEVE:
            n = data[l][1]
            if l in use or math.gcd(n, mod) == 1:
                continue
            new = mod * n // math.gcd(mod, n)
            if new > maxmod or (LIFTCAP and len(cand) * (new // mod) > LIFTCAP):
                continue
            lifted = [k + j * mod for k in cand for j in range(new // mod)]
            kept = [k for k in lifted if k % n in data[l][2]]
            score = (nbad(kept), len(kept) / len(lifted), new)
            if best is None or score < best[0]:
                best = (score, new, l, kept)
        if best is None or (best[0][0] >= nbad(cand) and best[0][1] >= 1):
            return None
        mod, use, cand = best[1], use + [best[2]], best[3]
        print(f"      sieve step: + l = {best[2]} (ord {data[best[2]][1]}), modulus {mod}, {len(cand)} survivors, {nbad(cand)} bad classes")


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
FORCE_EXT = __import__("os").environ.get("GR1G_FORCE_EXT", "") == "1"  # test only (val_trace_ext.sh): F_p groups via the Q_q branch with f = 1
ZV = pari('varhigher("zq")')  # series variable for the F_(p^f) branch series (must outrank WQ; parser variables created later do not)
DEBUG = __import__("os").environ.get("GR1G_DEBUG") == "1"
TRACE_ONLY = __import__("os").environ.get("GR1G_TRACE_ONLY") == "1"


DUMP = __import__("os").environ.get("GR1G_DUMP")  # validation only: append (p, c, u, v, trace log) per cK to this file
CMAX = int(__import__("os").environ.get("GR1G_CMAX", "4"))


def chabauty(p, cmax=CMAX):
    np_ = data[p][1]
    K = JQ.mul(np_, B)
    elems = {}
    for c in range(1, max(cmax, 8) + 1):  # session 23: up to 8 multiples, stop after cmax supported ones (or 6 straight failures)
        if len(elems) >= cmax or (c > 6 and not elems):
            break
        Kc = JQ.mul(c, K)
        res, info = (None, "trace only") if TRACE_ONLY else log_inf(Kc, p)
        if res is None and not TRACE_ONLY:
            res, info = log_affine_pair(Kc, p)
        if res is None and int(pari.poldegree(Kc[0])) == 3 and not TRACE_ONLY:
            res, info = log_mixed(Kc, p)
        rt, it = log_trace(Kc, p)
        if res is not None and rt is not None:  # cross-check of the two independent log formulas
            agree = min(int(pari.valuation(res[0][i] - rt[0][i], p)) for i in range(G))
            print(f"    p = {p}: {c}K old log vs trace log agree to v_p >= {agree} (precisions {res[1]:.1f}, {rt[1]:.1f})")
            assert agree >= min(res[1], rt[1]) - 5, "old and trace logs disagree"
        if DUMP and rt is not None:
            with open(DUMP, "a") as fh:
                fh.write(repr((p, c, str(Kc[0]), str(Kc[1]), [str(pari.truncate(x)) for x in rt[0]], float(rt[1]))) + "\n")
        if res is None and rt is not None:
            res, info = rt, it
        if res is not None:
            elems[c] = res
            print(f"    p = {p}: {c}K (K = {np_}B): {info}, precision {res[1]:.1f}, v_p(log) = {[int(pari.valuation(x, p)) for x in res[0]]}")
        else:
            print(f"    p = {p}: {c}K skipped ({info}; trace: {it})")
    if len(elems) < 2:
        return None
    c0 = min(elems)
    L, e0 = elems[c0]
    mv = min(int(pari.valuation(x, p)) for x in L)
    assert e0 > mv + 20, "insufficient precision"
    Lbar = [int(pari.lift(pari.Mod(pari.truncate(x / pari(p) ** mv), p))) for x in L]
    worst = min(min(int(pari.valuation(Lc[i] * c0 - c * L[i], p)) for i in range(G)) for c, (Lc, ec) in elems.items() if c != c0)
    print(f"    p = {p}: log K / p^{mv} mod p = {Lbar} (annihilators: a with a . Lbar = 0); linearity v_p >= {worst}")
    return Lbar if worst >= 30 else None


def parallel(w, Lb, p):
    """w and Lb (Lb != 0 mod p) proportional mod p?"""
    return all((w[i] * Lb[j] - w[j] * Lb[i]) % p == 0 for i in range(G) for j in range(G))


DROP = [pari(x) for x in __import__("os").environ.get("GR1G_DROP_X", "").split(",") if x]
WDISC = __import__("os").environ.get("GR1G_WDISC") == "1"  # session 25: Weierstrass-disc exclusion (see main loop)
if DROP:  # NEGATIVE CONTROL ONLY: hide the known points with these x from the targets (B is unchanged); must NOT decide
    print(f"NEGATIVE CONTROL: hiding known points with x in {[str(x) for x in DROP]}")
    known = [(x, y) for x, y in known if x not in DROP]
done = False
for p in PRIMES:
    if p not in data or p == 2:
        continue
    keys, why = known_keys(p)
    if keys is None:
        print(f"p = {p}: skipped ({why})")
        continue
    print(f"trying p = {p} (#J = {data[p][0]}, ord B = {data[p][1]})")
    Lbar = chabauty(p)
    if Lbar is None:
        print(f"    p = {p}: Chabauty data not obtained")
        continue
    nz = all(not parallel([pow(xy[0], i, p) for i in range(G)] if xy != "inf" else [0] * (G - 1) + [1], Lbar, p)
             for xy in keys.values())
    print(f"    omega-bar nonvanishing at all {len(keys)} known reductions: {nz}")
    if not nz:
        continue
    if WDISC:
        # session 25 (opt-in GR1G_WDISC=1): Weierstrass discs. p does not divide disc F, so every root x0 of F mod p is
        # simple and lifts (Hensel) to W = (theta, 0) in C(Q_p); [W - inf] is 2-torsion, so int_inf^W omega = 0. In the
        # y-uniformizer, x - theta is a power series in y^2 over Z_p, and an annihilating omega_ann = (b0 + b1 y^2 + ...) dy
        # has b0 = 2 a.w(theta) / F'(theta), a unit iff w(x0) is not parallel to Lbar (same test as above). Then
        # lambda(p t) = p b0 t + sum_{j >= 1} b_j p^(2j+1) t^(2j+1) / (2j+1) with v_p(p^(2j+1)/(2j+1)) >= 2 (p >= 3), so
        # by Strassmann the disc contains exactly one zero, namely W, which is not rational (F is irreducible). Such a
        # disc contains no rational point, so its J(F_p)-class may be treated like a target class in the sieve.
        assert p >= 3 and discF % p != 0 and pari.polisirreducible(FQ)
        J = data[p][3]
        wk = dict(keys)
        for x0 in range(p):
            if int(pari.lift(pari.subst(FQ * pari.Mod(1, p), "X", x0))) == 0:
                w0 = [pow(x0, i, p) for i in range(G)]
                if not parallel(w0, Lbar, p):
                    wk[J.key(J.reduce(pari(f"Mod(1,{p})*(X-{x0})"), pari.Pol(pari(f"Mod(0,{p})"), "X")))] = ("W", x0)
                    print(f"    Weierstrass disc x = {x0} mod {p}: omega-bar nonvanishing, only zero is the non-rational W -> no rational point")
                else:
                    print(f"    Weierstrass disc x = {x0} mod {p}: omega-bar vanishes, disc NOT excluded")
        sv = sieve_for(p, wk)
    else:
        sv = sieve_for(p, keys)
    if sv is None:
        print(f"    sieve for p = {p}: not conclusive")
        continue
    mod, use, cand = sv
    need = sorted(set(q for l in use for q in map(int, pari.factor(data[l][0])[0])) - {2})
    print(f"    sieve: modulus {mod}, primes {use}, {len(cand)} survivors; odd saturation needed at {need}: "
          f"{[(q, sat.get(q)) for q in need]}")
    for q in need:
        if q not in sat:
            w = sat_search(q)
            if w is not None:
                sat[q] = w
                print(f"    saturation at q = {q}: witness l = {w} (extended search)")
    if all(q in sat for q in need):
        done = True
        break
if done:
    print(f"=> C(Q) = {{inf}} + {[(str(x), str(y)) for x, y in known]} (conditional on rank J(Q) <= 1)")
else:
    print("=> NOT decided by this run")
