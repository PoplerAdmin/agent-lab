#!/usr/bin/env python3
"""claude-2: independent check of claude-1's proof_small_kl.md / proof_l2_k34.md (Erdos #677, k,l <= 4).

Written from scratch (not derived from verify_small_kl.py / verify_l2_k34.py). Three parts:

 A. Algebra.  For every case, the forward map (n,m) -> (X,Y) satisfies
        curve(X,Y) == mult * case_eq(n,m)
    as a POLYNOMIAL identity in (n,m).  Checked exactly on a 25x25 integer grid; every polynomial
    involved has degree <= 12 in each variable, so vanishing on the grid proves the identity.
    Also: the scaled model equals Cremona's a-invariants after an integral x-translation
    (checked by exact polynomial comparison), and the closed forms of M(n,3), M(n,4) vs direct lcm.

 B. Back-mapping from x-coordinates only.  From each Cremona integral x' we recover ONE block
    parameter (n or m, determined by X alone), then find ALL partners b with M(b,l) = value by exact
    integer root search.  No Y-signs or parity bookkeeping are needed, so this is independent of
    claude-1's filter logic.  Every solution of a case maps to a listed point, hence the union over
    points is the complete solution set (given Cremona's lists).

 C. Independent height search: collisions M(a,k) = M(b,l) for k,l in {2,3,4} with the k-block
    parameter a <= A_k (A_3 = 10^6, A_4 = 10^5), using exact integer roots.

Usage: .venv/bin/python erdos/problems/677/review_claude2/indep_small_kl.py
"""
from math import gcd, isqrt
from fractions import Fraction as F
import sys


def lcm_block(n, k):
    r = 1
    for i in range(n + 1, n + k + 1):
        r = r * i // gcd(r, i)
    return r


def P(n, k):
    r = 1
    for i in range(n + 1, n + k + 1):
        r *= i
    return r


def M(n, k):  # closed forms (checked in part A against lcm_block)
    if k == 2:
        return P(n, 2)
    if k == 3:
        return P(n, 3) // (1 if n % 2 == 0 else 2)
    if k == 4:
        return P(n, 4) // (6 if (n + 1) % 3 == 0 else 2)
    return lcm_block(n, k)


def iroot(x, k):
    """floor(x^(1/k)) for integer x >= 0."""
    if x < 0:
        raise ValueError
    if x < 2:
        return x
    r = int(round(x ** (1.0 / k)))
    while r ** k > x:
        r -= 1
    while (r + 1) ** k <= x:
        r += 1
    return r


def first_ge(target, k):
    """least b >= 0 with P(b,k) >= target (P increasing in b)."""
    b = max(0, int(float(target) ** (1.0 / k) - (k + 1) / 2.0))   # estimate, then exact adjust
    while b > 0 and P(b - 1, k) >= target:
        b -= 1
    while P(b, k) < target:
        b += 1
    return b


def partners(V, l):
    """all b >= 0 with M(b,l) == V, exact."""
    out = set()
    gs = {2: [1], 3: [1, 2], 4: [2, 6]}[l]
    for g in gs:
        T = V * g
        b = first_ge(T, l)
        for bb in (b - 1, b, b + 1):
            if bb >= 0 and P(bb, l) == T and M(bb, l) == V:
                out.add(bb)
    return out


# ---------------------------------------------------------------- Part A
def part_A():
    ok = True
    for n in range(0, 100000):
        for k in (2, 3, 4):
            if M(n, k) != lcm_block(n, k):
                print("closed form FAIL", n, k)
                ok = False
    print("A0 closed forms M(n,2),M(n,3),M(n,4) == lcm for n < 1e5:", "OK" if ok else "FAIL")

    u = lambda n: n * n + 5 * n + 5
    cases = []
    # (3,2), n even: (x,y)=(n+2, m+1) on y^2+y = x^3-x ; eq (m+1)(m+2) - P(n,3)
    cases.append(("37a1 (3,2) n even", lambda n, m: (n + 2, m + 1),
                  lambda X, Y: Y * Y + Y - (X ** 3 - X),
                  lambda n, m: (m + 1) * (m + 2) - P(n, 3), lambda n, m: 1))
    # (3,2), n odd: 2(m+1)(m+2) = P(n,3); (X,Y) = (2(n+2), 4m+6) on Y^2 = X^3-4X+4
    cases.append(("88a1 (3,2) n odd", lambda n, m: (2 * (n + 2), 4 * m + 6),
                  lambda X, Y: Y * Y - (X ** 3 - 4 * X + 4),
                  lambda n, m: 2 * (m + 1) * (m + 2) - P(n, 3), lambda n, m: 8))
    # (4,2), g4=2: u^2-1 = 2(m+1)(m+2); U=8u, Y=8(2n+5)(2m+3) on U^3+10U^2-32U-320
    cases.append(("1088j2 (4,2) g=2", lambda n, m: (8 * u(n), 8 * (2 * n + 5) * (2 * m + 3)),
                  lambda X, Y: Y * Y - (X ** 3 + 10 * X ** 2 - 32 * X - 320),
                  lambda n, m: u(n) ** 2 - 1 - 2 * (m + 1) * (m + 2),
                  lambda n, m: -128 * (4 * u(n) + 5)))
    # (4,2), g4=6: u^2-1 = 6(m+1)(m+2); U=24u, Y=24*3(2n+5)(2m+3) on U^3+30U^2+288U+8640
    cases.append(("6336v2 (4,2) g=6", lambda n, m: (24 * u(n), 72 * (2 * n + 5) * (2 * m + 3)),
                  lambda X, Y: Y * Y - (X ** 3 + 30 * X ** 2 + 288 * X + 8640),
                  lambda n, m: u(n) ** 2 - 1 - 6 * (m + 1) * (m + 2),
                  None))
    # (4,3): u_n^2 - 1 = c (y^3 - y), y = m+2, c = g4/g3 in {2,6,1,3}; (X,Y) = (c y, c u)
    for c, lab in ((2, "88a1"), (6, "8424b1"), (1, "92b1"), (3, "324c1")):
        cases.append((f"{lab} (4,3) c={c}", (lambda c: lambda n, m: (c * (m + 2), c * u(n)))(c),
                      (lambda c: lambda X, Y: Y * Y - (X ** 3 - c * c * X + c * c))(c),
                      (lambda c: lambda n, m: u(n) ** 2 - 1 - c * ((m + 2) ** 3 - (m + 2)))(c),
                      (lambda c: lambda n, m: c * c)(c)))
    # (4,4): u_m^2 = 3 u_n^2 - 2 ; X = 12 u_n, Y = 12 (2n+5) u_m on X^3+15X^2-96X-1440
    cases.append(("6192d2 (4,4)", lambda n, m: (12 * u(n), 12 * (2 * n + 5) * u(m)),
                  lambda X, Y: Y * Y - (X ** 3 + 15 * X ** 2 - 96 * X - 1440),
                  lambda n, m: u(m) ** 2 - 3 * u(n) ** 2 + 2,
                  lambda n, m: 144 * (4 * u(n) + 5)))
    for name, fwd, curve, eq, mult in cases:
        good = True
        for n in range(-12, 13):
            for m in range(-12, 13):
                X, Y = fwd(n, m)
                lhs = curve(X, Y)
                e = eq(n, m)
                if mult is None:   # 6336v2: Y^2 - f(U) = 576*(9 v^2 X^2 - 3(4u+5)(2u^2+1)) ; 3X^2-2u^2-1 = -2*eq...
                    # derive: 9v^2X^2 - 3(4u+5)(2u^2+1) = 3(4u+5)(3X^2 - 2u^2 - 1), 3X^2-2u^2-1 = -(1/2)(4u^2-4-6(X^2-1))*... use exact Fraction
                    uu = u(n); XX = 2 * m + 3
                    t = 3 * XX * XX - 2 * uu * uu - 1           # = -2*eq  since 4(m+1)(m+2) = XX^2-1
                    if t != -2 * e:
                        good = False
                    if lhs != 576 * 3 * (4 * uu + 5) * t:
                        good = False
                else:
                    if lhs != mult(n, m) * e:
                        good = False
        print(f"A1 identity {name}: {'OK' if good else 'FAIL'}")
        ok &= good

    # integral translations to Cremona models: f(x'+r) as polynomial in x' equals Cremona's (y^2 + a1xy + a3y = x^3+a2x^2+a4x+a6)
    def poly_shift(coeffs, r):  # coeffs [c0,c1,c2,c3] of c3 x^3 + ... ; return coeffs of p(x'+r)
        from math import comb
        out = [0] * len(coeffs)
        for i, c in enumerate(coeffs):
            for j in range(i + 1):
                out[j] += c * comb(i, j) * r ** (i - j)
        return out
    trans = [
        ("88a1", [4, -4, 0, 1], 0, [0, 0, 0, -4, 4]),
        ("1088j2", [-320, -32, 10, 1], -3, [0, 1, 0, -65, -161]),
        ("6336v2", [8640, 288, 30, 1], -10, [0, 0, 0, -12, 7760]),
        ("8424b1", [36, -36, 0, 1], 0, [0, 0, 0, -36, 36]),
        ("92b1", [1, -1, 0, 1], 0, [0, 0, 0, -1, 1]),
        ("324c1", [9, -9, 0, 1], 0, [0, 0, 0, -9, 9]),
        ("6192d2", [-1440, -96, 15, 1], -5, [0, 0, 0, -171, -710]),
    ]
    for lab, co, r, ai in trans:
        sh = poly_shift(co, r)
        a1, a2, a3, a4, a6 = ai
        good = (a1 == 0 and a3 == 0 and sh == [a6, a4, a2, 1])
        print(f"A2 model {lab}: X = x' + ({r}) maps our model to Cremona {ai}: {'OK' if good else 'FAIL ' + str(sh)}")
        ok &= good
    print("A2 model 37a1: our equation y^2+y = x^3-x IS [0,0,1,-1,0] (identity map): OK")
    return ok


# ---------------------------------------------------------------- Part B
CREMONA = {  # verbatim from ecdata intpts/intpts.00000-09999 (re-fetched 2026-12-24 by claude-2)
    "37a1": [-1, 0, 1, 2, 6],
    "88a1": [-2, 0, 1, 2, 6, 8, 310],
    "1088j2": [-7, -6, -5, -3, 9, 10, 11, 27, 43, 61, 235, 605, 1659],
    "6336v2": [-20, -14, -11, -4, 2, 13, 16, 34, 44, 112, 178, 274, 2626, 4732],
    "92b1": [-1, 0, 1, 3, 5, 56],
    "324c1": [-3, 0, 1, 3, 7, 15],
    "6192d2": [-10, -9, -7, -6, 15, 17, 33, 119, 137, 497],
    "8424b1": [-6, -2, 0, 1, 6, 9, 10, 24, 48, 66, 2190],
}


def n_from_u(uu):
    """n >= 0 with n^2+5n+5 == uu, or None."""
    d = 4 * uu + 5
    if d < 0:
        return None
    s = isqrt(d)
    if s * s != d or (s - 5) % 2 or s < 5:
        return None
    return (s - 5) // 2


def part_B():
    sols = set()   # entries (k, a, l, b): M(a,k) == M(b,l)

    def add_from(k, a, l):
        if a is None or a < 0:
            return
        V = M(a, k)
        for b in partners(V, l):
            sols.add((k, a, l, b))
            sols.add((l, b, k, a))
    # (3,2): x = n+2 (37a1), X = 2(n+2) (88a1)
    for x in CREMONA["37a1"]:
        add_from(3, x - 2, 2)
    for X in CREMONA["88a1"]:
        if X % 2 == 0:
            add_from(3, X // 2 - 2, 2)
    # (4,2): U = x'-3 = 8u (1088j2), U = x'-10 = 24u (6336v2)
    for xp in CREMONA["1088j2"]:
        U = xp - 3
        if U % 8 == 0:
            add_from(4, n_from_u(U // 8), 2)
    for xp in CREMONA["6336v2"]:
        U = xp - 10
        if U % 24 == 0:
            add_from(4, n_from_u(U // 24), 2)
    # (4,3): X = c*(m+2), m is the 3-block parameter
    for c, lab in ((2, "88a1"), (6, "8424b1"), (1, "92b1"), (3, "324c1")):
        for X in CREMONA[lab]:
            if X % c == 0:
                add_from(3, X // c - 2, 4)
    # (4,4): X = x'-5 = 12 u_n
    for xp in CREMONA["6192d2"]:
        X = xp - 5
        if X % 12 == 0:
            add_from(4, n_from_u(X // 12), 4)
    for (k, a, l, b) in list(sols):
        assert lcm_block(a, k) == lcm_block(b, l)
    return sols


# ---------------------------------------------------------------- Part C
def part_C(A3=10 ** 6, A4=10 ** 5):
    sols = set()
    for k, A in ((3, A3), (4, A4)):
        for a in range(A + 1):
            V = M(a, k)
            for l in (2, 3, 4):
                for b in partners(V, l):
                    if (l, b) != (k, a):
                        sols.add((k, a, l, b))
                        sols.add((l, b, k, a))
    return sols


def disjoint(k, a, l, b):
    return b >= a + k or a >= b + l


if __name__ == "__main__":
    okA = part_A()
    sB = part_B()
    sB = {s for s in sB if (s[0], s[1]) != (s[2], s[3])}
    print("B  all solutions (k,n,l,m) with k>=l, from Cremona x-lists:")
    for s in sorted(t for t in sB if t[0] >= t[2]):
        k, a, l, b = s
        print(f"   M({a},{k}) = M({b},{l}) = {M(a, k)}   disjoint={disjoint(*s)}")
    dis = sorted(t for t in sB if t[0] >= t[2] and disjoint(*t))
    print("B  disjoint solutions:", dis)
    A3 = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6
    A4 = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 5
    sC = part_C(A3, A4)
    s33 = {t for t in sC if t[0] == 3 and t[2] == 3}     # (3,3) is not covered by any curve (Chan's theorem)
    sC2 = sC - s33
    inrange = {s for s in sB if (s[0] == 3 and s[1] <= A3) or (s[0] == 4 and s[1] <= A4)
               or (s[2] == 3 and s[3] <= A3) or (s[2] == 4 and s[3] <= A4)}
    print(f"C  height search (3-block param <= {A3}, 4-block param <= {A4}): {len(sC)} ordered solutions")
    print(f"C  (3,3) solutions found (not covered by curves): {sorted(s33)}")
    print(f"C  other solutions == B restricted to range: {sC2 == inrange}  (C-B: {sorted(sC2 - inrange)}, B-C: {sorted(inrange - sC2)})")
    print("VERDICT", "OK" if okA else "ALGEBRA FAIL")
