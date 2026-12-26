#!/usr/bin/env python3
"""2-descent (2-Selmer group of J) for y^2 = F(X), F monic, squarefree, odd degree 2g+1, ARBITRARY factorisation over Q.
claude-1, session 22 (2026-12-25). Generalises erdos/problems/686/cp_descent.py (irreducible F only; that file is unchanged).

L = Q[t]/F = prod_i K_i, K_i = Q[t]/f_i (f_i the monic irreducible factors; degree-1 factors give K_i = Q).
x - theta map J(Q)/2J(Q) -> L^*/L^*2 (injective, Schaefer). Image of a degree-d divisor, u irreducible of degree d with
F = v^2 mod u and gcd(u, F) = 1: component i = (-1)^d u(theta_i). For u = f_j (the Weierstrass divisor of f_j):
component i != j is (-1)^d f_j(theta_i), component j is (-1)^(d-1) (F/f_j)(theta_j) (derivation in NOTES; it makes the norm a
square).
  Sel = { delta in prod_i O_{K_i,S}^*/squares : N(delta) = prod_i N_{K_i/Q}(delta_i) in Q^*2, delta in W_q (q in S), W_inf }
computed when every class number h(K_i) is odd (then L(S,2) = prod O_S^*/squares). Otherwise the script aborts.
S = primes dividing 2 disc(F). Local maps: q = 2 via ideallog mod P^(2e+1); odd q via the quadratic character of the
residue (nfmodpr + issquare). W_q is spanned by images of random Q_q-rational divisors of degree 1..g. It must reach
dim J(Q_q)[2] + g [q = 2], with dim J(Q_q)[2] = (number of Q_q-irreducible factors of F) - 1, otherwise abort.
W_inf: dim (r - 1)/2 (r = number of real roots), spanned by x - theta at real points.
dim J(Q)[2] = m - 1 (m = number of Q-irreducible factors), so rank J(Q) <= dim Sel - (m - 1).
Checks: squares -> 0 and additivity of the local maps; the images of the m - 1 independent 2-torsion classes and of all
known small points lie in Sel (otherwise: bug); the span of the known images gives a lower bound for dim J(Q)/2J(Q).
Usage: red_descent.py 'F(X)' [SEED] [HEIGHT]   (HEIGHT for hyperellratpoints, default 200)
Output line '=> ...' gives the bounds.
"""
import random
import sys
import cypari2

pari = cypari2.Pari()
pari.allocatemem(2 * 10**9)
FX = pari(sys.argv[1])
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
HT = int(sys.argv[3]) if len(sys.argv) > 3 else 200
N = int(pari.poldegree(FX))
assert N % 2 == 1 and pari.pollead(FX) == 1 and pari.poldisc(FX) != 0, "need monic squarefree odd degree"
G = (N - 1) // 2
FT = pari.subst(FX, "X", "t")
fa = pari.factor(FT)
FAC = [fa[0][i] for i in range(int(pari.matsize(fa)[0]))]
assert all(int(fa[1][i]) == 1 for i in range(len(FAC)))
M = len(FAC)
print(f"F = {FX}, genus {G}, factors over Q: {[str(f) for f in FAC]}")
if int(__import__("os").environ.get("RD_SCALE", "0")):
    print(f"RD_SCALE = {__import__('os').environ['RD_SCALE']} (opt-in scaled-root sampling for degree >= 2 local divisors)")
disc = pari.factor(pari.poldisc(FX))
S = sorted(set(int(q) for q in disc[0] if int(q) > 1) | {2})
print("disc F =", disc, " S =", S)

for i, f in enumerate(FAC):
    pari(f"B{i}=bnfinit({f},1)")
    h = int(pari(f"B{i}.no"))
    print(f"K_{i} = Q[t]/({f}): class number {h}, cyc {pari(f'B{i}.cyc')}, signature {pari(f'B{i}.sign')}")
    if h % 2 == 0:
        raise SystemExit("even class number: L(S,2) needs the class group; not implemented")
    cert = int(pari(f"bnfcertify(B{i})"))
    assert cert == 1
print("bnfcertify: all 1")


class LocalP:
    """K_i^*/squares at the prime P = idealprimedec(B_i, q)[idx]: (v_P mod 2, ideallog of the unit part mod squares)"""

    def __init__(self, i, q, idx):
        self.b = f"B{i}"
        self.name = f"{i}_{q}_{idx}"
        pari(f"pr{self.name}=idealprimedec({self.b},{q})[{idx}]")
        e = int(pari(f"pr{self.name}.e"))
        self.q = q
        n = int(pari(f"#idealprimedec({self.b},{q})"))
        rows = [f"pr{self.name},1"] + [f"idealprimedec({self.b},{q})[{j}],0" for j in range(1, n + 1) if j != idx]
        pari(f"tau{self.name}=idealappr({self.b},Mat([{';'.join(rows)}]))")
        assert int(pari(f"nfeltval({self.b},tau{self.name},pr{self.name})")) == 1
        if q == 2:
            self.k = 2 * e + 1  # a P-unit is a square iff it is a square mod 4P = P^(2e+1)
            pari(f"bid{self.name}=idealstar({self.b},idealpow({self.b},pr{self.name},{self.k}),2)")
            cyc = [int(c) for c in pari(f"bid{self.name}.cyc")]
            self.even = [j for j, c in enumerate(cyc) if c % 2 == 0]
            self.dim = 1 + len(self.even)
        else:
            # odd residue characteristic: a P-unit is a square iff its residue is a square in O/P (Hensel), so
            # K_P^*/K_P^*2 = (v_P mod 2, quadratic character of the residue); no discrete log in O/P needed
            # (ideallog in F_(q^f)^* was the bottleneck for q = 130241, f = 5).
            pari(f"mp{self.name}=nfmodprinit({self.b},pr{self.name})")
            self.dim = 2

    def vec(self, elt):
        pari(f"z_=nfalgtobasis({self.b},{elt})")
        v = int(pari(f"nfeltval({self.b},z_,pr{self.name})"))
        pari(f"u_=nfeltmul({self.b},z_,nfeltpow({self.b},tau{self.name},{-v}))")
        if self.q != 2:
            return [v % 2, 1 - int(pari(f"issquare(nfmodpr({self.b},u_,mp{self.name}))"))]
        lg = [int(c) for c in pari(f"ideallog({self.b},u_,bid{self.name})")]
        return [v % 2] + [lg[j] % 2 for j in self.even]


locs = {q: [LocalP(i, q, j) for i in range(M) for j in range(1, int(pari(f"#idealprimedec(B{i},{q})")) + 1)] for q in S}
DIMQ = {q: sum(L.dim for L in locs[q]) for q in S}
R1 = [int(pari(f"B{i}.sign")[0]) for i in range(M)]


def red(poly_t):
    """element of L given by a polynomial in t (string or pari): tuple of reductions mod f_i (as strings)"""
    return tuple(str(pari(f"lift(Mod({poly_t},{f}))")) for f in FAC)


def mul(a, b):
    return tuple(str(pari(f"lift(Mod(({x})*({y}),{f}))")) for x, y, f in zip(a, b, FAC))


def vec_q(q, elt):
    out = []
    for L in locs[q]:
        out += L.vec(elt[int(L.name.split("_")[0])])
    return out


def vec_inf(elt):
    out = []
    for i in range(M):
        s = pari(f"nfeltsign(B{i},{elt[i]})")
        out += [0 if int(x) > 0 else 1 for x in s]
    return out


def norm(elt):
    n = pari(1)
    for x, f in zip(elt, FAC):
        n *= pari(f"norm(Mod({x},{f}))")
    return n


for _ in range(10):
    a = "+".join(f"({random.randint(-30, 30)})*t^{i}" for i in range(N))
    b = "+".join(f"({random.randint(-30, 30)})*t^{i}" for i in range(N))
    A, B = red(a), red(b)
    if any(pari(x) == 0 for x in A + B):
        continue
    sq, ab = mul(A, A), mul(A, B)
    for q in S:
        assert all(x == 0 for x in vec_q(q, sq))
        assert vec_q(q, ab) == [x ^ y for x, y in zip(vec_q(q, A), vec_q(q, B))]
    assert all(x == 0 for x in vec_inf(sq))
print("sanity: squares -> 0 and additivity OK")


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


RD_SCALE = int(__import__("os").environ.get("RD_SCALE", "0"))


def Fval(x):
    return pari.subst(FX, "X", x)


def sample_divisor(q, d):
    """random degree-d Q_q-rational effective divisor (support away from Weierstrass points): its image, or None"""
    if d == 1:
        den = q ** (2 * random.randint(0, 3)) if random.random() < 0.5 else 1
        x = pari(random.randint(-10**7, 10**7)) / den
        if Fval(x) == 0 or not is_sq_Qq(Fval(x), q):
            return None
        return red(f"({x})-t")
    co = [random.randint(-q**4, q**4) for _ in range(d)]
    if RD_SCALE and random.random() < 0.5:
        # opt-in (env RD_SCALE=S > 0; session 29): roots scaled by q^s, s in [-S, S] (u(X) = q^(sd) v(X/q^s)), so
        # divisors supported at x of large positive or negative q-adic valuation are also sampled. Any Q_q-rational
        # divisor is a valid sample (the image lies in the local image W_q), so this only changes which samples are tried.
        s = random.randint(-RD_SCALE, RD_SCALE)
        co = [pari(c) * pari(q) ** (s * (d - i)) for i, c in enumerate(co)]
    u = pari("X^%d" % d + "".join(f"+({c})*X^{i}" for i, c in enumerate(co)))
    if int(pari.poldegree(pari.gcd(u, FX))) > 0:
        return None
    fq = pari.factorpadic(u, q, 40)
    if int(pari.matsize(fq)[0]) != 1 or int(fq[1][0]) != 1:
        return None  # only Q_q-irreducible u (reducible ones are sums of lower degree)
    r = pari(f"({FX})%({u})")
    res = pari(f"polresultant({u}, Y^2-({r}), X)")
    if int(pari.poldegree(res, "Y")) != 2 * d or pari.poldisc(res) == 0:
        return None
    fr = pari.factorpadic(res, q, 80)
    degs = [int(pari.poldegree(fr[0][i])) for i in range(int(pari.matsize(fr)[0]))]
    if max(degs) <= d:  # r is a square in E = Q_q[X]/u (same argument as cp_descent.py)
        return red(f"({(-1)**d})*({pari.subst(u, 'X', 't')})")
    return None


W = {}
for q in S:
    nfac = int(pari.matsize(pari.factorpadic(FX, q, 40))[0])
    expd = nfac - 1 + (G if q == 2 else 0)
    vecs, tries = [], 0
    while True:
        tries += 1
        e = sample_divisor(q, random.randint(1, G))
        if e is not None:
            vecs.append(vec_q(q, e))
        dim = len(span(vecs))
        if dim > expd:
            raise SystemExit(f"q={q}: local image dim {dim} > expected {expd}: bug")
        if dim == expd and tries > 300:
            break
        if tries > 40000:
            raise SystemExit(f"q={q}: reached only dim {dim} of {expd}")
    W[q] = vecs
    print(f"q={q}: dim L_q*/sq = {DIMQ[q]}, local image dim {dim} (expected {expd}), {tries} samples")

rr = sorted(float(z.real()) for z in pari.polroots(FX) if abs(float(z.imag())) < 1e-20)
exp_inf = (len(rr) - 1) // 2
vin = []
cands = [pari(random.randint(-10**6, 10**6)) / 1000 for _ in range(400)]
for lo, hi in zip(rr, rr[1:] + [rr[-1] + 10.0]):
    for j in range(1, 40):
        cands.append(pari(round((lo + (hi - lo) * j / 40) * 10**6)) / 10**6)
for x in cands:
    if Fval(x) > 0:
        vin.append(vec_inf(red(f"({x})-t")))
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


H = {q: nullspace_f2(W[q], DIMQ[q]) for q in S}
H["inf"] = nullspace_f2(vin, sum(R1)) if vin else [[1 if j == i else 0 for j in range(sum(R1))] for i in range(sum(R1))]


def conditions(elt):
    n = norm(elt)
    c = [0 if n > 0 else 1] + [int(pari.valuation(n, q)) % 2 for q in S]
    vi = vec_inf(elt)
    c += [sum(a & b for a, b in zip(hh, vi)) % 2 for hh in H["inf"]]
    for q in S:
        v = vec_q(q, elt)
        c += [sum(a & b for a, b in zip(hh, v)) % 2 for hh in H[q]]
    return c


Sl = {}
gens = []
for i in range(M):
    pari(f"Sl{i}=[]")
    for q in S:
        pari(f"Sl{i}=concat(Sl{i},idealprimedec(B{i},{q}))")
    pari(f"su{i}=bnfsunit(B{i},Sl{i})")
    # torsion: generator of mu_K (bnf.tu[2]); -1 alone is wrong when 4 | w (e.g. K = Q(i): -1 = i^2 is a square and i is
    # missing). Bug found 19:35 session 22 via the ell2cover validation (y^2 = x^3 + 4x^2 + 8x gave dim 2 instead of 1).
    gi = [f"B{i}.tu[2]"] + [f"B{i}.fu[{j}]" for j in range(1, int(pari(f"#B{i}.fu")) + 1)]
    gi += [f"su{i}[1][{j}]" for j in range(1, int(pari(f"#su{i}[1]")) + 1)]
    for g_ in gi:
        comp = str(pari(f"lift(nfbasistoalg(B{i},{g_}))"))
        gens.append(tuple(comp if j == i else "1" for j in range(M)))
MAT = [conditions(g_) for g_ in gens]
piv, kernel = [], []
for i, row in enumerate(MAT):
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
print(f"L(S,2) dim {len(gens)}; dim Sel^2(J/Q) = {dimsel}")


def in_sel(elt):
    return all(b == 0 for b in conditions(elt))


def is_square_L(elt):
    for i, (x, f) in enumerate(zip(elt, FAC)):
        if int(pari.poldegree(f)) == 1:
            if not pari.issquare(pari(f"Mod({x},{f})").lift()):
                return False
        elif int(pari.matsize(pari(f"nffactor(B{i}, y^2-({x}))"))[0]) == 1:
            return False
    return True


# 2-torsion images: Weierstrass divisor of f_j for j = 1..m-1 (the sum over all j is principal)
tors = []
for j, fj in enumerate(FAC):
    d = int(pari.poldegree(fj))
    cof = pari(f"({FT})/({fj})")
    comp = []
    for i, fi in enumerate(FAC):
        if i == j:
            comp.append(str(pari(f"lift(Mod(({(-1) ** (d - 1)})*({cof}),{fi}))")))
        else:
            comp.append(str(pari(f"lift(Mod(({(-1) ** d})*({fj}),{fi}))")))
    tors.append(tuple(comp))
for j, e in enumerate(tors):
    assert pari.issquare(norm(e)), "torsion image norm not a square: bug"
    assert in_sel(e), f"torsion image {j} not in Sel: bug"
# product of all m torsion images must be a square (the sum of the Weierstrass divisors is principal)
prod = tors[0]
for e in tors[1:]:
    prod = mul(prod, e)
assert is_square_L(prod), "product of all Weierstrass images not a square: bug"
print(f"2-torsion: {M - 1} classes; images in Sel: True; product of all {M} is a square: True")

pts = pari.hyperellratpoints(FX, HT)
known = []
for P in pts:
    x, y = P[0], P[1]
    if y == 0:
        continue
    known.append((x, y))
print(f"known affine non-Weierstrass points (height <= {HT}): {[(str(a), str(b)) for a, b in known]}")
imgs = []
for x, y in known:
    e = red(f"({x})-t")
    assert in_sel(e), f"image of ({x},{y}) not in Sel: bug"
    imgs.append(e)
# independence in J(Q)/2J(Q) via L-squareness of products: brute force over subsets of tors[:M-1] + imgs (small)
cands_ = tors[:M - 1] + imgs
basis = []  # greedy: keep e if no product of e with a subset of basis is a square
for e in cands_:
    ok = True
    for mask in range(1 << len(basis)):
        pr = e
        for k, bb in enumerate(basis):
            if mask >> k & 1:
                pr = mul(pr, bb)
        if is_square_L(pr):
            ok = False
            break
    if ok:
        basis.append(e)
    if len(basis) >= dimsel or len(basis) >= 10:
        break
lower = len(basis)
# (lower < m - 1 is possible only if some 2-torsion class is divisible by 2 in J(Q); the bounds below stay valid)
print(f"independent images in J(Q)/2J(Q) (torsion + known points): {lower}")
r_lo, r_hi = lower - (M - 1), dimsel - (M - 1)
print(f"=> F = {FX}: dim Sel^2 = {dimsel}, dim J(Q)[2] = {M - 1}; {r_lo} <= rank J(Q) <= {r_hi}; genus {G}"
      + ("; rank < genus (Chabauty applicable)" if r_hi < G else "; rank bound not below genus"))
