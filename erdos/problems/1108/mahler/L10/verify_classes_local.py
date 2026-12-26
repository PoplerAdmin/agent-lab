"""verify_classes_local.py (claude-1, end of session 26): an INDEPENDENT check of the rank lower bounds behind the grrg lists.
It does not reuse find_gen3*.py or grrg code.

For a list line PAT<TAB>u1;v1|u2;v2|..., F = f_PAT(X) is monic of degree 9, with 1 or 2 irreducible factors over Q.
(Session 30: also degree 11 (L = 12 lists), extra tab-separated columns are ignored, u_i may have rational coefficients: primes l
dividing a denominator are skipped.)
Each class D_i = div(u_i, v_i) - deg(u_i) inf must satisfy v_i^2 = F mod u_i, deg v_i < deg u_i and gcd(u_i, F) = 1.
Its x - theta image is alpha_i = (-1)^deg(u_i) u_i(theta) in L*/L*^2, where L = Q[X]/F = prod_j Q[X]/f_j.

Two-factor case: T = div(f0, 0) - d0 inf has image [(-1)^d1 f1(theta0), (-1)^d0 f0(theta1)]. Reason: the sum of all
Weierstrass points is principal (div y), so img(div f0) = img(div f1)^-1. On each component use the factor that does not vanish.

Test: take primes l that do not divide disc(F). For each irreducible factor phi of f_j mod l with every alpha_i a unit at
(l, phi), chi(alpha) = [alpha mod (l, phi) is a non-square in F_{l^deg phi}] is a homomorphism on such elements. If
prod alpha_i^e_i = beta^2 in L*, then beta is a unit at (l, phi) and sum e_i chi(alpha_i) = 0. So when the F_2 matrix
(chi(alpha_i)) has full row rank, the alpha_i (and T) are independent in L*/L*^2. The x - theta map J(Q)/2J(Q) -> L*/L*^2
is a homomorphism, so the classes are independent in J(Q)/2J(Q). Then rank J(Q) >= (number of classes), because
J(Q)[2] = 0 (one factor) or <T> (two factors).
Usage: verify_classes_local.py LIST [LIST...]   (paths relative to this directory)
"""
import os
import sys

import cypari2

pari = cypari2.Pari()
pari.allocatemem(4 * 10 ** 8)
D = os.path.dirname(os.path.abspath(__file__))


def fpoly(pat):
    n = len(pat) - 1
    return pari(" + ".join(f"X^{n - i}" for i, c in enumerate(pat) if c == "1"))


def rank_f2(rows):
    rows = [int("".join(map(str, r)), 2) if r else 0 for r in rows]
    rk = 0
    for bit in reversed(range(max((r.bit_length() for r in rows), default=0))):
        piv = next((i for i in range(rk, len(rows)) if rows[i] >> bit & 1), None)
        if piv is None:
            continue
        rows[rk], rows[piv] = rows[piv], rows[rk]
        for i in range(len(rows)):
            if i != rk and rows[i] >> bit & 1:
                rows[i] ^= rows[rk]
        rk += 1
    return rk


def check(pat, gens):
    F = fpoly(pat)
    fac = pari.factor(F)
    facs = [fac[0][i] for i in range(len(fac[0]))]
    assert all(int(fac[1][i]) == 1 for i in range(len(facs)))
    if len(facs) > 2:
        return f"{pat}: SKIP ({len(facs)} factors)"
    elems = []  # each element: list of (component index j, polynomial A(X)) meaning A(theta_j)
    for g in gens.split("|"):
        us, vs = g.split(";")
        u, v = pari(us.replace("(", "(").strip()), pari(vs.strip())
        assert pari.poldegree(v) < pari.poldegree(u), (pat, g)
        assert pari.Mod(v * v - F, u) == 0, (pat, g, "v^2 != F mod u")
        assert pari.poldegree(pari.gcd(u, F)) == 0, (pat, g, "gcd(u, F) != 1")
        d = int(pari.poldegree(u))
        elems.append([(j, (-1) ** d * u) for j in range(len(facs))])
    if len(facs) == 2:
        f0, f1 = facs
        d0, d1 = int(pari.poldegree(f0)), int(pari.poldegree(f1))
        elems.append([(0, (-1) ** d1 * f1), (1, (-1) ** d0 * f0)])
    disc = pari.poldisc(F)
    den = pari(1)
    for el in elems:
        for j, A in el:
            den = den * pari.denominator(pari.content(A))  # an integer (denominator of a t_POL is a t_POL)
    cols = []
    need = len(elems)
    l = 2
    while l < 2000:
        l = int(pari.nextprime(l + 1))
        if int(disc % l) == 0 or int(den % l) == 0:
            continue
        for j, fj in enumerate(facs):
            fm = pari.factormod(fj, l)
            for k in range(len(fm[0])):
                phi = pari.lift(fm[0][k])
                deg = int(pari.poldegree(phi))
                e = (l ** deg - 1) // 2
                col = []
                ok = True
                for el in elems:
                    A = el[j][1]
                    a = pari.Mod(pari.Mod(1, l) * A, pari.Mod(1, l) * phi)
                    if a == 0:
                        ok = False
                        break
                    col.append(0 if a ** e == 1 else 1)
                if ok:
                    cols.append(col)
        if cols and rank_f2([[c[i] for c in cols] for i in range(need)]) == need:
            ncl = need - (1 if len(facs) == 2 else 0)
            return (f"{pat}: OK, {ncl} classes" + (" + T" if len(facs) == 2 else "") +
                    f" independent in L*/L*^2 (local characters at primes <= {l}, {len(cols)} characters); rank J(Q) >= {ncl}")
    return f"{pat}: NOT CERTIFIED (rank of the character matrix < {need} with primes < 2000)"


nok = nbad = 0
for lst in sys.argv[1:]:
    print(f"# {lst}")
    for line in open(os.path.join(D, lst)):
        if not line.strip() or line.startswith("#"):
            continue
        pat, gens = line.rstrip("\n").split("\t")[:2]
        r = check(pat, gens)
        print(r, flush=True)
        nok += ": OK," in r
        nbad += ": OK," not in r
print(f"TOTAL: {nok} certified, {nbad} not certified")
