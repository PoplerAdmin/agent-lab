#!/usr/bin/env python3
"""Continued-fraction search for P(m,k) = N * P(n,k), m >= n+k, n >= 0  (Erdos #686).

P(n,k) = (n+1)...(n+k).  Put t = 2n+k+1, T = 2m+k+1 (integers, both = k+1 mod 2) and
F(t) = prod_{i=1..k} (t - (k+1) + 2i) = 2^k P(n,k), so the equation is F(T) = N F(t).
N may be a rational a/b (used only for positive controls): b F(T) = a F(t).

Method (exact integer arithmetic; step 1 uses mpmath interval arithmetic, so it is rigorous too):
 1. For alpha = N^(1/k) and a constant c > C := S(alpha^2-1)/(k alpha) (S = -coeff of
    t^(k-2) in F), find t0 such that for every t >= t0 and every integer T > k-1 with
    F(T) = N F(t):  |T - alpha t| < c/t.   (sign check of F(alpha t -/+ c/t) - N F(t),
    expanded in u = 1/t; F is increasing on (k-1, oo)).
 2. Brute force all n with t = 2n+k+1 < max(t0, BRUTE) directly (integer k-th roots).
 3. For t >= t0 write T = g p, t = g q, gcd(p,q) = 1.  Then |alpha - p/q| < c/(g^2 q^2) <= c/q^2,
    so by Worley's theorem (R. T. Worley, J. Austral. Math. Soc. A 31 (1981) 202-206; as
    stated in A. Dujella, Tatra Mt. Math. Publ. 29 (2004), Thm 1):
        (p,q) = (r p_{j+1} +- s p_j, r q_{j+1} +- s q_j), j >= -1, r,s >= 0 integers, r s < 2c,
    and g^2 < c / (q |q alpha - p|).  For every such candidate with q <= QMAX we test every
    admissible g exactly.  The continued fraction of alpha is computed exactly: it is the
    common prefix of the expansions of floor(alpha 10^D)/10^D and (floor+1)/10^D.
 Result: every solution with t = 2n+k+1 <= QMAX is found (a search to height QMAX,
 not a proof for all n; an irrationality measure for alpha cannot close the gap, since solutions are
 only Dirichlet-order approximations; a proof needs curve-specific methods).

Usage: cf_search.py k a [b] [D_digits] [BRUTE]
"""
import sys
from fractions import Fraction
from math import gcd, isqrt, comb
import mpmath

def F_coeffs(k):
    # coefficients of F(t) = prod (t - (k+1) + 2i), index = power
    c = [1]
    for i in range(1, k + 1):
        r = (k + 1) - 2 * i       # factor (t - r)
        new = [0] * (len(c) + 1)
        for d, v in enumerate(c):
            new[d + 1] += v
            new[d] -= r * v
        c = new
    return c

def Fval(c, t):
    v = 0
    for co in reversed(c):
        v = v * t + co
    return v

def iroot(x, k):
    """floor(x^(1/k)) for integer x >= 0."""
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

def cf_of_fraction(num, den):
    out = []
    while den:
        q, r = divmod(num, den)
        out.append(q)
        num, den = den, r
    return out

def threshold(c_F, k, a, b, c):
    """Smallest power-of-2 t0 with |T - alpha t| < c/t for all t >= t0 (see doc).
    Rigorous: mpmath interval arithmetic (iv, 50 digits). The u^0 and u^1 coefficients vanish
    identically (alpha^k = N; F has no t^(k-1) term), so G(u) = u^2 (lead + sum_{e>2} coef_e u^(e-2))."""
    from mpmath import iv
    iv.dps = 50
    assert c_F[k - 1] == 0
    N = iv.mpf(a) / b
    al = iv.exp(iv.log(N) / k)
    cc = iv.mpf(c)
    res = {}
    for eps in (+1, -1):
        poly = {}
        for i, fi in enumerate(c_F):
            if fi == 0:
                continue
            for j in range(i + 1):
                e = k + 2 * j - i
                poly[e] = poly.get(e, 0) + fi * comb(i, j) * al ** (i - j) * (eps * cc) ** j
            poly[k - i] = poly.get(k - i, 0) - N * fi
        lead = poly.get(2, 0)
        if eps > 0:
            assert lead.a > 0, ("lead not provably > 0", lead)
        else:
            assert lead.b < 0, ("c too small / lead not provably < 0", lead)
        lead_lo = min(abs(lead.a), abs(lead.b))
        u0 = iv.mpf(1)
        while True:
            tail = sum(abs(v) * u0 ** (e - 2) for e, v in poly.items() if e > 2)
            if tail.b < lead_lo / 2:
                break
            u0 = u0 / 2
        res[eps] = u0
    u0 = min(res.values(), key=lambda x: x.a)
    t0 = int(mpmath.ceil(1 / u0.a))
    while (al * t0 - cc / t0).a <= k - 1:
        t0 *= 2
    mpmath.mp.dps = 50
    return t0, (mpmath.mpf(a) / b) ** (mpmath.mpf(1) / k)

def main():
    k = int(sys.argv[1]); a = int(sys.argv[2])
    b = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    D = int(sys.argv[4]) if len(sys.argv) > 4 else 3000
    BRUTE = int(sys.argv[5]) if len(sys.argv) > 5 else 20000
    search(k, a, b, D, BRUTE)

def search(k, a, b=1, D=3000, BRUTE=20000, out=print):
    """Returns (sorted list of solutions (m, n), log10 of height QMAX)."""
    print = out
    cF = F_coeffs(k)
    S = -cF[k - 2]
    mpmath.mp.dps = 50
    alf = (mpmath.mpf(a) / b) ** (mpmath.mpf(1) / k)
    C = S * (alf ** 2 - 1) / (k * alf)
    c = float(C) * 1.25 + 0.05
    t0, al = threshold(cF, k, a, b, c)
    print(f"k={k} N={a}/{b} alpha={mpmath.nstr(al, 20)} S={S} C={mpmath.nstr(C, 8)} c={c:.6f} t0={t0}", flush=True)

    sols = set()
    def record(T, t, how):
        if (T - t) % 2 or (t - k - 1) % 2:
            return
        n = (t - k - 1) // 2; m = (T - k - 1) // 2
        if n < 0 or m < n + k:
            return
        if b * Fval(cF, T) == a * Fval(cF, t):
            if (m, n) not in sols:
                sols.add((m, n)); print(f"SOLUTION m={m} n={n} ({how})", flush=True)

    # 2. brute force small t
    tb = max(t0, BRUTE)
    for t in range(k + 1, tb + 1, 2):
        Ft = Fval(cF, t)
        if (a * Ft) % b:
            continue
        V = a * Ft // b
        T = iroot(V, k) + (k - 1) // 2 + 2
        while T > k - 1 and Fval(cF, T) > V:
            T -= 1
        if Fval(cF, T) == V:
            record(T, t, "brute")
    print(f"brute force done for t <= {tb} (n <= {(tb - k - 1) // 2})", flush=True)

    # 3. continued fraction of alpha, exact prefix
    scale = 10 ** D
    lo = iroot(a * scale ** k // b, k)          # floor(alpha*10^D) (a*10^(kD)/b floored first: still <= alpha^k 10^(kD))
    hi = lo + 1
    assert lo ** k * b <= a * scale ** k < hi ** k * b
    cf1 = cf_of_fraction(lo, scale); cf2 = cf_of_fraction(hi, scale)
    L = 0
    while L < min(len(cf1), len(cf2)) - 1 and cf1[L] == cf2[L]:
        L += 1
    cf = cf1[:L]                                # guaranteed partial quotients of alpha (reported only)
    # Rigour: we apply Worley's theorem to the RATIONAL x = lo/10^D (|x - alpha| < 10^-D), using
    # the FULL continued fraction of x.  For q <= QMAX every (p,q) with |alpha - p/q| < c/q^2 has
    # |x - p/q| < (c + 10^-20)/q^2, hence lies in x's Worley set with r s < 2c + 2e-20.
    # (So we never need alpha's partial quotients beyond the trusted prefix.)
    P = [1]; Q = [0]                            # index 0 holds j = -1
    pm2, qm2 = 0, 1
    for aj in cf1:
        pn = aj * P[-1] + pm2; qn = aj * Q[-1] + qm2
        pm2, qm2 = P[-1], Q[-1]
        P.append(pn); Q.append(qn)
    assert Fraction(P[-1], Q[-1]) == Fraction(lo, scale)
    QMAX = isqrt(scale) // 10 ** 10             # q^2 * 10^-D <= 10^-20
    print(f"partial quotients of alpha trusted: {L}; max a_j = {max(cf[1:]) if L > 1 else None}; QMAX ~ 10^{len(str(QMAX)) - 1}", flush=True)
    RS = [(r, s) for r in range(0, int(2 * c) + 2) for s in range(0, int(2 * c) + 2) if r * s < 2 * c + 1e-9 and (r, s) != (0, 0)]
    alpha_lo = Fraction(lo, scale)
    ncand = 0; ntest = 0; maxg = 0
    seen = set()
    for j in range(len(P) - 1):                 # pairs (j, j+1) in list index => (p_{j-1}, p_j)
        for (r, s) in RS:
            for sg in (+1, -1):
                p = r * P[j + 1] + sg * s * P[j]; q = r * Q[j + 1] + sg * s * Q[j]
                if q <= 0 or p <= 0:
                    continue
                gg = gcd(p, q); p //= gg; q //= gg
                if q > QMAX or (p, q) in seen:
                    continue
                seen.add((p, q))
                # rigorous upper bound for g: g^2 < c/(q|q alpha - p|); |q alpha - q alpha_lo| < q/10^D
                dev = abs(q * alpha_lo - p) - Fraction(q, scale)
                if dev <= 0:
                    raise RuntimeError("precision too low for candidate")
                gmax2 = Fraction(c).limit_denominator(10 ** 12) * Fraction(11, 10) / (q * dev)
                gmax = isqrt(int(gmax2)) + 1
                ncand += 1
                maxg = max(maxg, gmax)
                for g in range(1, gmax + 1):
                    T = g * p; t = g * q
                    if t < t0:
                        continue                # covered by brute force
                    ntest += 1
                    record(T, t, f"cf j={j-1} r={r} s={s} sign={sg} g={g}")
    print(f"candidates (p,q) with q <= QMAX: {ncand}; exact tests: {ntest}; largest g bound: {maxg}", flush=True)
    print(f"DONE k={k} N={a}/{b}: solutions with m>=n+k, 2n+k+1 <= ~10^{len(str(QMAX)) - 1}: {sorted(sols)}")
    return sorted(sols), len(str(QMAX)) - 1

if __name__ == "__main__":
    main()
