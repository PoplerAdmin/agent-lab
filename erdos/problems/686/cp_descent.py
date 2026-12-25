#!/usr/bin/env python3
"""2-Selmer rank bound for J(C_p), C_p: w^2 = 4T_p(v) + 5 (Conjecture (U_p)), p an odd prime.

Monic model: X = 4v, Y = 2^((p-1)/2) w, Y^2 = F_p(X) = 2^(p-1) (4 T_p(X/4) + 5), deg 2g+1, g = (p-1)/2.
(p = 5 gives X^5 - 20X^3 + 80X + 80, the model of c5_descent.py.)
disc F_p = +-2^a 3^b p^p (checked below), so S = {2, 3, p}.

Usage: cp_descent.py P [SEED]     (or: cp_descent.py poly F(X) [SEED] for any monic odd-degree F, used by val_cp_descent.py)

Same method as c5_descent.py (Schaefer/Stoll 2-descent for odd degree, x - theta map; L = Q[t]/(F_p)):
  Sel = { delta in O_S^*/squares : N(delta) square, positive at the real places where needed,
          locally in W_q for q in S },
  computed only when the class number of L is odd (then L(S,2) = O_S^*/squares); otherwise it aborts.
  W_q is spanned by images of degree-d divisors, 1 <= d <= g (u irreducible of degree d over Q_q,
  F = v^2 mod u, image (-1)^d u(theta)); it must reach dim J(Q_q)[2] + g [q = 2], else the script aborts.
  W_inf: J(R)/2J(R) has dim (r - 1)/2 (r = number of real roots); spanned by x - theta at real points.
Lower bound: E1 = [g1(X), v = sqrt F(4)], E2 = [g2(X), v = sqrt F(-4)], where F - F(+-4) = (X -+ 4) g_i(X)^2.
  Then D1 = [(4, sqrt F(4)) - inf] = -2 E1 etc. If the images g1(theta), g2(theta), g1 g2(theta) are all non-squares in L,
  E1 and E2 are independent in J(Q)/2J(Q), so rank >= 2 provided J(Q) has no 2-torsion (F irreducible over Q).
Output line '=> ...' gives the rank bounds.
"""
import random, sys
import cypari2

pari = cypari2.Pari()
pari.allocatemem(2 * 10**9)
POLYMODE = sys.argv[1] == "poly"  # validation mode: cp_descent.py poly 'X^3+a*X+b' [SEED] (any monic odd-degree F)
if POLYMODE:
    FX = pari(sys.argv[2])
    random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    P = int(pari.poldegree(FX))
else:
    P = int(sys.argv[1])
    random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    FX = pari(f"2^({P}-1)*(4*subst(polchebyshev({P},1,v),v,X/4)+5)")
G = (P - 1) // 2
FT = pari.subst(FX, "X", "t")
FPOL = str(FT)
print(f"p = {P}, genus {G}, F = {FX}")
assert pari.polisirreducible(FX), "F reducible over Q: J(Q)[2] != 0, not handled"
disc = pari.factor(pari.poldisc(FX))
S = sorted(set(int(q) for q in disc[0] if int(q) > 1) | {2})
print("disc F =", disc, " S =", S)

pari(f"bnf=bnfinit({FPOL},1)")
h = int(pari("bnf.no"))
print("class number", h, "cyc", pari("bnf.cyc"), "signature", pari("bnf.sign"))
if h % 2 == 0:
    raise SystemExit("even class number: L(S,2) needs the class group; not implemented")
cert = int(pari("bnfcertify(bnf)"))
print("bnfcertify:", cert)
assert cert == 1


class LocalP:
    def __init__(self, q, idx):
        pari(f"pr{q}_{idx}=idealprimedec(bnf,{q})[{idx}]")
        self.name = f"{q}_{idx}"
        e = int(pari(f"pr{self.name}.e"))
        self.k = 2 * e + 1 if q == 2 else 1
        pari(f"bid{self.name}=idealstar(bnf,idealpow(bnf,pr{self.name},{self.k}),2)")
        n = int(pari(f"#idealprimedec(bnf,{q})"))
        rows = [f"pr{self.name},1"] + [f"idealprimedec(bnf,{q})[{j}],0" for j in range(1, n + 1) if j != idx]
        pari(f"tau{self.name}=idealappr(bnf,Mat([{';'.join(rows)}]))")
        assert int(pari(f"nfeltval(bnf,tau{self.name},pr{self.name})")) == 1
        cyc = [int(c) for c in pari(f"bid{self.name}.cyc")]
        self.even = [i for i, c in enumerate(cyc) if c % 2 == 0]
        self.dim = 1 + len(self.even)

    def vec(self, elt):
        pari(f"z_=nfalgtobasis(bnf,{elt})")
        v = int(pari(f"nfeltval(bnf,z_,pr{self.name})"))
        pari(f"u_=nfeltmul(bnf,z_,nfeltpow(bnf,tau{self.name},{-v}))")
        lg = [int(c) for c in pari(f"ideallog(bnf,u_,bid{self.name})")]
        return [v % 2] + [lg[i] % 2 for i in self.even]


locs = {q: [LocalP(q, j) for j in range(1, int(pari(f"#idealprimedec(bnf,{q})")) + 1)] for q in S}
R1 = int(pari("bnf.sign")[0])


def vec_q(q, elt):
    out = []
    for L in locs[q]:
        out += L.vec(elt)
    return out


def vec_inf(elt):
    s = pari(f"nfeltsign(bnf,{elt})")
    return [0 if int(x) > 0 else 1 for x in s]


# sanity: squares -> 0, additivity
for _ in range(10):
    a = "+".join(f"({random.randint(-30, 30)})*t^{i}" for i in range(P))
    b = "+".join(f"({random.randint(-30, 30)})*t^{i}" for i in range(P))
    sq = f"lift(Mod(({a})^2,{FPOL}))"
    ab = f"lift(Mod(({a})*({b}),{FPOL}))"
    for q in S:
        assert all(x == 0 for x in vec_q(q, sq))
        assert vec_q(q, ab) == [x ^ y for x, y in zip(vec_q(q, a), vec_q(q, b))]
    assert all(x == 0 for x in vec_inf(sq))
print("sanity: squares -> 0 and additivity OK (10 random pairs)")


def span(vecs):
    basis = []
    for v in vecs:
        x = int("".join(map(str, v)), 2) if v else 0
        for bb in basis:
            x = min(x, x ^ bb)
        if x:
            basis.append(x)
    return basis


def is_sq_Qq(n, q):
    n = pari(n)
    if n == 0:
        return False
    v = int(pari.valuation(n, q))
    if v % 2:
        return False
    u = n / pari(q) ** v
    m = int(pari(f"numerator({u})*denominator({u})"))
    return m % 8 == 1 if q == 2 else int(pari.kronecker(m % q, q)) == 1


def Fval(x):
    return pari.subst(FX, "X", x)


def sample_divisor(q, d):
    """random degree-d Q_q-rational effective divisor image, or None."""
    if d == 1:
        den = q ** (2 * random.randint(0, 3)) if random.random() < 0.5 else 1
        x = pari(random.randint(-10**7, 10**7)) / den
        return f"({x})-t" if is_sq_Qq(Fval(x), q) else None
    co = [random.randint(-q**4, q**4) for _ in range(d)]
    u = pari("X^%d" % d + "".join(f"+({c})*X^{i}" for i, c in enumerate(co)))
    fa = pari.factorpadic(u, q, 40)
    if int(pari.matsize(fa)[0]) != 1 or int(fa[1][0]) != 1:
        return None  # only irreducible u (reducible ones are sums of lower degree)
    r = pari(f"({FX})%({u})")
    res = pari(f"polresultant({u}, Y^2-({r}), X)")
    if int(pari.poldegree(res, "Y")) != 2 * d or pari.poldisc(res) == 0:
        return None
    fr = pari.factorpadic(res, q, 80)
    degs = [int(pari.poldegree(fr[0][i])) for i in range(int(pari.matsize(fr)[0]))]
    # disc(res) != 0 => the d conjugates of r are distinct, so Q_q(r) = E; every root s of res has Q_q(s) > Q_q(s^2) = E,
    # so all factors have degree >= d, and r is a square in E iff res splits into two factors of degree d.
    if max(degs) <= d:
        return f"({(-1)**d})*({pari.subst(u, 'X', 't')})"  # prod (x_i - theta) = (-1)^d u(theta)
    return None


dims_expected, W = {}, {}
degs_used = list(range(1, G + 1))
for q in S:
    nfac = int(pari.matsize(pari.factorpadic(FX, q, 40))[0])
    dims_expected[q] = nfac - 1 + (G if q == 2 else 0)
    vecs, tries = [], 0
    while True:
        tries += 1
        d = random.choice(degs_used)
        e = sample_divisor(q, d)
        if e is not None:
            vecs.append(vec_q(q, e))
        dim = len(span(vecs))
        if dim > dims_expected[q]:
            raise SystemExit(f"q={q}: local image dim {dim} > expected: bug")
        if dim == dims_expected[q] and tries > 300:
            break
        if tries > 40000:
            raise SystemExit(f"q={q}: reached only dim {dim} of {dims_expected[q]} (try higher-degree divisors)")
    W[q] = vecs
    print(f"q={q}: dim L_q*/sq = {sum(L.dim for L in locs[q])}, local image dim {dim} (expected {dims_expected[q]}), {tries} samples")

# real place(s): J(R)/2J(R) image spanned by x - theta for real x with F(x) > 0
rr = sorted(float(z.real()) for z in pari.polroots(FX) if abs(float(z.imag())) < 1e-20)
exp_inf = (len(rr) - 1) // 2
vin = []
cands = [pari(random.randint(-10**6, 10**6)) / 1000 for _ in range(400)]
for lo, hi in zip(rr, rr[1:] + [rr[-1] + 10.0]):  # also sample inside every interval between real roots
    for j in range(1, 40):
        cands.append(pari(round((lo + (hi - lo) * j / 40) * 10**6)) / 10**6)
for x in cands:
    if Fval(x) > 0:
        vin.append(vec_inf(f"({x})-t"))
print(f"real roots {len(rr)}, image at inf dim {len(span(vin))} (expected {exp_inf})")
assert len(span(vin)) == exp_inf


def nullspace_f2(vectors, n):
    rows = [list(v) for v in vectors]
    piv, r = [], 0
    for c in range(n):
        pr = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if pr is None:
            continue
        rows[r], rows[pr] = rows[pr], rows[r]
        for i in range(len(rows)):
            if i != r and rows[i][c]:
                rows[i] = [a ^ b for a, b in zip(rows[i], rows[r])]
        piv.append(c)
        r += 1
    out = []
    for fc in [c for c in range(n) if c not in piv]:
        hh = [0] * n
        hh[fc] = 1
        for i, pc in enumerate(piv):
            hh[pc] = rows[i][fc]
        out.append(hh)
    return out


H = {q: nullspace_f2(W[q], sum(L.dim for L in locs[q])) for q in S}
H["inf"] = nullspace_f2(vin, R1) if vin else [[1 if j == i else 0 for j in range(R1)] for i in range(R1)]


def conditions(elt):
    n = pari(f"norm(Mod({elt},{FPOL}))")
    c = [0 if n > 0 else 1] + [int(pari.valuation(n, q)) % 2 for q in S]
    vi = vec_inf(elt)
    c += [sum(a & b for a, b in zip(hh, vi)) % 2 for hh in H["inf"]]
    for q in S:
        v = vec_q(q, elt)
        c += [sum(a & b for a, b in zip(hh, v)) % 2 for hh in H[q]]
    return c


pari("Sl=[]")
for q in S:
    pari(f"Sl=concat(Sl,idealprimedec(bnf,{q}))")
pari("su=bnfsunit(bnf,Sl)")
gens = ["-1"] + [f"bnf.fu[{i}]" for i in range(1, int(pari("#bnf.fu")) + 1)]
gens += [f"su[1][{i}]" for i in range(1, int(pari("#su[1]")) + 1)]
gens = [str(pari(f"lift(nfbasistoalg(bnf,{g}))")) for g in gens]
M = [conditions(g) for g in gens]
piv, kernel = [], []
for i, row in enumerate(M):
    x, tag = int("".join(map(str, row)), 2), 1 << i
    for (px, pt) in piv:
        if x ^ px < x:
            x, tag = x ^ px, tag ^ pt
    if x:
        piv.append((x, tag))
        piv.sort(reverse=True)
    else:
        kernel.append(tag)
dimsel = len(kernel)
print(f"L(S,2) dim {len(gens)}; dim Sel^2(J(C_{P})/Q) = {dimsel}")


def is_square_L(elt):
    return int(pari.matsize(pari(f"nffactor(bnf, y^2-({elt}))"))[0]) > 1


def in_sel(elt):
    return all(b == 0 for b in conditions(elt))


if POLYMODE:
    print(f"=> poly {FX}: dim Sel^2 = {dimsel}")
    sys.exit(0)
halves = []
for x0 in [4, -4]:
    y0sq = Fval(x0)
    assert pari.issquare(y0sq)
    y0 = int(pari.sqrtint(y0sq))
    fa = pari.factor(FX - y0sq)
    gpol = [fa[0][i] for i in range(int(pari.matsize(fa)[0])) if int(fa[1][i]) == 2]
    assert len(gpol) == 1 and int(pari.poldegree(gpol[0])) == G
    gp_ = gpol[0]
    assert pari(f"(({FX})-{y0}^2)%(({gp_})^2)") == 0
    halves.append(f"({(-1)**G})*({pari.subst(gp_, 'X', 't')})")  # image of [g, v] is (-1)^deg g g(theta)
    print(f"X = {x0}: Y = {y0}, x - theta square in L: {is_square_L(f'{x0}-t')}; half E = [{gp_}, v = {y0}]")
e1, e2 = halves
e12 = f"lift(Mod(({e1})*({e2}),{FPOL}))"
st = {nm: (in_sel(el), is_square_L(el)) for nm, el in [("E1", e1), ("E2", e2), ("E1+E2", e12)]}
for nm, (a, b) in st.items():
    print(f"image of {nm}: in Sel {a}; square in L {b}")
assert all(a for a, b in st.values()), "a rational point's image is not in Sel: bug"
lower = 2 if not any(b for a, b in st.values()) else (1 if not (st['E1'][1] and st['E2'][1]) else 0)
print(f"=> p = {P}: {lower} <= rank J(C_{P})(Q) <= {dimsel}; genus {G}" +
      ("; Chabauty-Coleman applicable (rank < genus)" if dimsel < G else "; rank bound not below genus"))
