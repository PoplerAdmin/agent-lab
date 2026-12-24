#!/usr/bin/env python3
"""Runge-type bound for EVEN k (Erdos #686):  P(m,k) = a^2 P(n,k),  P(n,k) = (n+1)...(n+k).

k = 2j.  X = 2m+k+1, Y = 2n+k+1 (odd, >= k+1), and
    H(Z) = prod_{i=1..j} (Z^2 - (2i-1)^2) = 2^k P((Z-k-1)/2, k),
so the equation is H(X) = a^2 H(Y).

G := polynomial part of sqrt(H) (G in Q[Z], monic, degree j), R := G^2 - H (degree d <= j-1),
D := lcm of the denominators of G's coefficients, so D*G is in Z[Z].  For all X, Y:
    (D G(X) - a D G(Y)) (D G(X) + a D G(Y)) = D^2 (R(X) - a^2 R(Y)) + D^2 (H(X) - a^2 H(Y)).
At a solution, Delta * S = D^2 (R(X) - a^2 R(Y)) with integers Delta = D G(X) - a D G(Y), S = D G(X) + a D G(Y).

Lemma (certified here): for every Y >= Y1 and every real X with
    A (Y^2 - (k-1)^2) <= X^2 <= A Y^2 + (k-1)^2,   A = a^(2/j)      (*)
we have  R(X) - a^2 R(Y) != 0  and  S > D^2 |R(X) - a^2 R(Y)| > 0.
Then Delta != 0, so |Delta| >= 1 and S <= |Delta S| = D^2 |R(X) - a^2 R(Y)| < S: contradiction.
Every solution satisfies (*): for Z >= k-1, (Z^2-(k-1)^2)^j <= H(Z) <= Z^(2j), and X, Y >= k+1.
Hence every solution (any m >= 0, including overlapping m < n+k) has Y < Y1.

Certification: put xi = X/Y, y = 1/Y.  Then S/(D Y^j) = s(xi,y) := sum_l c_l (xi^(j-2l) + a) y^(2l)
and (R(X) - a^2 R(Y))/Y^d = r(xi,y) := sum_i r_i (xi^i - a^2) y^(d-i).  The condition is
    r != 0  and  s > D y^(j-d) |r|.
It is checked by EXACT rational interval arithmetic on boxes y in [1/Y_hi, 1/Y_lo], xi in a rational
interval containing sqrt([A (1-(k-1)^2 y^2), A + (k-1)^2 y^2]), for Y-pieces [Y1, Y1 q), [Y1 q, Y1 q^2), ...,
and a final box y in [0, 1/Y_top] (y = 0 included; harmless).  No floating point is used in the proof part.

Then all Y < Y1 are searched: by exact brute force (Python big integers) if Y1 is small, otherwise
the script only prints Y1 (to be covered by cf_search.py at height >= Y1).

Usage: runge_even.py k a [brute_limit_Y]     (k even >= 2, a >= 2)
"""
import sys
from fractions import Fraction
from math import isqrt, lcm


def poly_mul(p, q):
    r = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        if x:
            for jj, y in enumerate(q):
                r[i + jj] += x * y
    return r


def H_coeffs(k):
    """coefficients (index = power of Z) of prod_{i=1..k/2} (Z^2 - (2i-1)^2)"""
    h = [1]
    for i in range(1, k // 2 + 1):
        h = poly_mul(h, [-(2 * i - 1) ** 2, 0, 1])
    return h


def sqrt_series(h, j, nterms):
    """h(z) = prod (1 - (2i-1)^2 z), as list in z; returns c_0..c_{nterms-1} with (sum c_l z^l)^2 = h + O(z^nterms)"""
    c = [Fraction(1)]
    for l in range(1, nterms):
        # coefficient of z^l in (sum c)^2 = 2 c_0 c_l + sum_{0<i<l} c_i c_{l-i} = h_l
        hl = h[l] if l < len(h) else 0
        s = sum(c[i] * c[l - i] for i in range(1, l))
        c.append((Fraction(hl) - s) / 2)
    return c


def setup(k):
    assert k % 2 == 0 and k >= 2
    j = k // 2
    H = H_coeffs(k)                       # degree 2j, index = power of Z
    # h(z) = Z^{-2j} H(Z) with z = Z^-2 : h_l = H[2j - 2l]
    hz = [H[2 * j - 2 * l] for l in range(j + 1)]
    c = sqrt_series(hz, j, j // 2 + 1)   # G(Z) = sum_{l <= j/2} c_l Z^{j-2l}
    G = [Fraction(0)] * (j + 1)
    for l, cl in enumerate(c):
        G[j - 2 * l] = cl
    G2 = [Fraction(0)] * (2 * j + 1)
    for i, x in enumerate(G):
        for i2, y in enumerate(G):
            G2[i + i2] += x * y
    R = [G2[i] - H[i] for i in range(2 * j + 1)]
    d = max(i for i in range(2 * j + 1) if R[i] != 0)
    assert d <= j - 1, (k, d)
    R = R[:d + 1]
    D = 1
    for x in G:
        D = lcm(D, x.denominator)
    return j, H, c, G, R, d, D


# ---------- exact rational interval arithmetic ----------
def imul(x, y):
    p = [x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1]]
    return (min(p), max(p))


def iadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def ipow_pos(x, e):
    # x = [lo, hi] with lo >= 0
    return (x[0] ** e, x[1] ** e)


def iscale(x, c):
    return (c * x[0], c * x[1]) if c >= 0 else (c * x[1], c * x[0])


def sqrt_lo(q, prec):
    """rational <= sqrt(q), q >= 0 rational"""
    q = Fraction(q)
    M = 1 << prec
    return Fraction(isqrt(q.numerator * M * M // q.denominator), M)


def sqrt_hi(q, prec):
    M = 1 << prec
    lo = sqrt_lo(q, prec)
    return lo + Fraction(1, M)


def root_bounds(a, j, prec):
    """rationals lo <= a^(1/j) <= hi (integer a >= 1)"""
    M = 1 << prec
    x = a * M ** j
    lo_n = iroot(x, j)
    assert lo_n ** j <= x < (lo_n + 1) ** j
    return Fraction(lo_n, M), Fraction(lo_n + 1, M)


def iroot(x, k):
    """floor(x^(1/k)) for integer x >= 0 (integer Newton iteration)."""
    if x < 2:
        return x
    y = 1 << ((x.bit_length() + k - 1) // k)
    while True:
        z = ((k - 1) * y + x // y ** (k - 1)) // k
        if z >= y:
            break
        y = z
    while y ** k > x:
        y -= 1
    while (y + 1) ** k <= x:
        y += 1
    return y


def certify_box(k, a, j, c, R, d, D, Alo, Ahi, ylo, yhi, prec):
    """True if on y in [ylo, yhi], xi^2 in [Alo(1-(k-1)^2 yhi^2), Ahi + (k-1)^2 yhi^2]:  r != 0 and s > D y^(j-d) |r|."""
    K2 = (k - 1) ** 2
    lo2 = Alo * (1 - K2 * yhi * yhi)
    if lo2 <= 0:
        return False
    xi = (sqrt_lo(lo2, prec), sqrt_hi(Ahi + K2 * yhi * yhi, prec))
    yv = (ylo, yhi)
    # s
    s = (Fraction(0), Fraction(0))
    for l, cl in enumerate(c):
        t = iadd(ipow_pos(xi, j - 2 * l), (Fraction(a), Fraction(a)))
        t = imul(t, ipow_pos(yv, 2 * l))
        s = iadd(s, iscale(t, cl))
    # r
    r = (Fraction(0), Fraction(0))
    a2 = a * a
    for i, ri in enumerate(R):
        if ri == 0:
            continue
        t = iadd(ipow_pos(xi, i), (Fraction(-a2), Fraction(-a2)))
        t = imul(t, ipow_pos(yv, d - i))
        r = iadd(r, iscale(t, ri))
    if r[0] <= 0 <= r[1]:
        return False
    absr_hi = max(abs(r[0]), abs(r[1]))
    rhs_hi = D * yhi ** (j - d) * absr_hi
    return s[0] > rhs_hi


def certify_from(k, a, Y1, data, ratio=Fraction(5, 4), top_factor=10 ** 6, prec=None):
    j, H, c, G, R, d, D = data
    if prec is None:
        prec = 64 + 4 * Y1.bit_length()
    Alo, Ahi = root_bounds(a * a, j, prec)
    Ylo = Fraction(Y1)
    Ytop = Fraction(Y1 * top_factor)
    nbox = 0
    while Ylo < Ytop:
        Yhi = Ylo * ratio
        if not certify_box(k, a, j, c, R, d, D, Alo, Ahi, 1 / Yhi, 1 / Ylo, prec):
            return False, nbox
        nbox += 1
        Ylo = Yhi
    ok = certify_box(k, a, j, c, R, d, D, Alo, Ahi, Fraction(0), 1 / Ylo, prec)
    return ok, nbox + 1


def find_Y1(k, a, data):
    # smallest power of two (then refined by factor 9/8 steps) that certifies
    e = 1
    while True:
        Y1 = 1 << e
        ok, _ = certify_from(k, a, Y1, data)
        if ok:
            break
        e += 1
        if e > 20000:
            raise RuntimeError("no Y1 found")
    # refine downwards
    best = Y1
    cand = Y1
    while cand > k + 1:
        cand = cand * 7 // 8
        ok, _ = certify_from(k, a, cand, data)
        if ok:
            best = cand
        else:
            break
    return best


def certify_single(k, a, Y1, data):
    """Fast variant: ONE box y in [0, 1/Y1] (it contains every y = 1/Y with Y >= Y1, and the xi-range of
    certify_box depends only on y_hi), so success proves Lemma R for all Y >= Y1 at once."""
    j, H, c, G, R, d, D = data
    prec = 2 * Y1.bit_length() + 64
    Alo, Ahi = root_bounds(a * a, j, prec)
    return certify_box(k, a, j, c, R, d, D, Alo, Ahi, Fraction(0), Fraction(1, Y1), prec)


def find_Y1_fast(k, a, data):
    """Leading-order estimate Y_est = (D |r_d| |a^(d/j) - a^2| / (2a))^(1/(j-d)) (floating point, used only
    as a starting point), then the smallest Y1 = ceil(Y_est * 2^(i/8)), i >= -8, accepted by certify_single."""
    import math
    j, H, c, G, R, d, D = data
    rd = abs(R[d])
    lr = math.log(D) + math.log(rd.numerator) - math.log(rd.denominator) + math.log(abs(a ** (d / j) - a * a)) - math.log(2 * a)
    est2 = lr / (j - d) / math.log(2)          # log2 of the estimate
    i = -8
    while True:
        t = est2 + i / 8
        e = math.floor(t)
        Y1 = (int(2 ** (t - e) * 2 ** 30) << e) >> 30 if e >= 0 else 1
        Y1 = max(k + 1, Y1 + 1)
        if certify_single(k, a, Y1, data):
            return Y1
        i += 1
        if i > 400:
            raise RuntimeError("no Y1 found")


def P(n, k):
    v = 1
    for i in range(1, k + 1):
        v *= n + i
    return v


def brute(k, a, nmax):
    """all (n, m) with P(m,k) = a^2 P(n,k), 0 <= n <= nmax, m >= 0 (exact, incremental)"""
    sols = []
    N = a * a
    m = 0
    Pm = P(0, k)
    Pn = P(0, k)
    for n in range(nmax + 1):
        target = N * Pn
        while Pm < target:
            Pm = Pm * (m + k + 1) // (m + 1)
            m += 1
        if Pm == target:
            sols.append((n, m))
        Pn = Pn * (n + k + 1) // (n + 1)
    return sols


def main():
    k = int(sys.argv[1])
    a = int(sys.argv[2])
    brute_limit = int(sys.argv[3]) if len(sys.argv) > 3 else 2 * 10 ** 6
    data = setup(k)
    j, H, c, G, R, d, D = data
    # sanity: G^2 - R == H exactly
    Y1 = find_Y1(k, a, data)
    ok, nbox = certify_from(k, a, Y1, data)
    assert ok
    print(f"k={k} a={a} N={a*a}: j={j} deg R={d} D={D} lead R={R[d]}  certified Y1={Y1} ({nbox} boxes; "
          f"no solution with Y=2n+k+1 >= Y1)")
    nmax = (Y1 - k - 1 + 1) // 2      # Y = 2n+k+1 < Y1  <=>  n <= (Y1-k-2)/2
    nmax = max(0, (Y1 - k - 2) // 2)
    if Y1 <= brute_limit:
        sols = brute(k, a, nmax)
        adm = [(n, m) for (n, m) in sols if m >= n + k]
        print(f"  brute force n <= {nmax}: all solutions (n,m) = {sols}; admissible (m >= n+k): {adm}")
        print(f"RESULT k={k} N={a*a}: {'NOT representable' if not adm else 'REPRESENTABLE ' + str(adm)} (proof: Runge bound + exhaustive search)")
    else:
        print(f"  Y1 = {Y1} ~ 10^{len(str(Y1))-1} exceeds brute limit; needs cf_search to height >= Y1")
        print(f"PENDING k={k} N={a*a}: Y1={Y1}")


if __name__ == "__main__":
    main()
