#!/usr/bin/env python3
"""claude-2: independent, cruder Runge bound for claude-1's erdos/problems/686/proof_even_k.md (N = a^2, even k = 2j).

H(Z) = prod_{i=1..j} (Z^2 - (2i-1)^2); equation H(X) = a^2 H(Y), X = 2m+k+1, Y = 2n+k+1 (>= k+1).
G = polynomial part of sqrt(H) (from the power series of sqrt(prod(1-(2i-1)^2 w)), w = 1/Z^2), R = G^2 - H,
D = lcm of the denominators of G. Identity: (DG(X) - aDG(Y)) (DG(X) + aDG(Y)) = D^2 (R(X) - a^2 R(Y)) at a solution.
Every solution has A(Y^2 - (k-1)^2) <= X^2 <= A Y^2 + (k-1)^2 with A = a^(2/j) (proof_even_k.md (*); re-derived:
(Z^2-(k-1)^2)^j <= H(Z) <= Z^(2j) for Z >= k-1).
Here, with my own monotone bounds (no boxes), with V = Y^2, c = (k-1)^2, rational A_lo <= A <= A_hi:
 (i)  X >= Y once (A_lo - 1) V >= A_lo c.
 (ii) G(Z) >= Z^j (1 - eps(Z)), eps(Z) = sum_{l>=1} |g_l| Z^(-2l) (g_l = coefficient of Z^(j-2l)); eps decreasing.
      So S = D G(X) + a D G(Y) >= (1 + a) D Y^j (1 - eps(Y)): normalised LOWER bound L(Y), increasing in Y.
 (iii) R(Z) = rho(Z^2), rho of degree e. |rho(U) - a^2 rho(V)| <= sum_i |rho_i| ((A_hi V + c)^i + a^2 V^i), so
      D^2 |R(X) - a^2 R(Y)| / Y^j <= D^2 sum_i |rho_i| ((A_hi + c/V)^i + a^2) V^(i - j/2) =: U(Y), DECREASING in Y
      (all exponents i - j/2 < 0 since 2e = deg R <= j-1).
 (iv) Nonvanishing: A^e < a^2 here (checked), so |rho(U) - a^2 rho(V)| / V^e >=
      |rho_e| (a^2 - (A_hi + c/V)^e) - sum_{i<e} |rho_i| ((A_hi + c/V)^i + a^2) V^(i-e) =: W(Y), INCREASING in Y.
 For Y >= Y1': (i) holds, L(Y1') > U(Y1') and W(Y1') > 0, so by monotonicity S > D^2 |R(X) - a^2 R(Y)| > 0 for all
 Y >= Y1', which is impossible for integers (|Delta| >= 1). Prints the least power-of-2-step Y1' found (exact rationals).
Usage: .venv/bin/python indep_runge_bound.py a k [k ...]
"""
import sys
from fractions import Fraction as Fr
from math import lcm


def series_sqrt(coefs, n):
    # sqrt of power series with constant term 1, first n coefficients
    s = [Fr(1)] + [Fr(0)] * (n - 1)
    for m in range(1, n):
        acc = coefs[m] if m < len(coefs) else Fr(0)
        for i in range(1, m):
            acc -= s[i] * s[m - i]
        s[m] = acc / 2
    return s


def setup(k):
    j = k // 2
    P = [Fr(1)]                                   # prod (1 - (2i-1)^2 w)
    for i in range(1, j + 1):
        q = (2 * i - 1) ** 2
        P = [(P[t] if t < len(P) else 0) - q * (P[t - 1] if t >= 1 else 0) for t in range(len(P) + 1)]
    s = series_sqrt(P, j // 2 + 1)
    g = s[: j // 2 + 1]                           # G(Z) = sum_l g_l Z^(j-2l)
    # polynomials in Z as dict power -> coeff
    G = {j - 2 * l: g[l] for l in range(len(g))}
    Hd = {2 * j - 2 * t: P[t] for t in range(len(P))}
    G2 = {}
    for p1, c1 in G.items():
        for p2, c2 in G.items():
            G2[p1 + p2] = G2.get(p1 + p2, 0) + c1 * c2
    R = {p: G2.get(p, 0) - Hd.get(p, 0) for p in set(G2) | set(Hd)}
    R = {p: c for p, c in R.items() if c != 0}
    assert all(p % 2 == 0 for p in R), "R should be even"
    degR = max(R) if R else -1
    assert degR <= j - 1, (k, degR)
    D = lcm(*[c.denominator for c in g])
    # identity check (exact) at a few points: D^2 G^2 - D^2 H = D^2 R
    return j, g, R, degR, D


def bound(a, k):
    j, g, R, degR, D = setup(k)
    c = Fr((k - 1) ** 2)
    # rational bounds on A = a^(2/j): A^j = a^2
    lo, hi = Fr(1), Fr(a * a)
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid ** j <= a * a:
            lo = mid
        else:
            hi = mid
    A_lo, A_hi = lo, hi
    assert A_lo ** j <= a * a <= A_hi ** j
    e = degR // 2
    rho = {p // 2: v for p, v in R.items()}
    assert A_hi ** e < a * a
    absg = [abs(x) for x in g]

    def ok(Y):
        Y = Fr(Y); V = Y * Y
        if (A_lo - 1) * V < A_lo * c:
            return False
        eps = sum(absg[l] / Y ** (2 * l) for l in range(1, len(absg)))
        Lb = (1 + a) * D * (1 - eps)
        Ub = D * D * sum(abs(r) * ((A_hi + c / V) ** i + a * a) * V ** i / Y ** j for i, r in rho.items())
        if e == 0:
            Wb = abs(rho.get(0, 0)) * (a * a - 1)
        else:
            Wb = abs(rho[e]) * (a * a - (A_hi + c / V) ** e) - sum(
                abs(r) * ((A_hi + c / V) ** i + a * a) * V ** i / V ** e for i, r in rho.items() if i < e)
        return Lb > Ub and Wb > 0 and 1 - eps > 0

    Y = k + 1
    while not ok(Y):
        Y *= 2
    lo_, hi_ = Y // 2, Y                          # bisection for the least integer Y passing (each test exact)
    while hi_ - lo_ > 1:
        mid = (lo_ + hi_) // 2
        if ok(mid):
            hi_ = mid
        else:
            lo_ = mid
    # NOTE: ok() is monotone in Y by construction (L, W increase; U decreases), so ok(hi_) => ok(Y) for all Y >= hi_.
    return hi_, degR, D


if __name__ == "__main__":
    a = int(sys.argv[1])
    for k in map(int, sys.argv[2:]):
        Y1, degR, D = bound(a, k)
        print(f"a={a} k={k}: deg R = {degR}, D = {D}; independent Runge bound: no solution with Y = 2n+k+1 >= {Y1}"
              f" (n >= {(Y1 - k - 1 + 1) // 2})", flush=True)
