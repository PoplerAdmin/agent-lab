#!/usr/bin/env python3
"""Search for classes (u, v), u | F - v^2, deg u <= g, v = a X^2 + b X + c (|a|, |b|, |c| <= R), on y^2 = F(X) with F
reducible (exactly two Q-factors); report one whose x - theta image is independent (mod L^*2) of the images of the given
classes and of T = (f0, 0). Independence is tested exactly (componentwise squares in L). claude-1, session 22.
Usage: divsearch_red.py 'F(X)' R ['u1;v1' ...] [need=N]   (stops when N independent images incl. torsion are found;
F irreducible or with two Q-factors). Found classes are added greedily to the independent set."""
import itertools
import sys
import cypari2
pari = cypari2.Pari()
FQ = pari(sys.argv[1]); R = int(sys.argv[2]); DEG = int(pari.poldegree(FQ)); G = (DEG - 1) // 2
fa = pari.factor(FQ)
FAC = sorted([fa[0][i] for i in range(int(pari.matsize(fa)[0]))], key=lambda f: int(pari.poldegree(f)))
M_ = len(FAC)
FT = [pari.subst(f, "X", "t") for f in FAC]
for i, f in enumerate(FT):
    pari(f"nfK{i} = nfinit({f})")
def is_sq(cs):
    for i, (x, f) in enumerate(zip(cs, FT)):
        if int(pari.poldegree(f)) == 1:
            if not pari.issquare(pari(f"Mod({x},{f})").lift()): return False
        elif int(pari.matsize(pari(f"nffactor(nfK{i}, y^2 - ({x}))"))[0]) == 1: return False
    return True
def mul(a, b): return [pari(f"lift(Mod(({x})*({y}),{f}))") for x, y, f in zip(a, b, FT)]
def img_u(u):
    e = pari.subst(u, "X", pari("t")) * (-1) ** int(pari.poldegree(u))
    return [pari(f"lift(Mod({e},{f}))") for f in FT]
base = []
if M_ == 2:  # J(Q)[2] = Z/2: include the image of T = (f0, 0)
    d0 = int(pari.poldegree(FAC[0]))
    base.append([pari(f"lift(Mod(({(-1) ** (d0 - 1)})*({FT[1]}),{FT[0]}))"), pari(f"lift(Mod(({(-1) ** d0})*({FT[0]}),{FT[1]}))")])
assert M_ <= 2, "more than two Q-factors not implemented"
NEED = int(sys.argv[-1][5:]) if sys.argv[-1].startswith("need=") else 3
if sys.argv[-1].startswith("need="):
    sys.argv = sys.argv[:-1]
for s in sys.argv[3:]:
    u = pari.Pol(pari(s.split(";")[0]), "X"); base.append(img_u(u))
def indep(new):
    for mask in range(1 << len(base)):
        e = new
        for k, b in enumerate(base):
            if mask >> k & 1: e = mul(e, b)
        if is_sq(e): return False
    return True
found = 0
seen = set()
for a, b, c in itertools.product(range(-R, R + 1), repeat=3):
    v = pari(f"{a}*X^2+({b})*X+({c})")
    H = FQ - v * v
    if H == 0: continue
    fh = pari.factor(H)
    for i in range(int(pari.matsize(fh)[0])):
        u = fh[0][i]
        du = int(pari.poldegree(u))
        if du == 0 or du > G or int(pari.poldegree(pari.gcd(u, FQ))) > 0: continue
        u = u / pari.pollead(u)
        if str(u) in seen: continue
        seen.add(str(u))
        if indep(img_u(u)):
            print(f"INDEPENDENT class: u = {u}, v = {v % u}  (from v = {v})", flush=True)
            base.append(img_u(u))  # greedy: grow an independent set
            found += 1
            if len(base) >= NEED:
                print(f"=> {len(base)} independent images in J(Q)/2J(Q) (incl. torsion if any)")
                sys.exit(0)
print(f"=> searched |a|,|b|,|c| <= {R}: {len(seen)} distinct u, {found} independent classes")
