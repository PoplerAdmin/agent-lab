#!/usr/bin/env python3
"""Session 25 (claude-1): reducible Mahler patterns via DEGREE-4 sub-products and rank-0 elliptic curves (any length L).

Setting (as in red_branches.py): N = f(k) = y^2, f the monic 0/1 pattern polynomial, f squarefree and reducible over Q, k >= 5.
For a sub-product A of the Q-factors of f with deg A = 4 and B = f / A (monic), all factors are positive at k >= 3 (Cauchy bound
|root| <= 2), so A(k) = d a^2 with d > 0 squarefree and d | rad(Res(A, B)) (a prime with odd exponent in A(k) also divides B(k),
hence gcd(A(k), B(k)), which divides Res(A, B)).
Branch d is CLOSED here if the genus-1 curve C_d: Y^2 = d A(X) has
  (1) a rational point (found by hyperellratpoints, height <= HMAX), so C_d is isomorphic to its Jacobian E_d = ellfromeqn(C_d);
  (2) rank E_d(Q) = 0: ellrank upper bound R = 0 (2-descent, unconditional), cross-checked by ellanalyticrank = 0;
  (3) #C_d(Q) = #E_d(Q)_tors: the points found (affine, both signs, plus the 2 points at infinity iff d is a square) are as many as
      the torsion order, so C_d(Q) is completely known;
  (4) no point of C_d(Q) has integral X >= 5.
Then A(k) = d a^2 has no solution with k >= 5. Session 25 addition: a branch with no rational point found is also CLOSED if
C_d has no Q_p point for some prime p | 2 d disc(A) (p-adic disc search, locally_soluble; undetermined discs count as soluble). A pattern is EXCLUDED if, for some degree-4 sub-product A, every branch d is closed.
Usage: quartic_branches.py L [patterns...]   (default: all reducible squarefree patterns of length L). HMAX = env QB_HMAX (1e4).
Negative control: env QB_KMIN=0 makes condition (4) 'no integral X >= 0'; then a pattern whose branch curve has an integral point
at X = 0 or 1 must NOT be excluded."""
import itertools
import os
import sys

import cypari2

pari = cypari2.Pari()
pari.allocatemem(10 ** 9)
L = int(sys.argv[1])
HMAX = int(os.environ.get("QB_HMAX", "10000"))
KMIN = int(os.environ.get("QB_KMIN", "5"))
pats = sys.argv[2:] or ["1" + format(i, f"0{L - 2}b") + "1" for i in range(2 ** (L - 2))]
x = pari("x")


def sqfree_divs(r):
    ps = [int(p) for p in pari.factor(abs(r))[0]] if abs(r) > 1 else []
    out = [1]
    for p in ps:
        out += [d * p for d in out]
    return sorted(out)


def _sq_unit(u, p):
    """u a p-adic unit given modulo p^m (m >= 1 for odd p, m >= 3 for p = 2): is it a square in Z_p?"""
    return (u % 8 == 1) if p == 2 else (pow(u % p, (p - 1) // 2, p) == 1)


def _disc_search(poly_int, p, root, emax):
    """Is there z in root + p^e0 Z_p ... with poly(z) a nonzero square in Q_p?  poly_int: integer coefficient list (highest
    first). Search tree over residues z mod p^e. Returns True (a Q_p point exists), False (none in these discs) or None
    (undetermined at depth emax). A disc z = r mod p^e is decided when v = v_p(P(r)) satisfies v + need <= e
    (need = 1 for odd p, 3 for p = 2): then v_p(P(z)) = v and P(z)/p^v = P(r)/p^v mod p^need for all z in the disc."""
    need = 3 if p == 2 else 1
    def P(z):
        r = 0
        for c in poly_int:
            r = r * z + c
        return r
    stack = [root]
    unknown = False
    while stack:
        r, e = stack.pop()
        val = P(r)
        if val != 0:
            v = 0
            while val % p == 0:
                val //= p
                v += 1
            if v + need <= e:
                if v % 2 == 0 and _sq_unit(val % (p ** need), p):
                    return True
                continue  # odd valuation or non-square unit part on the whole disc
        if e >= emax:
            unknown = True
            continue
        for t in range(p):
            stack.append((r + t * p ** e, e + 1))
    return None if unknown else False


def locally_soluble(Q, p, emax=None):
    """Does Y^2 = Q(X) (Q integral quartic, positive leading coefficient) have a Q_p point? Affine discs X in Z_p, and the
    discs at infinity X = 1/T, T in p Z_p (Y^2 = Q*(T) after scaling by T^4, Q*(T) = T^4 Q(1/T)). Returns False only if
    every disc is decided empty; undetermined discs count as soluble (conservative)."""
    emax = emax or (14 if p == 2 else 8)
    c = [int(pari.polcoef(Q, 4 - i)) for i in range(5)]
    aff = _disc_search(c, p, (0, 0), emax)
    if aff is not False:
        return True
    inf = _disc_search(list(reversed(c)), p, (0, 1), emax)  # T = 0 mod p
    return inf is not False


def local_bad_primes(Q):
    """primes where a genus-1 curve Y^2 = Q(X) can fail to have Q_p points: p | 2 * lead * disc(Q) (for other p the reduction is
    a smooth genus-1 curve with >= p + 1 - 2 sqrt(p) > 0 points, and Hensel lifts a smooth point)"""
    D = abs(int(pari.poldisc(Q))) * 2 * abs(int(pari.pollead(Q)))
    return [int(q) for q in pari.factor(D)[0]]


cache = {}


def branch(A, d):
    """returns (closed: bool, description)"""
    key = (str(A), d)
    if key in cache:
        return cache[key]
    Q = d * A
    pts = pari.hyperellratpoints(Q, HMAX)
    ninf = 2 if pari.issquare(d) else 0
    if len(pts) == 0 and ninf == 0:
        bad_p = [q for q in local_bad_primes(Q) if not locally_soluble(Q, q)]
        if bad_p:
            res = (True, f"d = {d}: locally insoluble at p = {bad_p[0]} (no Q_p point on Y^2 = d A(X))")
        else:
            res = (False, f"d = {d}: no rational point of height <= {HMAX} found, locally soluble at all bad p: OPEN")
    else:
        E = pari.ellinit(pari.ellfromeqn(pari(f"y^2 - ({Q})")))
        rk = pari.ellrank(E)
        tors = int(pari.elltors(E)[0])
        npts = len(pts) + ninf
        xs = sorted(set(str(P[0]) for P in pts), key=lambda s: (len(s), s))
        bad = [P for P in pts if str(pari.type(P[0])) == "t_INT" and int(P[0]) >= KMIN]  # str(): a Gen never equals a Python str
        if int(rk[1]) != 0:
            res = (False, f"d = {d}: rank bounds [{rk[0]}, {rk[1]}] (x found: {xs[:6]}): OPEN")
        else:
            an = int(pari.ellanalyticrank(E)[0])
            assert an == 0, f"ellrank says rank 0 but analytic rank {an}"
            if npts != tors:
                res = (False, f"d = {d}: rank 0 but {npts} points found vs #tors = {tors}: OPEN")
            elif bad:
                res = (False, f"d = {d}: rank 0, complete, but integral X >= {KMIN}: {[str(P[0]) for P in bad]}: SOLUTION")
            else:
                res = (True, f"d = {d}: rank 0 (ellrank [0, 0], analytic rank 0), C(Q) = {npts} points = #tors, x in {xs}")
    cache[key] = res
    return res


excluded = []
treated = []
for pat in pats:
    n = len(pat) - 1
    f = sum(int(c) * x ** (n - i) for i, c in enumerate(pat))
    if pari.poldegree(pari.gcd(f, pari.deriv(f))) > 0:
        continue  # singular: not treated here
    fa = pari.factor(f)
    facs = [fa[0][i] for i in range(int(pari.matsize(fa)[0]))]
    if len(facs) < 2:
        continue
    subs = set()
    for r in range(1, len(facs)):
        for comb in itertools.combinations(range(len(facs)), r):
            A = pari(1)
            for i in comb:
                A *= facs[i]
            if int(pari.poldegree(A)) == 4:
                subs.add(str(A))
    if not subs:
        continue
    treated.append(pat)
    lines = []
    closed_by = None
    for As in sorted(subs):
        A = pari(As)
        R = pari.polresultant(A, f / A)
        rs = [branch(A, d) for d in sqfree_divs(R)]
        lines.append(f"  A = {A} (Res = {R}): " + "; ".join(t for _, t in rs))
        if all(c for c, _ in rs) and closed_by is None:
            closed_by = As
    print(f"pattern {pat}: {'EXCLUDED via A = ' + closed_by if closed_by else 'not closed'}")
    for ln in lines:
        print(ln)
    if closed_by:
        excluded.append(pat)
    sys.stdout.flush()
print(f"=> L = {L}: patterns with a degree-4 sub-product: {len(treated)}; EXCLUDED (all branches of one A closed, KMIN = {KMIN}): "
      f"{len(excluded)}: {excluded}")
