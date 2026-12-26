#!/usr/bin/env python3
"""Session 30 (claude-1): T-shifted bases for genus-5 grrg torsion mode on L = 12 patterns F = q * h with TWO Q-factors where the
known rational points pin the rank (dim span of T + known points = dim Sel^2) and lie in >= 2 cosets of 2J(Q).

Why: grrg torsion mode decides the coset classes eps T + <B1..Br> (eps = 0, 1) separately, and each decision needs a negative control
(a known point of THAT class hidden -> NOT decided). With the standard basis B_i = P_i - inf every known point is in class 0, so class 1
has no control. Replacing ONE generator by B2' = (P_a - inf) + T + 2m (P_0 - inf) (smallest m >= 1 whose reduced divisor avoids the Weierstrass points) gives the same lattice <B1..Br, T>, but the class
partition changes: P_a - inf = B2' + T - 2m B1 lies in class 1, P_0 - inf = B1 in class 0. Both classes then have a known point and
a real control (class 0 hides x(P_0), class 1 hides x(P_a)). The two classes of ONE basis together cover J(Q); the l12_status hook
'grrg(torsion, genus 5, T-shift basis)' only combines classes run with identical generator lines (suffixes _b, _bt).

B2' is computed with Cantor's algorithm (exact, over Q) and reduced; checks: u | F - v^2, deg u <= g, gcd(u, F) = 1 (grrg's x - theta
map needs support away from Weierstrass points), and the x - theta image identity img(B2') = img(P_a) img(T) (mod squares in L).
Usage: basis_t.py PAT [PAT ...]   -> one list line per pattern: PAT <tab> gens <tab> ctl0 <tab> ctl1   (stdout; diagnostics on stderr)
"""
import sys

import cypari2

pari = cypari2.Pari()
pari.allocatemem(10 ** 9)
X = pari("X")


def cantor_add(D1, D2, F, g):
    (u1, v1), (u2, v2) = D1, D2
    e1, e2, d0 = pari.gcdext(u1, u2)
    c1, c2, d = pari.gcdext(d0, v1 + v2)
    ld = pari.pollead(d)
    c1, c2, d = c1 / ld, c2 / ld, d / ld
    s1, s2, s3 = c1 * e1, c1 * e2, c2
    assert (u1 * u2) % (d * d) == 0
    u = pari.Pol((u1 * u2) / (d * d), "X")
    num = s1 * u1 * v2 + s2 * u2 * v1 + s3 * (v1 * v2 + F)
    assert num % d == 0
    v = pari.Pol(num / d, "X") % u
    while int(pari.poldegree(u)) > g:
        u = (F - v * v) / u
        v = (-v) % u
    u = u / pari.pollead(u)
    v = v % u
    assert (F - v * v) % u == 0
    return (u, v)


def main():
    for pat in sys.argv[1:]:
        n = len(pat) - 1
        F = sum(int(c) * X ** (n - i) for i, c in enumerate(pat))
        g = (n - 1) // 2
        fa = pari.factor(F)
        FAC = sorted([fa[0][i] for i in range(int(pari.matsize(fa)[0]))], key=lambda f: int(pari.poldegree(f)))
        if len(FAC) != 2:
            print(f"# {pat}: skipped (needs exactly two Q-factors)", file=sys.stderr)
            continue
        FT = [pari.subst(f, "X", "t") for f in FAC]
        nfs = [pari.nfinit(f) for f in FT]

        def issq(cs):
            for x, f, K in zip(cs, FT, nfs):
                if int(pari.poldegree(f)) == 1:
                    if not pari.issquare(pari.lift(pari.Mod(x, f))):
                        return False
                elif int(pari.matsize(pari.nffactor(K, pari("y^2") - x))[0]) == 1:
                    return False
            return True

        def mul(*cs):
            out = [pari(1)] * len(FT)
            for c in cs:
                out = [pari.lift(pari.Mod(a * b, f)) for a, b, f in zip(out, c, FT)]
            return out

        def img_u(u):
            e = pari.subst(u, "X", pari("t")) * (-1) ** int(pari.poldegree(u))
            return [pari.lift(pari.Mod(e, f)) for f in FT]

        d0 = int(pari.poldegree(FAC[0]))
        imgT = [pari(f"lift(Mod(({(-1) ** (d0 - 1)})*({FT[1]}),{FT[0]}))"), pari(f"lift(Mod(({(-1) ** d0})*({FT[0]}),{FT[1]}))")]
        pts = [(pari(P[0]), pari(P[1])) for P in pari.hyperellratpoints(F, 1000) if pari(P[1]) > 0]
        pts.sort(key=lambda P: (P[0] != 0, abs(P[0]), P[0]))  # x = 0 first
        chosen = []  # (x, y, image)

        def indep(im):
            basis = [imgT] + [c[2] for c in chosen]
            for mask in range(2 ** len(basis)):
                prod = mul(im, *[basis[i] for i in range(len(basis)) if mask >> i & 1])
                if issq(prod):
                    return False
            return True

        for x0, y0 in pts:
            im = img_u(X - x0)
            if indep(im):
                chosen.append((x0, y0, im))
        if len(chosen) < 2 or chosen[0][0] != 0:
            print(f"# {pat}: skipped ({len(chosen)} independent known points; need >= 2 with x = 0 first)", file=sys.stderr)
            continue
        T = (FAC[0], pari(0) * X)
        P0 = (X - chosen[0][0], pari(chosen[0][1]) + 0 * X)
        xa, ya, ima = chosen[1][0], chosen[1][1], chosen[1][2]
        Pa = (X - xa, pari(ya) + 0 * X)
        # Pa + T + 2 P0 is effective of degree g = 5, hence already reduced and supported on the roots of q; add 2m P0 (m = 1, 2, ...)
        # until the reduced divisor avoids the Weierstrass points (the lattice <P0, Pa + T + 2m P0> = <P0, Pa + T> is the same)
        D = cantor_add(Pa, T, F, g)
        m = 0
        while True:
            D = cantor_add(cantor_add(D, P0, F, g), P0, F, g)
            m += 1
            if int(pari.poldegree(pari.gcd(D[0], F))) == 0:
                break
            assert m < 8, f"{pat}: no Weierstrass-free representative with m < 8"
        u, v = D
        assert int(pari.poldegree(pari.gcd(u, F))) == 0, f"{pat}: shifted generator meets a Weierstrass point"
        assert issq(mul(img_u(u), ima, imgT)), f"{pat}: x - theta image of the shifted generator is not img(P_a) img(T)"
        gens = [f"X - ({chosen[0][0]});{chosen[0][1]}", f"{u};{v}"] + [f"X - ({c[0]});{c[1]}" for c in chosen[2:]]
        print(f"# {pat}: rank >= {len(chosen)} from known points; T = ({FAC[0]}, 0); B2' = (P_a - inf) + T + {2 * m} (P_0 - inf), "
              f"deg u = {int(pari.poldegree(u))}; class-1 point x = {xa}", file=sys.stderr)
        print(f"{pat}\t{'|'.join(gens)}\t{chosen[0][0]}\t{xa}", flush=True)


main()
