"""Validate gr1g_chabauty.goodk_bsgs (session 25) against the original brute loop over k < ord(B-bar).

Usage: val_goodk_bsgs.py F [NMAXBRUTE]
Executes the prefix of gr1g_chabauty.py (everything before '# ---- step 4 machinery', i.e. Jac, jac_mod, order,
curve_points, goodk_bsgs, aj_images) with argv = [F], then for every good prime l < 110 with ord(B-bar) <= NMAXBRUTE
(default 40000) compares the two sets for B = [(0,1) - inf] and for B' = 3[(0,1) - inf] + [(0,-1) - inf] reduced, i.e.
the same class doubled (a different subgroup / order when ord is even). Negative control: BSGS with the wrong base point
2B-bar compared against the brute set for B-bar must DIFFER for at least one prime.
"""
import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "..", "gr1g_chabauty.py")).read()
src = src[: src.index("# ---- step 4 machinery")]
F = sys.argv[1]
NB = int(sys.argv[2]) if len(sys.argv) > 2 else 40000
sys.argv = ["gr1g_chabauty.py", F]
g = {"__name__": "gr1g_prefix"}
exec(compile(src, "gr1g_chabauty.py[prefix]", "exec"), g)
pari, Jac, jac_mod, order, nJ, aj_images, goodk_bsgs = (g[k] for k in ("pari", "Jac", "jac_mod", "order", "nJ", "aj_images", "goodk_bsgs"))
discF = g["discF"]


def brute(J, Bl, n, l):
    imgs = aj_images(l, J)
    out, P = set(), J.ZERO
    for k in range(n):
        if J.key(P) in imgs:
            out.add(k)
        P = J.add(P, Bl)
    return out


n_ok = n_fail = 0
neg_differs = 0
for l in range(3, 110):
    if not pari.isprime(l) or discF % l == 0:
        continue
    J = jac_mod(l)
    N = nJ(l)
    B0 = J.reduce(pari(f"Mod(1,{l})*X"), pari.Pol(pari(f"Mod(1,{l})"), "X"))
    for name, Bl in (("B", B0), ("2B", J.add(B0, B0))):
        if J.iszero(Bl):
            continue
        n = order(J, Bl, N)
        if n > NB:
            continue
        a = brute(J, Bl, n, l)
        b = goodk_bsgs(J, Bl, n, l)
        ok = a == b
        n_ok += ok
        n_fail += not ok
        print(f"l = {l:3d} {name:2s}: #J = {N}, ord = {n}, |goodk| = {len(a)}: {'OK' if ok else 'FAIL'}", flush=True)
        if name == "B":
            # negative control: wrong base point in BSGS
            B2 = J.add(Bl, Bl)
            if not J.iszero(B2):
                n2 = order(J, B2, N)
                c = goodk_bsgs(J, B2, n2, l)
                if c != a:
                    neg_differs += 1
print(f"=> {n_ok} OK, {n_fail} FAIL; negative control (wrong base point) differs at {neg_differs} primes "
      f"({'NEGATIVE CONTROL OK' if neg_differs > 0 else 'NEGATIVE CONTROL FAILED'})")
