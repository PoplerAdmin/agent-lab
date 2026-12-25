#!/usr/bin/env python3
"""Search rational divisor classes on y^2 = F(X) (F monic, odd degree 2g+1, irreducible): Mumford pairs (u, v) with
u | F - v^2, deg u <= g, from known rational points and from v = a X^2 + b X + c (|a|,|b|,|c| <= H; also v of degree <= g-1
in general: here deg v <= 2). Reports the F_2-dimension of the span of their x - theta images (-1)^deg u u(theta) in L*/L*^2
(J(Q)[2] = 0 for irreducible F, and the x - theta map is injective on J(Q)/2J(Q) for odd degree), and a basis of classes.
Usage: divsearch.py 'F(X)' [H]"""
import itertools, sys
import cypari2
pari = cypari2.Pari()
pari.allocatemem(10**9)
F = pari(sys.argv[1]); H = int(sys.argv[2]) if len(sys.argv) > 2 else 6
D = int(pari.poldegree(F)); G = (D - 1) // 2
assert pari.polisirreducible(F)
pari(f"nfL = nfinit(subst({F}, X, t))")
Ft = pari.subst(F, "X", "t")


def img(u):
    return pari.lift(pari.Mod(pari.subst(u, "X", "t") * (-1) ** int(pari.poldegree(u)), Ft))


def is_sq(e):
    return int(pari.matsize(pari(f"nffactor(nfL, y^2 - ({e}))"))[0]) > 1


basis = []  # (name, u, v, image)


def try_add(name, u, v):
    e = img(u)
    for r in range(len(basis) + 1):
        for sub in itertools.combinations(basis, r):
            prod = e
            for b in sub:
                prod = pari.lift(pari.Mod(prod * b[3], Ft))
            if is_sq(prod):
                return False
    basis.append((name, u, v, e))
    print(f"  new independent class: {name}: u = {u}, v = {v}", flush=True)
    return True


rp = pari.hyperellratpoints(F, 1000)
for P in rp:
    x, y = pari(P[0]), pari(P[1])
    if y != 0:
        try_add(f"[({x},{y}) - inf]", pari.Pol(pari(f"X - ({x})"), "X"), pari.Pol(y, "X"))
seen = set()
for a, b, c in itertools.product(range(-H, H + 1), repeat=3):
    v = pari(f"{a}*X^2 + {b}*X + {c}")
    R = F - v * v
    fa = pari.factor(R)
    facs = [(fa[0][i], int(fa[1][i])) for i in range(int(pari.matsize(fa)[0]))]
    facs = [(f / pari.pollead(f), m) for f, m in facs if int(pari.poldegree(f)) > 0]
    for r in range(1, len(facs) + 1):
        for sub in itertools.combinations(facs, r):
            u = pari(1)
            for f, m in sub:
                u = u * f
            if int(pari.poldegree(u)) > G:
                continue
            u = pari.Pol(u, "X")
            vv = v % u
            k = (str(u), str(vv))
            if k in seen:
                continue
            seen.add(k)
            if len(basis) < G + 1:
                try_add(f"[u={u}, v={vv}]", u, vv)
print(f"=> span dimension of found images: {len(basis)} (classes tried: {len(seen)})")
