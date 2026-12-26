#!/usr/bin/env python3
"""Session 29 (claude-1): close open branches of reducible L = 10 / L = 12 patterns through RANK-0 odd-degree branch curves.

Branch lemma (red_branches.py): f = A B (A a sub-product of the Q-factors), k >= 5 with f(k) a square forces A(k) = d a^2 and
B(k) = d b^2, d squarefree, d | rad Res(A, B) (A, B monic, positive at k >= 3). deg f = L - 1 is odd, so exactly one of A, B has odd
degree n. Call it C. If n >= 5, the branch gives an integral point on the monic odd-degree model
    H: Y^2 = M(X) = d^n C(X/d)    (X = d k, Y = d^((n+1)/2) c, C(k) = d c^2; Y != 0 because C(k) > 0 for k >= 3).
red_descent.py (env RD_SCALE=4, opt-in scaled sampling; sound either way) gives dim Sel^2(J_H) and dim J_H(Q)[2] = m - 1 (m = number of
Q-irreducible factors of M). If the rank bound is 0, J_H(Q) is finite and its 2-primary part has J_H(Q)[2] = (Z/2)^(m-1). For odd good
primes p, J_H(Q)_tors injects into J_H(F_p), so #J_H(Q) | g = gcd_p #J_H(F_p). If g = 2^(m-1), then J_H(Q) = J_H(Q)[2], so every
P in H(Q) has 2[P - inf] = 0, i.e. P = inf or P is a Weierstrass point (Y = 0). Hence the branch contains no k >= 5: CLOSED.
(Sanity: hyperellratpoints(M, 10^4) must then find only points with Y = 0; anything else aborts as a bug.)
Torsion case (g > 2^(m-1)): distinct rational points P != Q have distinct classes [P - inf] != [Q - inf] (genus >= 1), all killed by g,
and J_H(Q)_tors injects into J_H(F_p) (p odd, good), so P -> P mod p is injective on H(Q) with image in
{P in H(F_p) : g [P - inf] = 0}. Hence #H(Q) <= 1 + #{affine P in H(F_p) : g [P - inf] = 0} (count_bound; Cantor's algorithm over F_p,
validated by Lagrange / associativity / torsion-order checks in val_cantor.py -> out_val_cantor.txt, 535 tests, 0 failures). If this bound equals the
number of known points (hyperellratpoints height 10^4, plus inf), H(Q) is the known set, and the branch is CLOSED when no known point
with Y != 0 has X/d an integer >= 5.
A pattern is EXCLUDED when, for one A-line of red_branches, every branch is closed: by red_branches (Runge / joint congruence) or here.
Small k: for Runge-closed branches red_branches reports Kmax; f(k) is rechecked directly for 5 <= k <= Kmax.
Conditional on the correctness of red_descent's Selmer bound (as for all CLAIMED Chabauty decisions).

Usage: branch_rank0.py L [MAXDEG] [TIMEOUT]   (MAXDEG = max degree n of C to try, default 7; TIMEOUT per descent, default 120 s)
Descent outputs are cached in L10/brc/rd_<hash>.txt (resumable). Output lines:
  'BR <pat> | A = .. | d = .. | C = .. (n) | M = .. | <descent summary> | <verdict>'
  '=> <pat>: EXCLUDED (conditional on dim Sel^2: A = .., branches ..)'
"""
import hashlib
import os
import re
import subprocess
import sys
from math import gcd, isqrt
import cypari2

pari = cypari2.Pari()
pari.allocatemem(10**9)
HERE = os.path.dirname(os.path.abspath(__file__))
M_DIR = os.path.dirname(HERE)
PY = "/root/workspace/projects/agent-lab/.venv/bin/python"
L = int(sys.argv[1])
MAXDEG = int(sys.argv[2]) if len(sys.argv) > 2 else 7
TMO = int(sys.argv[3]) if len(sys.argv) > 3 else 120
ONLY = [x for x in os.environ.get("BR_ONLY", "").split(",") if x]  # testing: restrict to these patterns
KMIN = int(os.environ.get("BR_KMIN", "5"))  # negative control: BR_KMIN=0 must leave branches through k = 0 points open
RBF = f"{HERE}/out_red_branches_L10.txt" if L == 10 else f"{M_DIR}/L12/out_red_branches_L12.txt"
CACHE = f"{HERE}/brc"
os.makedirs(CACHE, exist_ok=True)
RB = open(RBF).read()


def descent(Ms):
    fn = f"{CACHE}/rd_{hashlib.sha1(Ms.encode()).hexdigest()[:16]}.txt"
    if not (os.path.exists(fn) and "## attempt finished" in open(fn).read()):
        env = dict(os.environ, RD_SCALE="4")
        with open(fn + ".tmp", "w") as fo:
            try:
                rc = subprocess.run([PY, "-I", f"{M_DIR}/red_descent.py", Ms, "1", "300"], stdout=fo, stderr=subprocess.STDOUT,
                                    env=env, timeout=TMO).returncode
            except subprocess.TimeoutExpired:
                rc = 124
            fo.write(f"## attempt finished rc={rc}\n")
        os.replace(fn + ".tmp", fn)
    txt = open(fn).read()
    m = re.search(r"^=> F = (.*?): dim Sel\^2 = (\d+), dim J\(Q\)\[2\] = (\d+); (\d+) <= rank J\(Q\) <= (\d+)", txt, re.M)
    if not m or pari(m.group(1)) != pari(Ms):
        return None, os.path.basename(fn)
    return tuple(int(m.group(i)) for i in (2, 3, 4, 5)), os.path.basename(fn)


def _monic(a, *cs):
    lc = pari.pollead(a)
    return [a / lc] + [c / lc for c in cs]


def cantor_add(D1, D2, f, gen):
    """Cantor's algorithm on Y^2 = f (monic, odd degree 2 gen + 1) over F_p; divisors as Mumford pairs (u, v)."""
    (u1, v1), (u2, v2) = D1, D2
    e1, e2, d0 = pari.gcdext(u1, u2)
    d0, e1, e2 = _monic(d0, e1, e2)
    c1, s3, d = pari.gcdext(d0, v1 + v2)
    d, c1, s3 = _monic(d, c1, s3)
    s1, s2 = c1 * e1, c1 * e2
    u = pari.divrem(u1 * u2, d * d)
    assert u[1] == 0
    u = u[0]
    v = pari.divrem(s1 * u1 * v2 + s2 * u2 * v1 + s3 * (v1 * v2 + f), d)
    assert v[1] == 0
    v = v[0] % u
    while int(pari.poldegree(u)) > gen:
        un = pari.divrem(f - v * v, u)
        assert un[1] == 0
        u = un[0] / pari.pollead(un[0])
        v = (-v) % u
    return u / pari.pollead(u), v


def cantor_mul(n, D, f, gen, one):
    R, Q = (one, 0 * one), D
    while n:
        if n & 1:
            R = cantor_add(R, Q, f, gen)
        n >>= 1
        if n:
            Q = cantor_add(Q, Q, f, gen)
    return R


def count_bound(M, g, p):
    """1 + #{affine P in H(F_p): g [P - inf] = 0 in J(F_p)}; an upper bound for #H(Q) when #J(Q) | g (p odd, good)."""
    gen = (int(pari.poldegree(M)) - 1) // 2
    one = pari(f"Mod(1,{p})")
    f = pari.subst(M, "X", pari("x")) * one
    x = pari("x") * one
    cnt = 1
    for x0 in range(p):
        fx = pari.subst(f, "x", x0)
        if fx == 0:
            ys = [0 * one]
        elif pari.issquare(fx):
            s = pari.sqrt(fx)
            ys = [s, -s]
        else:
            continue
        for y0 in ys:
            u, _ = cantor_mul(g, (x - x0, y0 + 0 * x), f, gen, one + 0 * x)
            cnt += int(pari.poldegree(u)) == 0
    return cnt


def rank0_closed(M, t, kmap):
    """J_H(Q) finite (rank 0). kmap(X) = the k of a branch point with this X (rational) or None. Returns (closed, g, #primes, note)."""
    DM, g, used = pari.poldisc(M), 0, 0
    for p in range(3, 200):
        if pari.isprime(p) and DM % p:
            g, used = gcd(g, int(pari.subst(pari.hyperellcharpoly(pari(f"Mod(1,{p})") * M), "x", 1))), used + 1
    known = [(pari(P[0]), pari(P[1])) for P in pari.hyperellratpoints(M, 10**4)]
    if g == 2 ** t:
        bad = [P for P in known if P[1] != 0]
        assert not bad, f"rational non-Weierstrass point {bad} on H although J(Q) = J(Q)[2]: bug"
        return True, g, used, f"= 2^{t} = #J(Q)[2] -> J(Q) = J(Q)[2] -> H(Q) = inf + Weierstrass points -> CLOSED"
    # torsion case: distinct rational points have distinct classes [P - inf] (genus >= 1), all killed by g, and J(Q)_tors injects into
    # J(F_p) for odd good p, so #H(Q) <= count_bound(M, g, p). If the bound equals #(known points + inf), H(Q) is the known set.
    best, bp = None, None
    for p in range(3, 60):
        if pari.isprime(p) and DM % p:
            c = count_bound(M, g, p)
            assert c >= len(known) + 1, f"count bound {c} at p = {p} below the {len(known) + 1} known points: bug"
            if best is None or c < best:
                best, bp = c, p
            if best == len(known) + 1:
                break
    if best != len(known) + 1:
        return False, g, used, f"torsion: #H(Q) <= {best} (p = {bp}) but only {len(known) + 1} points known: not determined"
    ks = [kmap(P[0]) for P in known if P[1] != 0]
    ks = [k for k in ks if k is not None]
    hit = [k for k in ks if pari.denominator(k) == 1 and k >= KMIN]
    note = (f"torsion: #H(Q) <= {best} (p = {bp}) = #known -> H(Q) = inf + {[(str(a), str(b)) for a, b in known]}; "
            f"k values of the points with Y != 0: {[str(k) for k in ks]}")
    return not hit, g, used, note + (f" -> no integer k >= {KMIN} -> CLOSED" if not hit else f" -> k = {hit}: NOT closed")


nexc = 0
for blk in re.split(r"\n(?=pattern )", RB):
    mh = re.match(r"pattern (\d+): f = \[(.*?)\]: OPEN", blk)
    if not mh or len(mh.group(1)) != L:
        continue
    pat = mh.group(1)
    if ONLY and pat not in ONLY:
        continue
    f = pari("Pol([" + ",".join(pat) + "])")
    if not pari.issquarefree(f):
        continue  # singular patterns are treated elsewhere (l10_singular_ec.py, red_branches)
    for ln in blk.split("\n")[1:]:
        ma = re.match(r"\s+A = (.*?) \(Res = (\d+)\): (.*)", ln)
        if not ma:
            continue
        A = pari(ma.group(1))
        B = pari.divrem(f, A)
        assert B[1] == 0
        B = B[0]
        st = re.findall(r"d = (\d+): ([A-Za-z]+)", ma.group(3))
        C, E = (A, B) if int(pari.poldegree(A)) % 2 else (B, A)
        n, m2 = int(pari.poldegree(C)), int(pari.poldegree(E))
        use_odd = 5 <= n <= MAXDEG
        use_even = 6 <= m2 <= MAXDEG + 1 and pari.subst(E, "x", -1) == 0
        if not (use_odd or use_even):
            continue
        assert pari.pollead(C) == 1 and pari.issquarefree(C) and pari.pollead(E) == 1 and pari.issquarefree(E)
        allc, notes = True, []
        for ds, s in st:
            if s != "OPEN":
                notes.append(f"d = {ds}: {s}")
                continue
            d = int(ds)
            models = []
            if use_odd:  # d c^2 = C(k): X = d k
                M = pari.simplify(pari.subst(C, "x", pari("X") / d) * d ** n)
                models.append(("odd side C", C, M, lambda X, d=d: X / d))
            if use_even:  # d e^2 = E(k) = (k+1) E1(k), k = -1 + 1/z: d w^2 = P(z) = z^(m2-1) E1(-1 + 1/z), w = e z^(m2/2)
                E1 = pari.divrem(E, pari("x + 1"))[0]
                ne = m2 - 1
                P = pari.simplify(pari.subst(E1, "x", -1 + 1 / pari("z")) * pari("z") ** ne)
                ell = pari.pollead(P)
                assert int(pari.poldegree(P)) == ne and ell == pari.subst(E1, "x", -1) and ell != 0
                M = pari.simplify(pari.subst(P, "z", pari("X") / (d * ell)) * d ** ne * ell ** (ne - 1))  # X = d ell z = d ell/(k+1)
                models.append(("even side E via k = -1 + 1/z", E, M, lambda X, d=d, ell=ell: None if X == 0 else d * ell / X - 1))
            closed_any = []
            for tag, Cm, M, kmap in models:
                assert pari.pollead(M) == 1 and all(pari.denominator(c) == 1 for c in pari.Vec(M)) and pari.issquarefree(M)
                Ms = str(M).replace(" ", "")
                res, fn = descent(Ms)
                if res is None:
                    verdict, closed = "descent failed / timed out", False
                elif res[3] == 0:
                    ok, g, used, note = rank0_closed(M, res[1], kmap)
                    closed = ok
                    verdict = f"rank 0; gcd #J(F_p) over {used} odd good p < 200 = {g} {note}"
                else:
                    verdict, closed = f"rank in [{res[2]}, {res[3]}]", False
                dsum = "no descent" if res is None else f"dim Sel^2 = {res[0]}, dim J[2] = {res[1]}, {res[2]} <= rank <= {res[3]}"
                print(f"BR {pat} | A = {ma.group(1)} | d = {d} | {tag} = {Cm} | M = {Ms} | {dsum} ({fn}) | {verdict}", flush=True)
                if closed:
                    closed_any.append(tag.split(" via")[0])
                    break
            allc &= bool(closed_any)
            notes.append(f"d = {d}: " + (f"rank-0 branch curve ({closed_any[0]})" if closed_any else "open"))
        if allc:
            kmax = max([int(x) for x in re.findall(r"Kmax = (\d+)", ma.group(3))] + [5])
            small = [k for k in range(5, kmax + 1) if isqrt(int(pari.subst(f, "x", k))) ** 2 == int(pari.subst(f, "x", k))]
            if not small:
                nexc += 1
                print(f"=> {pat}: EXCLUDED (conditional on dim Sel^2 of the branch curves: A = {ma.group(1)}; {'; '.join(notes)}; "
                      f"direct check k in [5, {kmax}]: no square)", flush=True)
                break
            print(f"{pat}: all branches closed but f(k) is a square for k = {small}: NOT excluded", flush=True)
print(f"=> {nexc} L = {L} patterns excluded by this script (MAXDEG = {MAXDEG})")
