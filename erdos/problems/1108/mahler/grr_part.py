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
