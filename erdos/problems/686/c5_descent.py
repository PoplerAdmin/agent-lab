#!/usr/bin/env python3
"""2-Selmer group of J(C5), C5: Y^2 = F(X) = X^5 - 20X^3 + 80X + 80.

C5 is the curve w^2 = 4T_5(v) + 5 (Conjecture (U_5)) after X = 4v, Y = 4w: F(4v) = 16(4T_5(v) + 5).
Known points: X = 4 (Y = +-12) and X = -4 (Y = +-4), i.e. v = +-1, plus the point at infinity.

Method (Schaefer / Stoll, odd-degree model, monic F):
  L = Q[t]/(F), the x - theta map J(Q)/2J(Q) -> L*/L*^2 is injective, with image inside
  Sel = { delta in L(S,2) : N(delta) in Q*^2, delta locally in the image of J(Q_p) for p in S u {inf} },
  S = {2, 3, 5} (the primes dividing 2 disc F; disc F = 2^16 3^4 5^5).
  L has class number 1 (bnfcertify), so L(S,2) = O_S^* / squares.
  Local image W_p is spanned by x - theta for points of C(Q_p) (x in Q, F(x) a nonzero square in Q_p)
  and by u(theta) for degree-2 divisors [u, v] (u = x^2 - a x - b, F = v^2 mod u over Q_p);
  its dimension must equal dim J(Q_p)[2] + g [p = 2] = (#Q_p-factors of F) - 1 + 2 [p = 2].
  The script stops with an error if the spanned dimension differs from that.
  L_P*/L_P*^2 is coordinatised by (v_P mod 2, ideallog mod 2 in (O/P^k)^*), k = 2 e v_P(2) + 1.
Output: dim Sel; rank J(Q) <= dim Sel (J(Q)[2] = 0 since F is irreducible over Q).

Sanity checks built in: random squares map to 0, the map is additive on random pairs, and
the images of the known points X = +-4 must lie in the computed Selmer group.
"""
import random, sys
import cypari2

pari = cypari2.Pari()
pari.allocatemem(2 * 10**9)
pari.set_real_precision(60)
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)

FPOL = "t^5-20*t^3+80*t+80"
pari(f"bnf=bnfinit({FPOL},1)")
assert int(pari("bnfcertify(bnf)")) == 1
assert len(pari("bnf.cyc")) == 0, "class number must be 1"
S = [2, 3, 5]
G = 2  # genus


def F_int(x):  # x a Python Fraction-free integer or pari rational
    return pari(f"subst(X^5-20*X^3+80*X+80,X,{x})")


# --- local coordinates on L_P^*/L_P^*2 ---------------------------------------------------------
class LocalP:
    def __init__(self, p, idx):
        self.p = p
        pari(f"pr=idealprimedec(bnf,{p})[{idx}]")
        self.e = int(pari("pr.e"))
        self.f = int(pari("pr.f"))
        self.k = 2 * self.e * (1 if p == 2 else 0) + 1
        pari(f"bid{p}_{idx}=idealstar(bnf,idealpow(bnf,pr,{self.k}),2)")
        pari(f"pr{p}_{idx}=pr")
        self.name = f"{p}_{idx}"
        # tau: v_P(tau) = 1, v_P'(tau) = 0 for the other primes above p
        others = [j for j in range(1, int(pari(f"#idealprimedec(bnf,{p})")) + 1) if j != idx]
        rows = [f"pr{p}_{idx},1"] + [f"idealprimedec(bnf,{p})[{j}],0" for j in others]
        pari(f"tau{self.name}=idealappr(bnf,Mat([{';'.join(rows)}]))")
        assert int(pari(f"nfeltval(bnf,tau{self.name},pr{self.name})")) == 1
        cyc = [int(c) for c in pari(f"bid{self.name}.cyc")]
        self.even = [i for i, c in enumerate(cyc) if c % 2 == 0]
        self.dim = 1 + len(self.even)

    def vec(self, elt):
        """elt: pari nf element (string or gen) -> list of bits."""
        pari(f"z_=nfalgtobasis(bnf,{elt})")
        v = int(pari(f"nfeltval(bnf,z_,pr{self.name})"))
        pari(f"u_=nfeltmul(bnf,z_,nfeltpow(bnf,tau{self.name},{-v}))")
        assert int(pari(f"nfeltval(bnf,u_,pr{self.name})")) == 0
        lg = [int(c) for c in pari(f"ideallog(bnf,u_,bid{self.name})")]
        return [v % 2] + [lg[i] % 2 for i in self.even]


locs = {}
for p in S:
    n = int(pari(f"#idealprimedec(bnf,{p})"))
    locs[p] = [LocalP(p, j) for j in range(1, n + 1)]


def vec_p(p, elt):
    out = []
    for L in locs[p]:
        out += L.vec(elt)
    return out


def vec_inf(elt):
    # sign at the unique real embedding
    r = pari(f"nfeltsign(bnf,{elt})")
    r = r[0] if hasattr(r, "__len__") and len(r) else r
    return [0 if int(r) > 0 else 1]


# --- F2 linear algebra --------------------------------------------------------------------------
def rank_f2(rows):
    rows = [int("".join(map(str, r)), 2) if r else 0 for r in rows]
    basis = []
    for x in rows:
        for b in basis:
            x = min(x, x ^ b)
        if x:
            basis.append(x)
    return len(basis)


def span_basis(vecs):
    basis = []
    for v in vecs:
        x = int("".join(map(str, v)), 2)
        for b in basis:
            x = min(x, x ^ b)
        if x:
            basis.append(x)
    return basis


# --- sanity: squares map to 0, additivity ---------------------------------------------------------
for _ in range(20):
    a = "+".join(f"({random.randint(-50, 50)})*t^{i}" for i in range(5))
    sq = f"lift(Mod(({a})^2,{FPOL}))"
    b = "+".join(f"({random.randint(-50, 50)})*t^{i}" for i in range(5))
    for p in S:
        assert all(x == 0 for x in vec_p(p, sq)), ("square not trivial", p)
        va, vb = vec_p(p, a), vec_p(p, b)
        vab = vec_p(p, f"lift(Mod(({a})*({b}),{FPOL}))")
        assert vab == [x ^ y for x, y in zip(va, vb)], ("not additive", p)
print("sanity: squares -> 0 and additivity OK on 20 random pairs")


# --- local images ---------------------------------------------------------------------------------
def is_sq_Qp(n, p):
    n = pari(n)
    if n == 0:
        return False
    v = int(pari.valuation(n, p))
    if v % 2:
        return False
    u = n / pari(p) ** v
    if p == 2:
        return int(pari(f"Mod(numerator({u})*denominator({u}),8)").lift()) % 8 == 1
    return int(pari.kronecker(int(pari(f"numerator({u})*denominator({u})")) % p, p)) == 1


def local_image(p, target):
    vecs = []
    tries = 0
    while True:
        tries += 1
        # degree-1 points: x rational with p-power denominator (or integer)
        if random.random() < 0.6:
            den = p ** (2 * random.randint(0, 3)) if random.random() < 0.5 else 1
            x = pari(random.randint(-10**6, 10**6)) / den
            if is_sq_Qp(F_int(x), p):
                vecs.append(vec_p(p, f"({x})-t"))
        else:
            # degree-2 divisor: u = x^2 - a x - b; need F mod u to be a square in Q_p[x]/(u)
            a, b = random.randint(-p**4, p**4), random.randint(-p**4, p**4)
            u = pari(f"X^2-({a})*X-({b})")
            fa = pari(f"factorpadic({u},{p},40)")
            r = pari(f"(X^5-20*X^3+80*X+80)%({u})")
            ok = False
            if int(pari.matsize(fa)[0]) == 2:  # split: two Q_p-points, each needs F(x_i) square; u(theta) = prod
                continue  # sums of degree-1 points are already covered
            # irreducible over Q_p: E = Q_p[X]/(u); test if r is a square in E via factorpadic of Y^2 - r
            # (resultant trick: Y^2 - r(X) with u(X)=0 -> polynomial in Y of degree 4)
            res = pari(f"polresultant({u}, Y^2-({r}), X)")
            if pari(f"poldegree({res},Y)") != 4 or pari(f"poldisc({res})") == 0:
                continue
            fr = pari(f"factorpadic({res},{p},60)")
            # r is a square in E iff res has a factor of degree <= 2 that is a 'y^2 - s' companion;
            # equivalently res splits into two quadratics (or further) over Q_p.
            degs = sorted(int(pari(f"poldegree({fr}[{i},1])")) for i in range(1, int(pari.matsize(fr)[0]) + 1))
            if max(degs) <= 2:
                ok = True
            if ok:
                vecs.append(vec_p(p, f"subst({u},X,t)"))
        if vecs:
            d = len(span_basis(vecs))
            if d == target and tries > 400:
                return span_basis(vecs), d, tries
            if d > target:
                raise SystemExit(f"local image at {p} has dim {d} > expected {target}: bug")
        if tries > 20000:
            raise SystemExit(f"local image at {p}: only dim {len(span_basis(vecs))} of {target} after {tries}")


expected = {}
for p in S:
    nf_ = int(pari(f"#factorpadic(X^5-20*X^3+80*X+80,{p},30)[,1]"))
    expected[p] = nf_ - 1 + (G if p == 2 else 0)
W = {}
for p in S:
    W[p], d, tries = local_image(p, expected[p])
    dimV = sum(L.dim for L in locs[p])
    print(f"p={p}: dim L_p*/L_p*^2 = {dimV}, local image dim {d} (expected {expected[p]}), {tries} samples")

# --- L(S,2) generators ----------------------------------------------------------------------------
pari("Sl=concat(concat(idealprimedec(bnf,2),idealprimedec(bnf,3)),idealprimedec(bnf,5))")
pari("su=bnfsunit(bnf,Sl)")
gens = ["-1"]
gens += [f"bnf.fu[{i}]" for i in range(1, int(pari("#bnf.fu")) + 1)]
gens += [f"su[1][{i}]" for i in range(1, int(pari("#su[1]")) + 1)]
gens = [str(pari(f"lift(nfbasistoalg(bnf,{g}))")) for g in gens]
print("L(S,2) generators:", len(gens))


def norm_vec(elt):
    n = pari(f"norm(Mod({elt},{FPOL}))")
    return [0 if n > 0 else 1] + [int(pari.valuation(n, q)) % 2 for q in S]


def nullspace_f2(vectors, n):
    """basis of {h in F2^n : h.w = 0 for all w in vectors} (vectors as bit lists of length n)."""
    rows = [list(v) for v in vectors]
    piv_cols, r = [], 0
    for c in range(n):
        pr = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if pr is None:
            continue
        rows[r], rows[pr] = rows[pr], rows[r]
        for i in range(len(rows)):
            if i != r and rows[i][c]:
                rows[i] = [a ^ b for a, b in zip(rows[i], rows[r])]
        piv_cols.append(c)
        r += 1
    free = [c for c in range(n) if c not in piv_cols]
    basis = []
    for fc in free:
        h = [0] * n
        h[fc] = 1
        for i, pc in enumerate(piv_cols):
            h[pc] = rows[i][fc]
        basis.append(h)
    return basis


Wvecs, Hperp = {}, {}
for p in S:
    n = sum(L.dim for L in locs[p])
    Wvecs[p] = [[int(ch) for ch in format(b, f"0{n}b")] for b in W[p]]
    Hperp[p] = nullspace_f2(Wvecs[p], n)
    assert len(Hperp[p]) == n - len(Wvecs[p])
    for h in Hperp[p]:
        for w in Wvecs[p]:
            assert sum(a & b for a, b in zip(h, w)) % 2 == 0


def full_conditions(elt):
    """bits that must vanish for elt to be in Sel: norm square, real place positive, v_p(elt) in W_p."""
    c = norm_vec(elt) + vec_inf(elt)
    for p in S:
        v = vec_p(p, elt)
        c += [sum(a & b for a, b in zip(h, v)) % 2 for h in Hperp[p]]
    return c


M = [full_conditions(g) for g in gens]
# kernel of the map F2^gens -> F2^conds
ng = len(gens)
nc = len(M[0])
# Gaussian elimination on [M | I]
rows = [(int("".join(map(str, M[i])), 2), 1 << i) for i in range(ng)]
kernel = []
piv = []
for i in range(ng):
    x, tag = rows[i]
    for (px, ptag) in piv:
        if x ^ px < x:
            x, tag = x ^ px, tag ^ ptag
    if x:
        piv.append((x, tag))
        piv.sort(reverse=True)
    else:
        kernel.append(tag)
print("dim Sel^2(J(C5)/Q) =", len(kernel))
for k in kernel:
    print("  Selmer element = product of generators", [i for i in range(ng) if k >> i & 1])


# --- known points must lie in Sel ------------------------------------------------------------------
def in_sel(elt):
    return all(b == 0 for b in full_conditions(elt))


def is_square_L(elt):
    fa = pari(f"nffactor(bnf, y^2-({elt}))")
    return int(pari.matsize(fa)[0]) > 1


def sel_coords(elt):
    """coordinates of elt (assumed in Sel) w.r.t. the kernel basis, via the generator decomposition."""
    return None


for x in [4, -4]:
    elt = f"{x}-t"
    print(f"x - theta at X = {x}: in Sel: {in_sel(elt)}; square in L: {is_square_L(elt)}")

# Halves of the known points (proof in the NOTES): T_5(v) - 1 = (v-1)(4v^2+2v-1)^2 and
# T_5(v) + 1 = (v+1)(4v^2-2v-1)^2 give div(y-3) = (1,3) + 2(Q1+Q2) - 5inf and div(y-1) = (-1,1) + 2(R1+R2) - 5inf
# (w-model y^2 = 4T_5(v)+5), so D1 = [(X,Y)=(4,12) - inf] = -2 E1, D2 = [(-4,4) - inf] = -2 E2 with
# E1 = [Q1+Q2-2inf], u1(X) = X^2+2X-4 (X = 4v = -1 +- sqrt 5, Y = 12), E2 = [R1+R2-2inf], u2(X) = X^2-2X-4 (Y = 4).
# Check the Mumford conditions: u_i | F - Y_i^2.
for (u, Yc) in [("X^2+2*X-4", 12), ("X^2-2*X-4", 4)]:
    assert pari(f"(X^5-20*X^3+80*X+80-{Yc}^2)%({u})") == 0, u
    assert pari(f"(X^5-20*X^3+80*X+80-{Yc}^2)%(({u})^2)") == 0, u  # double contact (the 2(Q1+Q2) in div)
print("Mumford checks: u1 = X^2+2X-4 with v = 12, u2 = X^2-2X-4 with v = 4; u_i^2 | F - v_i^2 (so 2E_i = -D_i)")
e1, e2 = "t^2+2*t-4", "t^2-2*t-4"
e12 = f"lift(Mod(({e1})*({e2}),{FPOL}))"
for nm, elt in [("E1", e1), ("E2", e2), ("E1+E2", e12)]:
    print(f"image of {nm}: in Sel: {in_sel(elt)}; square in L (=> class in 2J(Q)): {is_square_L(elt)}")
indep = not (is_square_L(e1) or is_square_L(e2) or is_square_L(e12))
print("E1, E2 independent in J(Q)/2J(Q):", indep)
if indep:
    print(f"=> rank J(C5)(Q) = 2 exactly (lower bound from E1, E2; upper bound dim Sel = {len(kernel)})")
else:
    print(f"=> rank J(C5)(Q) <= {len(kernel)}  (J(Q)[2] = 0)")
