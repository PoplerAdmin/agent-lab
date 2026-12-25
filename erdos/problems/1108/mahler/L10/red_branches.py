#!/usr/bin/env python3
"""Mahler variant of #1108 (claude-1, session 23): close REDUCIBLE digit patterns by elementary branch arguments, any length.
Setting: N = f(k) with f the monic 0/1 pattern polynomial, k >= 5, f(k) = y^2, f squarefree and reducible over Q.
For a sub-product A of the Q-factors (B = f/A, both monic in Z[x]): every complex root of f has |r| <= 2 (Cauchy), so every monic
factor is positive at k >= 3. gcd(A(k), B(k)) divides R = Res(A, B), and since A(k) B(k) is a square, A(k) = d a^2 and B(k) = d b^2
with d > 0 squarefree, d | rad(R) (proof: a prime with odd exponent in A(k) has odd exponent in B(k), so it divides the gcd).
A branch d is CLOSED (no k >= 5 in it) if
  (R) d = 1 and deg A = 2m is even: Runge squeeze. P = s Q with Q the polynomial part of sqrt(A) (monic, degree m, coefficients in
      Z[1/2]), s = lcm of their denominators, S = s^2 A - P^2 (deg S <= m - 1, S != 0 since A is squarefree of positive degree).
      For k >= K1 = floor(sum_{i<m} |Q_i| + (sum |S_i| + 1)/(2 s)) + 2: P(k) > 0 and |S(k)| < 2 P(k) - 1, so s^2 A(k) lies strictly
      between (P(k) - 1)^2 and (P(k) + 1)^2, hence is a square only if S(k) = 0, which needs k <= 1 + max|S_i|/|lead S|.
      Every k in [5, Kmax] (Kmax = max of these bounds) is tested directly: f(k) square?
      [Bound check: for k >= 1, Q(k) >= k^m - (sum_{i<m} |Q_i|) k^(m-1) and |S(k)| <= (sum |S_i|) k^(m-1); so 2P(k) - 1 - |S(k)| >=
      k^(m-1) (2 s k - 2 s sum|Q_i| - sum|S_i|) - 1 > 0 once 2 s (k - sum|Q_i|) > sum|S_i| + 1.]
  (C) joint congruence obstruction: for some modulus M there is no k mod M with A(k) in d (Z/M)^2 and B(k) in d (Z/M)^2.
Singular patterns (session 23): f = h^2 r, r = odd-multiplicity part; the analysis runs on r (f(k) square iff r(k) square).
A pattern is EXCLUDED (no k >= 5) if for SOME sub-product A every branch d is closed, and the direct test over k in [5, Kmax] finds no
square. Prints per-pattern details. Usage: red_branches.py L [pattern ...]   (default: all reducible patterns of length L)
"""
import itertools
import sys
from fractions import Fraction as Fr
from math import isqrt, lcm
import cypari2

pari = cypari2.Pari()
MODS = [8, 16, 32, 64, 128, 9, 27, 81, 5, 25, 125, 7, 49, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 48, 80, 112, 144, 45, 63, 176]


def is_sq(n):
    return n >= 0 and isqrt(n) ** 2 == n


def ev(c, k):  # c[i] = coefficient of x^i
    return sum(ci * k ** i for i, ci in enumerate(c))


def coeffs(pol):
    d = int(pari.poldegree(pol))
    return [int(pari.polcoef(pol, i, "x")) for i in range(d + 1)]


def runge(A):
    """A: integer coefficient list (monic, even degree 2m). Returns (Kmax, description)."""
    n = len(A) - 1
    m = n // 2
    Q = [Fr(0)] * m + [Fr(1)]
    # polynomial part of sqrt(A): match coefficients of x^(2m-1) .. x^m
    for j in range(m - 1, -1, -1):
        # coefficient of x^(m + j) in Q^2 must equal A[m + j]
        acc = sum(Q[a] * Q[m + j - a] for a in range(j + 1, m + 1) if 0 <= m + j - a <= m)
        Q[j] = (Fr(A[m + j]) - acc) / 2
    s = 1
    for q in Q:
        s = lcm(s, q.denominator)
    P = [int(q * s) for q in Q]
    assert all(q * s == int(q * s) for q in Q)
    Sx = [s * s * a for a in A]
    for a in range(m + 1):
        for b in range(m + 1):
            Sx[a + b] -= P[a] * P[b]
    assert all(c == 0 for c in Sx[m:]), Sx
    S = Sx[:m]
    assert any(S), "S = 0"
    sumQ = sum(abs(q) for q in Q[:m])
    K1 = int(sumQ + Fr(sum(abs(c) for c in S) + 1, 2 * s)) + 2
    top = max(i for i in range(m) if S[i] != 0)
    cauchy = (1 + max(abs(c) for c in S[:top]) // abs(S[top])) if top > 0 else 0
    return max(K1, cauchy + 2, 5), f"s = {s}, P = {P[::-1]}, S = {S[::-1]}, K1 = {K1}"


def joint_obstruction(A, B, d):
    for M in MODS:
        dsq = {(d * a * a) % M for a in range(M)}
        if not any(ev(A, k) % M in dsq and ev(B, k) % M in dsq for k in range(M)):
            return M
    return None


KMIN = int(__import__("os").environ.get("RB_KMIN", "5"))  # negative-control mode: RB_KMIN=3 (the arguments hold for k >= 3)
L = int(sys.argv[1])
pats = sys.argv[2:] or ["1" + "".join(map(str, a)) + "1" for a in itertools.product([0, 1], repeat=L - 2)]
closed, open_ = [], []
for pat in pats:
    f = pari("+".join(f"x^{L - 1 - i}" for i, c in enumerate(pat) if c == "1"))
    fa = pari.factor(f)
    fc = coeffs(f)  # the direct check always uses the full pattern polynomial f
    sing = pari.poldisc(f) == 0
    if sing:
        # f = h^2 r with r = product of the factors of odd multiplicity; h(k) != 0 for k >= 5 (roots |r| <= 2), so f(k) is a
        # square iff r(k) is. Run the branch analysis on r (monic, its roots are roots of f, so the positivity argument holds).
        r = pari(1)
        for i in range(int(pari.matsize(fa)[0])):
            if int(fa[1][i]) % 2:
                r = r * fa[0][i]
        f = r
        fa = pari.factor(f)
    gs = [fa[0][i] for i in range(int(pari.matsize(fa)[0]))]
    if len(gs) == 1 and not sing:
        continue
    if len(gs) == 1 or int(pari.poldegree(f)) == 0:
        # r irreducible (or constant): if deg r is even, Runge on r itself closes d = 1, the only branch
        if int(pari.poldegree(f)) % 2 == 0 and int(pari.poldegree(f)) > 0:
            K, desc = runge(coeffs(f))
            small = [k for k in range(KMIN, K + 1) if is_sq(ev(fc, k))]
            (closed if not small else open_).append(pat)
            print(f"pattern {pat} (singular; r = {f}): {'EXCLUDED' if not small else 'SOLUTIONS ' + str(small)} (Runge on r: {desc})")
        else:
            open_.append(pat)
            print(f"pattern {pat} (singular; r = {f}): OPEN (r irreducible of odd degree or constant)")
        continue
    if sing:
        print(f"  (singular pattern: f = h^2 r, analysing r = {pari.factor(f)})")
    best = None
    lines = []
    for r in range(1, len(gs)):
        for sub in itertools.combinations(range(len(gs)), r):
            Ap = pari(1)
            for i in sub:
                Ap = Ap * gs[i]
            Bp = f / Ap
            A, B = coeffs(Ap), coeffs(Bp)
            R = int(pari.polresultant(Ap, Bp))
            ds = [int(d) for d in pari.divisors(abs(R)) if pari.issquarefree(d)]
            Kmax = 5
            verdict = {}
            for d in ds:
                if d == 1 and (len(A) - 1) % 2 == 0:
                    K, desc = runge(A)
                    Kmax = max(Kmax, K)
                    verdict[d] = f"Runge ({desc}, Kmax = {K})"
                    continue
                M = joint_obstruction(A, B, d)
                verdict[d] = f"obstruction mod {M}" if M else None
            ok = all(v is not None for v in verdict.values())
            lines.append(f"  A = {Ap} (Res = {R}): " + "; ".join(f"d = {d}: {v or 'OPEN'}" for d, v in verdict.items()))
            if ok and (best is None or Kmax < best[0]):
                best = (Kmax, str(Ap))
    if best is not None:
        Kmax = best[0]
        small = [k for k in range(KMIN, Kmax + 1) if is_sq(ev(fc, k))]
        status = "EXCLUDED" if not small else f"SOLUTIONS {small}"
        (closed if not small else open_).append(pat)
    else:
        status = "OPEN"
        open_.append(pat)
    print(f"pattern {pat}: f = {pari.factor(f)}: {status}" + (f" (via A = {best[1]}, direct check k in [5, {best[0]}])" if best else ""))
    print("\n".join(lines), flush=True)
print(f"=> L = {L}: {len(closed)} reducible patterns EXCLUDED by Runge/congruence branches: {closed}")
print(f"=> not closed here: {len(open_)}: {open_}")
