"""Session 26 (claude-1): generator search for the L = 10 patterns with F irreducible and 2 <= rank J(Q) <= 3 (dim Sel^2 = 3,
J(Q)[2] = 0). If Sha(J)[2^oo] is finite, dim Sel^2 - rank is even, so these Jacobians should have rank exactly 3 and a third
generator should exist (heuristic only; it is NOT used in any proof: a found generator is checked by grrg_chabauty.py itself).
Steps: (1) rational points (PARI hyperellratpoints, height <= 1000) -> classes [P - inf] = (X - x0; y0); (2) degree-2 divisors
D = div(u, v), u = X^2 + aX + b irreducible, |a|, |b| <= BOUND, v linear with v^2 = F mod u (as divsearch2.py); (3) greedy
selection of classes that are independent in J(Q)/2J(Q) (x - theta images in L = Q[t]/F: no nonempty product is a square).
Usage: [FG_DEG3=B3] find_gen3.py BOUND PAT|F:<poly> [...] (FG_DEG3: also degree-3 divisors, coefficients <= B3; FG_DEG4 likewise degree 4). Output per pattern: 'PAT: k independent classes: u;v|u;v|...' (k <= 3).
"""
import sys

import cypari2

pari = cypari2.Pari()
pari.allocatemem(10 ** 9)
X = pari("X")
SQ = pari("(F, u) -> my(K = nfinit(subst(u, X, t)), r = nfroots(K, y^2 - subst(F, X, t))); if(#r, subst(lift(r[1]), t, X), 0)")
B = int(sys.argv[1])
NT = int(__import__('os').environ.get('FG_NT', '3'))  # target number of classes (default 3; FG_NT=4 for the rank-bound-4 patterns, added end of session 26)
SC = int(__import__('os').environ.get('FG_SCALE', '1'))  # session 29: scale for the degree-2 search (see below)
for pat in sys.argv[2:]:
    if pat.startswith("F:"):  # session 29: an arbitrary monic odd-degree F (e.g. a branch curve M = d^n C(X/d)), given as 'F:<poly in X>'
        F = pari(pat[2:])
    else:
        n = len(pat) - 1
        F = sum(int(c) * X ** (n - i) for i, c in enumerate(pat))
    assert pari.polisirreducible(F)
    pari(f"nfL = nfinit(subst({F}, X, t))")
    modT = pari.subst(F, "X", "t")

    def img(u):
        return pari.lift(pari.Mod(pari.subst(u, "X", pari("t")) * (-1) ** int(pari.poldegree(u)), modT))

    def is_sq(e):
        return int(pari.matsize(pari(f"nffactor(nfL, y^2 - ({e}))"))[0]) > 1

    chosen = []  # (string, image)

    def try_add(s, e):
        for mask in range(0, 2 ** len(chosen)):
            prod = e
            for i in range(len(chosen)):
                if mask >> i & 1:
                    prod = pari.lift(pari.Mod(prod * chosen[i][1], modT))
            if is_sq(prod):
                return False
        chosen.append((s, e))
        return True

    for P in pari.hyperellratpoints(F, 1000):
        x0, y0 = pari(P[0]), pari(P[1])
        if y0 == 0:
            continue
        if len(chosen) < NT:
            try_add(f"X - ({x0});{y0}", img(X - x0))
    npts = len(chosen)
    tried = 0
    for a in range(-B, B + 1):
        if len(chosen) >= NT:
            break
        for b in range(-B, B + 1):
            if len(chosen) >= NT:
                break
            u = X ** 2 + SC * a * X + SC * SC * b  # session 29: opt-in FG_SCALE=d (default 1) searches u = X^2 + d a X + d^2 b (branch curves M = d^n C(X/d))
            D = (SC * a) ** 2 - 4 * SC * SC * b
            if D == 0 or pari.issquare(D):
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
    if B3 and len(chosen) < NT:
        for a in range(-B3, B3 + 1):
            for b in range(-B3, B3 + 1):
                for c in range(-B3, B3 + 1):
                    if len(chosen) >= NT:
                        break
                    u = X ** 3 + a * X ** 2 + b * X + c
                    if c == 0 or not pari.issquare(pari.polresultant(u, F)) or not pari.polisirreducible(u):
                        continue
                    v = SQ(F, u)
                    if v == 0:
                        continue
                    assert pari.Mod(v * v - F, u) == 0
                    tried3 += 1
                    try_add(f"{u};{v}", img(u))
        print(f"  ({pat}: {tried3} degree-3 divisors with |a|, |b|, |c| <= {B3} tested)")
    B4 = int(__import__("os").environ.get("FG_DEG4", "0"))  # optional degree-4 divisors u = X^4 + aX^3 + bX^2 + cX + d, coefficients <= B4
    tried4 = 0
    if B4 and len(chosen) < NT:
        import itertools
        for a, b, c, d in itertools.product(range(-B4, B4 + 1), repeat=4):
            if len(chosen) >= NT:
                break
            u = X ** 4 + a * X ** 3 + b * X ** 2 + c * X + d
            if d == 0 or not pari.issquare(pari.polresultant(u, F)) or not pari.polisirreducible(u):
                continue
            v = SQ(F, u)
            if v == 0:
                continue
            assert pari.Mod(v * v - F, u) == 0
            tried4 += 1
            try_add(f"{u};{v}", img(u))
        print(f"  ({pat}: {tried4} degree-4 divisors with coefficients <= {B4} tested)")
    print(f"{pat}: {len(chosen)} independent classes ({npts} from rational points, {tried} degree-2 divisors with |a|, |b| <= {B} "
          f"tested): {'|'.join(s for s, _ in chosen)}", flush=True)
