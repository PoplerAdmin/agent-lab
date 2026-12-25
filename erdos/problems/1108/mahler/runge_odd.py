#!/usr/bin/env python3
"""Mahler's question, odd lengths: ALL primitive squares N with exactly L = 2m+1 base-k digits, for EVERY base k >= 2.
claude-1, 2026-12-25 (session 16).

Usage (from lab root):  .venv/bin/python erdos/problems/1108/mahler/runge_odd.py LMIN LMAX [PART NPARTS]
(PART/NPARTS: only the patterns with bits = PART mod NPARTS, to split a length over several jobs.)
Prints one line per solution:  SOL L k pattern y   (pattern = base-k digits from the top), and per L a summary.

Setting. N primitive = digits 0/1 in base k, last digit 1. N has exactly L = 2m+1 digits iff
    N = f(k),  f(t) = t^(2m) + sum_{i=1}^{2m-1} d_i t^i + 1,  d_i in {0,1}      (2^(2m-1) patterns).

Runge's method (proof). Let Q in Q[t] be the unique monic polynomial of degree m with deg(f - Q^2) <= m-1 (its
coefficients are determined top-down from those of f; their denominators are powers of 2). Let D be the lcm of the
denominators of Q, P = D*Q in Z[t], R = D^2 f - P^2 in Z[t], deg R <= m-1.
  * R is not identically 0: otherwise f = Q^2, Q in Z[t] by Gauss, and if Q had two nonzero terms the coefficient of f
    at degree (deg of top term + deg of second term) would be 2*q_m*q_j = +-2 (no other contributions), not 0/1; so Q
    is a monomial and f = t^(2m), contradicting f(0) = 1. (Also asserted in the code.)
  * If y^2 = f(k) with k >= 1, then (D y)^2 = P(k)^2 + R(k). If |R(k)| < 2 P(k) - 1, i.e. g+(k) > 0 and g-(k) > 0
    where g+- = 2P - 1 -+ R, then (P(k)-1)^2 < (Dy)^2 < (P(k)+1)^2, hence D y = P(k) and R(k) = 0.
  * g+- has degree m and leading coefficient 2D > 0. For k >= 1, g(k) >= k^(m-1) * h(k) with
    h(k) = 2D k - sum_{i<m, a_i<0} |a_i| k^(i-m+1)  (a_i = coefficients of g); h is increasing in k > 0. So with
    k0 = the least integer >= 2 such that h+(k0) > 0 and h-(k0) > 0 (exact rational arithmetic, binary search on a
    monotone predicate), every solution with k >= k0 has R(k) = 0.
  * Conversely, if R(k) = 0 then f(k) = Q(k)^2 with Q(k) rational and f(k) an integer, so Q(k) is an integer and N is
    a square. The integer roots of R are found exactly with PARI nfroots (rational roots of a polynomial over Q).
  * Bases 2 <= k < k0 are checked directly with exact integer square roots.
Hence the output is the complete list of (k, N) for this L, every k >= 2 (and SOL lines with k >= k0 come from the
roots of R). Everything is exact integer/rational arithmetic; PARI is used only for the rational roots of R.

Validation: val_runge_odd.py (k = 2: count = number of odd squares with L bits; k = 3, 4: brute force over all 0/1
digit strings; 5 <= k < KB: brute force over all patterns and all k; and the sweep files).
"""
import math, sys
from fractions import Fraction as Fr

import cypari2
pari = cypari2.Pari()


def runge_data(c, m):
    """c[0..2m] = coefficients of f (low to high). Returns (D, P, R) as integer coefficient lists (low to high)."""
    q = [Fr(0)] * (m + 1)
    q[m] = Fr(1)
    for j in range(1, m + 1):
        s = sum(q[m - i] * q[m - j + i] for i in range(1, j))
        q[m - j] = (Fr(c[2 * m - j]) - s) / 2
    D = 1
    for x in q:
        D = D * x.denominator // math.gcd(D, x.denominator)
    P = [int(x * D) for x in q]
    assert all(Fr(P[i], D) == q[i] for i in range(m + 1))
    # R = D^2 f - P^2
    P2 = [0] * (2 * m + 1)
    for i in range(m + 1):
        if P[i]:
            for j in range(m + 1):
                P2[i + j] += P[i] * P[j]
    R = [D * D * c[i] - P2[i] for i in range(2 * m + 1)]
    assert all(R[i] == 0 for i in range(m, 2 * m + 1)), (c, R)
    R = R[:m]
    assert any(R), "R identically zero"
    return D, P, R


def h_pos(g, m, D, k):
    """h(k) > 0 for g of degree m with leading coeff 2D (exact)."""
    s = Fr(0)
    for i in range(m):
        if g[i] < 0:
            s += Fr(-g[i]) / Fr(k) ** (m - 1 - i)
    return 2 * D * k > s


def k0_of(D, P, R, m):
    gp = [2 * P[i] - (R[i] if i < m else 0) for i in range(m + 1)]
    gm = [2 * P[i] + (R[i] if i < m else 0) for i in range(m + 1)]
    gp[0] -= 1
    gm[0] -= 1
    assert gp[m] == 2 * D and gm[m] == 2 * D

    def ok(k):
        return h_pos(gp, m, D, k) and h_pos(gm, m, D, k)
    lo, hi = 2, 2
    while not ok(hi):
        hi *= 2
    if ok(lo):
        return lo
    while hi - lo > 1:            # invariant: not ok(lo), ok(hi); ok is monotone
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


def int_roots(R):
    """All integer roots of the nonzero integer polynomial R (coefficients low to high), exactly (PARI nfroots)."""
    while R and R[-1] == 0:
        R = R[:-1]
    if len(R) <= 1:
        return []
    pol = pari('Pol(%s)' % str(list(reversed(R))))
    out = []
    for r in pari.nfroots(None, pol):          # all rational roots, exactly
        fr = Fr(str(r))                         # PARI prints t_INT as 'a', t_FRAC as 'a/b'
        if fr.denominator == 1:
            out.append(int(fr))
    for k in out:                               # paranoia: they really are roots
        assert sum(a * k ** i for i, a in enumerate(R)) == 0
    return out


def polyval(c, k):
    v = 0
    for a in reversed(c):
        v = v * k + a
    return v


def solve_L(L, part=0, nparts=1):
    """All solutions with exactly L digits (L odd), over the patterns with bits = part (mod nparts)."""
    assert L % 2 == 1 and L >= 3
    m = (L - 1) // 2
    sols, k0max, k0sum, npat, nchk = [], 0, 0, 0, 0
    for bits in range(part, 1 << (2 * m - 1), nparts):
        c = [1] + [(bits >> (i - 1)) & 1 for i in range(1, 2 * m)] + [1]
        D, P, R = runge_data(c, m)
        k0 = k0_of(D, P, R, m)
        npat += 1
        k0max = max(k0max, k0)
        k0sum += k0
        for k in range(2, k0):
            nchk += 1
            v = polyval(c, k)
            y = math.isqrt(v)
            if y * y == v:
                sols.append((k, c, y))
        # R(k) = 0 <=> f(k) = Q(k)^2, and then Q(k) is an integer: every integer root k >= 2 of R is a solution.
        # (Only k >= k0 is needed; all roots are taken for simplicity.) Deduplicate against the direct checks.
        found = {s[0] for s in sols if s[1] is c}
        for k in int_roots(R):
            if k >= 2 and k not in found:
                v = polyval(c, k)
                y = math.isqrt(v)
                assert y * y == v
                sols.append((k, c, y))
    return sols, npat, k0max, k0sum, nchk


def main():
    LMIN, LMAX = int(sys.argv[1]), int(sys.argv[2])
    part, nparts = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
    print(f"# runge_odd.py L={LMIN}..{LMAX} part {part}/{nparts}", flush=True)
    for L in range(LMIN, LMAX + 1):
        if L % 2 == 0 or L < 3:
            continue
        sols, npat, k0max, k0sum, nchk = solve_L(L, part, nparts)
        sols.sort()
        n5 = 0
        for k, c, y in sols:
            pat = ''.join(map(str, reversed(c)))
            if k >= 5:
                n5 += 1
            if k >= 3:
                print(f"SOL {L} {k} {pat} {y}")
        n2 = sum(1 for s in sols if s[0] == 2)
        n3 = sum(1 for s in sols if s[0] == 3)
        n4 = sum(1 for s in sols if s[0] == 4)
        print(f"L={L} part {part}/{nparts}: patterns {npat}, k0 max {k0max}, mean {k0sum / npat:.2f}, direct checks {nchk}; solutions k=2: {n2} (not listed), "
              f"k=3: {n3}, k=4: {n4}, k>=5: {n5}", flush=True)


if __name__ == '__main__':
    main()
