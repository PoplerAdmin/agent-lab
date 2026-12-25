#!/usr/bin/env python3
"""r = 10 (and every r divisible by 10) for #686 k = 4: Chabauty-Coleman + Mordell-Weil sieve on a genus-2 quotient.

Branch r = 2q: 4T_{2q}(s)+5 = 8T_q(s)^2 + 1 (Chebyshev T_2 o T_q). For q = 5, T_5(s) = s g(s^2), g(t) = 16t^2 - 20t + 5, so
w^2 = 8T_5(s)^2 + 1 is a genus-4 curve with the involution s -> -s. Its quotient by (s, w) -> (-s, -w) is
    C_b: z^2 = t (8 t g(t)^2 + 1),   t = s^2, z = s w            (genus 2, sextic, no rational point at infinity)
and with u = 1/t, y = z/t^3 = w/s^5 (s != 0):
    C_b: y^2 = F(u) = u^5 + 8 h(u)^2,   h(u) = u^2 g(1/u) = 5u^2 - 20u + 16     (monic quintic, F irreducible).
(The other quotient, by (s, w) -> (-s, w), is W^2 = 8t g(t)^2 + 1 = the session-19 r = 10 curve, rank 2 = genus.)
Known rational points: inf (t = 0, s = 0) and (1, +-3) (t = 1, s = +-1).
Claim: C_b(Q) = {inf, (1, 3), (1, -3)}. Hence 8T_5(s)^2 + 1 is a rational square only for s in {0, 1, -1}, and since
4T_{10j}(s)+5 = 8 T_5(T_j(s))^2 + 1 with T_j(s) >= s >= 5, NO k = 4 Pell branch r divisible by 10 carries a solution.

Inputs:
  (R) rank J(Q) <= 1: cp_descent.py poly 'X^5+8*(5*X^2-20*X+16)^2' gives dim Sel^2 = 1, and J(Q)[2] = 0 since F is
      irreducible.  [CLAIMED, same code as for C7]
Steps (all group-law computations exact, over Q or F_l):
  1. Torsion: #J(F_7) = 60 and #J(F_11) = 131 are coprime, and J(Q)_tors injects into J(F_l) for odd primes of good
     reduction, so J(Q)_tors = 0. D = [(1,3) - inf] != 0 has infinite order, so with (R): J(Q) = Z G, D = m G.
  2. Saturation: for every prime q dividing some #J(F_l) used in the sieve, find a prime l' with v_q(#J(F_l')) = 1 and
     (#J(F_l')/q) D-bar != 0, i.e. D-bar not in q J(F_l'); then q does not divide m. Hence m is prime to all the group
     orders used, and the image of J(Q) in each J(F_l) is <D-bar>, with [Q - inf] -> k D-bar for ONE integer k (k = j m',
     m m' = 1 mod lcm of the orders).
  3. Mordell-Weil sieve: k mod N must satisfy k D-bar in AJ(C(F_l)) for every sieve prime l with ord(D-bar) | N.
     Survivors must be k = 0, +-1 mod n_p (n_p = ord of D-bar in J(F_p), p the Chabauty prime), i.e. every rational
     point reduces mod p to the reduction of a known point (AJ: C(F_p) -> J(F_p) is injective, genus >= 1).
  4. Chabauty-Coleman at p: K = n_p D is in the kernel of reduction; log(cK) is computed from the points of its Mumford
     divisor when all of them lie in the residue disc of inf (t = u^2/y, s = 1/u = t^2 G(s), omega_i = u^i du/y =
     -s^(-i) t ds; power sums of t over the points via Newton identities, as in c7_chabauty.py). The annihilator
     omega = a0 w0 + a1 w1 with a = (L1, -L0), L = log K. Linearity log(cK) = c log K is checked.
     omega-bar must be nonvanishing at the reductions of the known points: at inf (local parameter t, omega =
     (-2 a1 + O(t)) dt) iff a1 != 0 mod p; at (1, +-3) iff a0 + a1 != 0 mod p. Then by Strassmann each of these discs
     holds at most one rational point (argument written out in c7_chabauty.py, step 4; needs p >= 3).
  Together: C_b(Q) = {inf, (1, +-3)}.
Usage: cb_chabauty.py [M [p1,p2,...]]   (M series terms, default 200; the Chabauty prime is the first listed p that
       works, default list 7,19,31; e.g. 'cb_chabauty.py 200 19' redoes the argument at p = 19 as a cross-check)
"""
import math
import sys
from fractions import Fraction
import cypari2

pari = cypari2.Pari()
pari.allocatemem(2 * 10**9)
FQ = pari("X^5+8*(5*X^2-20*X+16)^2")
G = 2
X = pari("X")
assert pari.polisirreducible(FQ)
# identity checks for the quotient map
chk = pari("s^2*(8*polchebyshev(5,1,s)^2+1) - subst(t*(8*t*(16*t^2-20*t+5)^2+1), t, s^2)")
assert chk == 0, "quotient identity"
chk2 = pari("u^6*subst(t*(8*t*(16*t^2-20*t+5)^2+1), t, 1/u) - subst(X^5+8*(5*X^2-20*X+16)^2, X, u)")
assert pari.simplify(chk2) == 0, "u-model identity"
chk3 = pari("4*polchebyshev(10,1,s)+5 - (8*polchebyshev(5,1,s)^2+1)")
assert chk3 == 0
print(f"F = {FQ}; disc = {pari.factor(pari.poldisc(FQ))}; identities z^2 = t(8tg^2+1) <-> y^2 = F(u) and 4T_10+5 = 8T_5^2+1 OK")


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


JQ = Jac(FQ)
D = (pari.Pol(pari("X-1"), "X"), pari.Pol(pari(3), "X"))
assert pari.subst(FQ, "X", 1) == 9
# E: u^5 - h(u)^2 = (u-1)(u^2-12u+16)^2, so div(y - 3h(u)) = (1,3) + 2(P1+P2) - 5 inf, i.e. D = -2E
assert pari("X^5 - (5*X^2-20*X+16)^2 - (X-1)*(X^2-12*X+16)^2") == 0
E = (pari("X^2-12*X+16"), pari("120*X-192"))
assert PX((E[1] ** 2 - FQ) % E[0]) == 0 and pari("(3*(5*X^2-20*X+16) - (120*X-192)) % (X^2-12*X+16)") == 0
assert JQ.iszero(JQ.add(D, JQ.mul(2, E)))
print("E = [u^2 - 12u + 16, 120u - 192] (points over Q(sqrt 5)); D + 2E = 0 exactly")
pari(f"nfL = nfinit(subst({FQ}, X, t))")
sqD = int(pari.matsize(pari("nffactor(nfL, y^2 - (1 - t))"))[0]) > 1
sqE = int(pari.matsize(pari("nffactor(nfL, y^2 - (t^2 - 12*t + 16))"))[0]) > 1
print(f"x-theta images: D -> 1 - theta, square in L: {sqD}; E -> U(theta) = theta^2 - 12 theta + 16, square in L: {sqE}")
assert sqD and not sqE
print("=> E is not in 2J(Q) (x - theta is injective on J(Q)/2J(Q), odd degree), so with (R): rank J(Q) = 1 exactly,")
print("   and E = m G with m odd")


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


# ---- step 1: torsion ----
n7, n11 = nJ(7), nJ(11)
print(f"#J(F_7) = {n7}, #J(F_11) = {n11}, gcd = {math.gcd(n7, n11)}")
assert math.gcd(n7, n11) == 1
print("=> J(Q)_tors = 0, so J(Q) = Z G with E = m G (m odd); known points: [inf - inf] = 0, [(1,3) - inf] = D = -2E,"
      " [(1,-3) - inf] = 2E")

M = int(sys.argv[1]) if len(sys.argv) > 1 else 200
SIEVE = [l for l in range(7, 110) if pari.isprime(l)]
data = {}
for l in SIEVE:
    J = jac_mod(l)
    N = nJ(l)
    El = J.reduce(*reduce_mod(E, l))
    n = order(J, El, N)
    imgs = aj_images(l, J)
    good = set()
    P = J.ZERO
    for k in range(n):
        if J.key(P) in imgs:
            good.add(k)
        P = J.add(P, El)
    assert J.iszero(P)
    assert {0, 2 % n, (-2) % n} <= good, "known points not allowed: bug"
    data[l] = (N, n, good, J, El)
print(f"sieve data for {len(SIEVE)} primes 7 <= l < 110 (orders of E-bar and allowed multiples)")
for l in SIEVE[:12]:
    N, n, good, J, El = data[l]
    print(f"  l = {l}: #J = {N} = {pari.factor(N)}, ord E = {n}, allowed k mod {n}: {len(good)}"
          + (f" {sorted(good)}" if len(good) <= 12 else ""))

# ---- step 2: odd saturation witnesses ----
qs = sorted(set(q for l in SIEVE for q in map(int, pari.factor(data[l][0])[0])) - {2})
sat = {}
for q in qs:
    for l in SIEVE:
        N, n, good, J, El = data[l]
        if N % q == 0 and (N // q) % q != 0 and not J.iszero(J.mul(N // q, El)):
            sat[q] = l
            break


def sieve_for(p, maxmod=3 * 10**6):
    """incremental MW sieve; returns (mod, used primes) once every survivor k has k = 0, +-2 mod n_p"""
    np_ = data[p][1]
    targets = {0, 2 % np_, (-2) % np_}
    mod, use = np_, [p]
    cand = [k for k in range(np_) if k in data[p][2]]
    pool = sorted((l for l in SIEVE if l != p), key=lambda l: data[l][1])

    def nbad(cs):
        return len(set(k % np_ for k in cs if k % np_ not in targets))
    while True:
        if nbad(cand) == 0:
            return mod, use, cand
        best = None
        for l in pool:
            n = data[l][1]
            if l in use or math.gcd(n, mod) == 1:  # coprime orders carry no information about k mod n_p
                continue
            new = mod * n // math.gcd(mod, n)
            if new > maxmod:
                continue
            lifted = [k + j * mod for k in cand for j in range(new // mod)]
            kept = [k for k in lifted if k % n in data[l][2]]
            score = (nbad(kept), len(kept) / len(lifted), new)
            if best is None or score < best[0]:
                best = (score, new, l, kept)
        if best is None or (best[0][0] >= nbad(cand) and best[0][1] >= 1):
            return None
        mod, use, cand = best[1], use + [best[2]], best[3]
        print(f"      sieve step: + l = {best[2]} (ord {data[best[2]][1]}), modulus {mod}, {len(cand)} survivors, "
              f"{nbad(cand)} bad classes mod n_p")
    return None


# ---- step 4 machinery: logs in the disc at inf ----
coef = [int(pari.polcoef(FQ, 5 - i, "X")) for i in range(6)]
pari("Gs = " + " + ".join(f"({coef[i]})*S^{i}" for i in range(6)))
pari(f"ss = t^2 + O(t^{M + 4}); for(k = 1, {M}, ss = t^2 * subst(Gs, S, ss))")
pari(f"ss2 = t^2 * subst(Gs, S, ss) + O(t^{M + 4}); if(valuation(ss2 - ss, t) < {M + 4}, error(\"s(t) not converged\"))")
Phis = [pari(f"intformal(-ss^(-{i}) * t * deriv(ss, t), t)") for i in range(G)]
MM = M - 4
cPhi = [[pari.polcoef(Phis[i], m, "t") for m in range(MM + 1)] for i in range(G)]
print(f"Phi_0 = {pari.truncate(Phis[0] + pari('O(t^6)'))} + ..., Phi_1 = {pari.truncate(Phis[1] + pari('O(t^4)'))} + ...")
PP = 120


def log_inf(Dd, p):
    u, v = Dd
    d = int(pari.poldegree(u))
    if d == 0:
        return None, "zero"
    rootv = [Fraction(str(x)) for x in pari.newtonpoly(u, p)]
    if not all(r < 0 for r in rootv):
        return None, f"x-valuations {[str(r) for r in rootv]}"
    tau = pari.Mod(X ** 2 * pari.lift(pari.Mod(v, u) ** -1), u)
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
        return None, "deg u != 2"
    fac = pari.factorpadic(u, p, PP)
    if int(pari.matsize(fac)[0]) != 2 or any(int(pari.poldegree(fac[0][j])) != 1 for j in range(2)):
        return log_conj_pair(Dd, p)
    pts_ = []
    for j in range(2):
        fj = fac[0][j]
        x = -pari.polcoef(fj, 0) / pari.polcoef(fj, 1)
        if int(pari.valuation(x, p)) < 0:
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
    key = (p, x0)
    if key not in _affser:
        F0 = int(pari.subst(FQ, "X", x0))
        sq = pari(f"sqrt(subst({FQ}, X, {x0} + z) / {F0} + O(z^{MM + 2}))")
        _affser[key] = ([[pari(f"polcoef(intformal(({x0} + z)^{i} / ({sq}), z), {m}, z)") for m in range(MM + 1)]
                         for i in range(G)], sq)
    return _affser[key]


def log_conj_pair(Dd, p):
    """D = [P1 + P2 - 2 inf] with u irreducible over Q_p, u = (X - x0)^2 mod p, F(x0) a non-square unit mod p:
    P1, P2 are conjugate over the unramified quadratic extension, P2-bar = iota P1-bar (a point over F_{p^2} above
    x0 in F_p). log D = int_{iota P2}^{P1} omega = (R(z1) - R(z2)) / Y0 on the branch Y = Y0 sqrt(F(x0+z)/F(x0)) through
    P1 (both P1 and iota P2 lie on it). With z1 - z2 = w, w^2 = Delta = disc u(x0 + z), and S_m = (z1^m - z2^m)/w
    (S_0 = 0, S_1 = 1, S_m = -b S_(m-1) - c S_(m-2)): R_i(z1) - R_i(z2) = w sum_m c_im S_m. Arithmetic in
    Q_p[w]/(w^2 - Delta); the result must lie in Q_p (checked)."""
    u, v = Dd
    ub = [int(pari.lift(pari.Mod(pari.polcoef(u, i, "X"), p))) for i in range(3)]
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


def chabauty(p, cmax=4):
    np_ = data[p][1]
    K = JQ.mul(np_, E)
    elems = {}
    for c in range(1, cmax + 1):
        Kc = JQ.mul(c, K)
        res, info = log_inf(Kc, p)
        if res is None:
            res, info = log_affine_pair(Kc, p)
        if res is not None:
            elems[c] = res
            print(f"    p = {p}: {c}K (K = {np_}E): {info}, precision {res[1]:.1f}, v_p(log) = {[int(pari.valuation(x, p)) for x in res[0]]}")
        else:
            print(f"    p = {p}: {c}K skipped ({info})")
    if len(elems) < 2:
        print(f"    p = {p}: fewer than 2 usable multiples; skipped")
        return None
    c0 = min(elems)
    L, e0 = elems[c0]
    a = [L[1], -L[0]]
    mv = min(int(pari.valuation(x, p)) for x in a)
    assert e0 > mv + 20, "insufficient precision"
    abar = [int(pari.lift(pari.Mod(pari.truncate(x / pari(p) ** mv), p))) for x in a]
    worst = min(min(int(pari.valuation(Lc[i] * c0 - c * L[i], p)) for i in range(G)) for c, (Lc, ec) in elems.items() if c != c0)
    nz_inf, nz_1 = abar[1] % p != 0, (abar[0] + abar[1]) % p != 0
    print(f"    p = {p}: omega-bar = ({abar[0]} + {abar[1]} u) du/y; linearity v_p >= {worst} over {len(elems) - 1} further "
          f"multiples; nonvanishing at inf: {nz_inf}, at (1, +-3): {nz_1}")
    return worst >= 30 and nz_inf and nz_1


done = False
PRIMES = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [7, 19, 31]
for p in PRIMES:
    print(f"trying Chabauty prime p = {p} (#J(F_p) = {data[p][0]}, ord E-bar = {data[p][1]})")
    ok = chabauty(p)
    if not ok:
        continue
    sv = sieve_for(p)
    if sv is None:
        print(f"    sieve for p = {p}: not conclusive")
        continue
    mod, use, cand = sv
    need = sorted(set(q for l in use for q in map(int, pari.factor(data[l][0])[0])) - {2})
    print(f"    sieve: modulus {mod} = {pari.factor(mod)}, primes {use}; {len(cand)} survivors, all = 0, +-2 mod n_p = {data[p][1]}")
    print(f"    odd saturation needed at {need}; witnesses q -> l: {[(q, sat.get(q)) for q in need]}")
    if all(q in sat for q in need):
        done = True
        break
rp = pari.hyperellratpoints(FQ, 3000)
print("hyperellratpoints(F, 3000):", rp)
if done:
    print(f"=> every rational point reduces mod {p} to inf or (1, +-3), and each of these discs holds exactly one rational point:")
    print("=> C_b(Q) = {inf, (1, 3), (1, -3)} (conditional on rank J(C_b)(Q) <= 1, cp_descent.py)")
    print("=> 8T_5(s)^2 + 1 is a rational square only for s in {0, 1, -1}; every k = 4 branch r divisible by 10 is empty")
else:
    print("=> NOT decided by this run")
