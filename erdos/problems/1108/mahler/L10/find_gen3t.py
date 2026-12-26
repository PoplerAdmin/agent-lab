"""find_gen3t.py = find_gen3.py for F with exactly TWO Q-factors (J(Q)[2] = Z/2 = <T>, T = (f0, 0)); images are component lists in
L = K0 x K1 (as gr2tg / grrg torsion mode), T's image is seeded first, so the classes found are independent of T as well.
Usage: [FG_DEG3=B3] [FG_DEG4=B4] [FG_NT=n] find_gen3t.py BOUND PAT [PAT...]  (target: FG_NT (default 3) classes besides T, i.e. rank n
       when dim Sel^2 = n + 1; FG_DEG4 added at the end of session 26)
Original header follows.
Session 26 (claude-1): generator search for the L = 10 patterns with F irreducible and 2 <= rank J(Q) <= 3 (dim Sel^2 = 3,
J(Q)[2] = 0). If Sha(J)[2^oo] is finite, dim Sel^2 - rank is even, so these Jacobians should have rank exactly 3 and a third
generator should exist (heuristic only; it is NOT used in any proof: a found generator is checked by grrg_chabauty.py itself).
Steps: (1) rational points (PARI hyperellratpoints, height <= 1000) -> classes [P - inf] = (X - x0; y0); (2) degree-2 divisors
D = div(u, v), u = X^2 + aX + b irreducible, |a|, |b| <= BOUND, v linear with v^2 = F mod u (as divsearch2.py); (3) greedy
selection of classes that are independent in J(Q)/2J(Q) (x - theta images in L = Q[t]/F: no nonempty product is a square).
Usage: [FG_DEG3=B3] find_gen3.py BOUND PAT [PAT...] (FG_DEG3: also degree-3 divisors, coefficients <= B3). Output per pattern: 'PAT: k independent classes: u;v|u;v|...' (k <= 3).
"""
import sys

import cypari2

pari = cypari2.Pari()
pari.allocatemem(10 ** 9)
X = pari("X")
SQ = pari("(F, u) -> my(K = nfinit(subst(u, X, t)), r = nfroots(K, y^2 - subst(F, X, t))); if(#r, subst(lift(r[1]), t, X), 0)")
B = int(sys.argv[1])
NT1 = 1 + int(__import__('os').environ.get('FG_NT', '3'))  # target: FG_NT classes besides T (default 3; FG_NT=2 for rank-2 targets)
for pat in sys.argv[2:]:
    n = len(pat) - 1
    F = sum(int(c) * X ** (n - i) for i, c in enumerate(pat))
    fa = pari.factor(F)
    FAC = sorted([fa[0][i] for i in range(int(pari.matsize(fa)[0]))], key=lambda f: int(pari.poldegree(f)))
    assert len(FAC) == 2
    FT = [pari.subst(f, "X", "t") for f in FAC]
    for i, f in enumerate(FT):
        pari(f"nfK{i} = nfinit({f})")

    def img(u):
        e = pari.subst(u, "X", pari("t")) * (-1) ** int(pari.poldegree(u))
        return [pari(f"lift(Mod({e},{f}))") for f in FT]

    def cmul(a, b):
        return [pari(f"lift(Mod(({x})*({y}),{f}))") for x, y, f in zip(a, b, FT)]

    def is_sq(cs):
        for i, (x, f) in enumerate(zip(cs, FT)):
            if int(pari.poldegree(f)) == 1:
                if not pari.issquare(pari(f"Mod({x},{f})").lift()):
                    return False
            elif int(pari.matsize(pari(f"nffactor(nfK{i}, y^2 - ({x}))"))[0]) == 1:
                return False
        return True

    chosen = []  # (string, image)

    def try_add(s, e):
        for mask in range(0, 2 ** len(chosen)):
            prod = e
            for i in range(len(chosen)):
                if mask >> i & 1:
                    prod = cmul(prod, chosen[i][1])
            if is_sq(prod):
                return False
        chosen.append((s, e))
        return True

    d0 = int(pari.poldegree(FAC[0]))
    imgT = [pari(f"lift(Mod(({(-1) ** (d0 - 1)})*({FT[1]}),{FT[0]}))"), pari(f"lift(Mod(({(-1) ** d0})*({FT[0]}),{FT[1]}))")]
    assert try_add("T", imgT)

    for P in pari.hyperellratpoints(F, 1000):
        x0, y0 = pari(P[0]), pari(P[1])
        if y0 == 0:
            continue
        if len(chosen) < NT1:
            try_add(f"X - ({x0});{y0}", img(X - x0))
    npts = len(chosen) - 1
    tried = 0
    for a in range(-B, B + 1):
        if len(chosen) >= NT1:
            break
        for b in range(-B, B + 1):
            if len(chosen) >= NT1:
                break
            u = X ** 2 + a * X + b
            D = a * a - 4 * b
            if D == 0 or pari.issquare(D) or int(pari.poldegree(pari.gcd(u, F))) > 0:
                continue
            if not pari.issquare(pari.polresultant(u, F)):
                continue
            v = SQ(F, u)
            if v == 0:
                continue
            assert pari.Mod(v * v - F, u) == 0
            tried += 1
            try_add(f"{u};{v}", img(u))
    B3 = int(__import__("os").environ.get("FG_DEG3", "0"))  # optional degree-3 divisors u = X^3 + aX^2 + bX + c, |a|, |b|, |c| <= B3
    tried3 = 0
    if B3 and len(chosen) < NT1:
        for a in range(-B3, B3 + 1):
            for b in range(-B3, B3 + 1):
                for c in range(-B3, B3 + 1):
                    if len(chosen) >= NT1:
                        break
                    u = X ** 3 + a * X ** 2 + b * X + c
                    if c == 0 or int(pari.poldegree(pari.gcd(u, F))) > 0 or not pari.issquare(pari.polresultant(u, F)) or not pari.polisirreducible(u):
                        continue
                    v = SQ(F, u)
                    if v == 0:
                        continue
                    assert pari.Mod(v * v - F, u) == 0
                    tried3 += 1
                    try_add(f"{u};{v}", img(u))
        print(f"  ({pat}: {tried3} degree-3 divisors with |a|, |b|, |c| <= {B3} tested)")
    B4 = int(__import__("os").environ.get("FG_DEG4", "0"))  # optional degree-4 divisors (as find_gen3.py), coefficients <= B4
    tried4 = 0
    if B4 and len(chosen) < NT1:
        import itertools
        for a, b, c, d in itertools.product(range(-B4, B4 + 1), repeat=4):
            if len(chosen) >= NT1:
                break
            u = X ** 4 + a * X ** 3 + b * X ** 2 + c * X + d
            if d == 0 or int(pari.poldegree(pari.gcd(u, F))) > 0 or not pari.issquare(pari.polresultant(u, F)) or not pari.polisirreducible(u):
                continue
            v = SQ(F, u)
            if v == 0:
                continue
            assert pari.Mod(v * v - F, u) == 0
            tried4 += 1
            try_add(f"{u};{v}", img(u))
        print(f"  ({pat}: {tried4} degree-4 divisors with coefficients <= {B4} tested)")
    chosen = chosen[1:]  # drop T
    print(f"{pat}: {len(chosen)} independent classes ({npts} from rational points, {tried} degree-2 divisors with |a|, |b| <= {B} "
          f"tested): {'|'.join(s for s, _ in chosen)}", flush=True)
