#!/usr/bin/env python3
"""Generalised Runge bound for Erdos #686 (claude-1, 2026-12-24):  P(m,k) = N P(n,k)  with  N = b^p,
p a prime dividing k (p = 2: the even-k case of runge_even.py; p odd: ODD k, possible only for such N).

X = 2m+k+1, Y = 2n+k+1, F(Z) = prod_{i=1..k} (Z-(k+1)+2i) = 2^k P((Z-k-1)/2, k); equation F(X) = b^p F(Y).
j = k/p.  G := polynomial part of F^(1/p) (monic, degree j, rational coefficients), R := G^p - F, of degree
d <= k-j-1.  D := lcm of the denominators of G.  With Delta = D G(X) - b D G(Y) and
S = sum_{i=0}^{p-1} (D G(X))^(p-1-i) (b D G(Y))^i (both integers):
    Delta * S = D^p (G(X)^p - b^p G(Y)^p) = D^p (R(X) - b^p R(Y)) + D^p (F(X) - b^p F(Y)).
Lemma: if for all Y >= Y1 and all X with  A (Y^2-(k-1)^2) <= X^2 <= A Y^2 + (k-1)^2  (A = N^(2/k))
we have R(X) - b^p R(Y) != 0 and S > D^p |R(X) - b^p R(Y)|, then no solution has Y >= Y1.
(X-range: for Z >= k-1, (Z^2-(k-1)^2)^(k/2) <= F(Z) <= Z^k for either parity of k.)
Certification: xi = X/Y, y = 1/Y; G(X) = Y^j gam(xi,y), gam(xi,y) = sum_i g_i xi^(j-i) y^i;
S = D^(p-1) Y^(j(p-1)) sum_i gam(xi)^(p-1-i) (b gam(1))^i;  R(X)-b^pR(Y) = Y^d sum_i r_i (xi^i - b^p) y^(d-i).
Condition: sum_i gam_X^(p-1-i) (b gam_1)^i > D y^(j(p-1)-d) |rho|, rho != 0, gam_X, gam_1 > 0, checked on ONE
box y in [0, 1/Y1] (covers every Y >= Y1) with exact rational interval arithmetic.
Below Y1: exact brute force (small Y1) or cf_search (N^(1/k) irrational) at height >= Y1.

Usage: runge_general.py N p k_from k_to [BRUTE_LIMIT_Y]   (k runs over multiples of p in the range)
"""
import sys, os
from fractions import Fraction
from math import lcm, isqrt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cf_search as CF
from runge_even import iroot, imul, iadd, iscale, sqrt_lo, sqrt_hi


def F_coeffs(k):
    c = [1]
    for i in range(1, k + 1):
        r = (k + 1) - 2 * i
        new = [0] * (len(c) + 1)
        for dd, v in enumerate(c):
            new[dd + 1] += v
            new[dd] -= r * v
        c = new
    return c


def setup(k, p):
    assert k % p == 0
    j = k // p
    F = F_coeffs(k)
    f = [Fraction(F[k - i]) for i in range(k + 1)]          # F(Z) = Z^k f(1/Z)
    alpha = Fraction(1, p)
    g = [Fraction(1)]
    for n in range(1, j + 1):                                 # g = f^(1/p): n g_n = sum_{i=1}^n (alpha i - n + i) f_i g_{n-i}
        s = sum((alpha * i - n + i) * f[i] * g[n - i] for i in range(1, n + 1) if i < len(f))
        g.append(s / n)
    G = [Fraction(0)] * (j + 1)                               # index = power of Z
    for i, gi in enumerate(g):
        G[j - i] = gi
    Gp = [Fraction(1)]
    for _ in range(p):
        new = [Fraction(0)] * (len(Gp) + j)
        for a1, x in enumerate(Gp):
            if x:
                for a2, y in enumerate(G):
                    if y:
                        new[a1 + a2] += x * y
        Gp = new
    R = [Gp[i] - (F[i] if i < len(F) else 0) for i in range(len(Gp))]
    d = max(i for i in range(len(R)) if R[i] != 0)
    assert d <= k - j - 1, (k, p, d)
    R = R[:d + 1]
    D = 1
    for x in G:
        D = lcm(D, x.denominator)
    return dict(k=k, p=p, j=j, F=F, g=g, G=G, R=R, d=d, D=D)


def ipow(x, e):
    """integer power of an interval (any sign)"""
    r = (Fraction(1), Fraction(1))
    for _ in range(e):
        r = imul(r, x)
    return r


def certify(S_, N, b, Y1, prec=None):
    k, p, j, g, R, d, D = S_['k'], S_['p'], S_['j'], S_['g'], S_['R'], S_['d'], S_['D']
    if prec is None:
        prec = 2 * Y1.bit_length() + 64
    M = 1 << prec
    lo_n = iroot(N * N * M ** k, k)                        # A = N^(2/k) in [lo_n/M, (lo_n+1)/M]
    Alo, Ahi = Fraction(lo_n, M), Fraction(lo_n + 1, M)
    K2 = (k - 1) ** 2
    yhi = Fraction(1, Y1)
    lo2 = Alo * (1 - K2 * yhi * yhi)
    if lo2 <= 0:
        return False
    xi = (sqrt_lo(lo2, prec), sqrt_hi(Ahi + K2 * yhi * yhi, prec))
    yv = (Fraction(0), yhi)
    def gam(xiv):
        s = (Fraction(0), Fraction(0))
        for i, gi in enumerate(g):
            t = imul(ipow(xiv, j - i), ipow(yv, i))
            s = iadd(s, iscale(t, gi))
        return s
    gX = gam(xi); g1 = gam((Fraction(1), Fraction(1)))
    if gX[0] <= 0 or g1[0] <= 0:
        return False
    bg1 = iscale(g1, b)
    Ssum = (Fraction(0), Fraction(0))
    for i in range(p):
        Ssum = iadd(Ssum, imul(ipow(gX, p - 1 - i), ipow(bg1, i)))
    bp = b ** p
    rho = (Fraction(0), Fraction(0))
    for i, ri in enumerate(R):
        if ri == 0:
            continue
        t = iadd(ipow(xi, i), (Fraction(-bp), Fraction(-bp)))
        t = imul(t, ipow(yv, d - i))
        rho = iadd(rho, iscale(t, ri))
    if rho[0] <= 0 <= rho[1]:
        return False
    rhs = D * yhi ** (j * (p - 1) - d) * max(abs(rho[0]), abs(rho[1]))
    return Ssum[0] > rhs


def find_Y1(S_, N, b):
    k = S_['k']
    Y = k + 1
    while not certify(S_, N, b, Y):
        Y *= 2
        if Y.bit_length() > 20000:
            raise RuntimeError("no Y1")
    lo, hi = max(k + 1, Y // 2), Y                       # any certified value is valid; bisect for a small one
    while hi - lo > max(1, hi // 64):
        mid = (lo + hi) // 2
        if certify(S_, N, b, mid):
            hi = mid
        else:
            lo = mid
    assert certify(S_, N, b, hi)
    return hi


def brute(k, N, nmax):
    sols = []; m = 0
    Pm = 1
    for i in range(1, k + 1):
        Pm *= i
    Pn = Pm
    for n in range(nmax + 1):
        target = N * Pn
        while Pm < target:
            Pm = Pm * (m + k + 1) // (m + 1); m += 1
        if Pm == target:
            sols.append((n, m))
        Pn = Pn * (n + k + 1) // (n + 1)
    return sols


def main():
    N = int(sys.argv[1]); p = int(sys.argv[2]); k0 = int(sys.argv[3]); k1 = int(sys.argv[4])
    BL = int(sys.argv[5]) if len(sys.argv) > 5 else 2 * 10 ** 6
    b = iroot(N, p); assert b ** p == N, "N must be a perfect p-th power"
    for k in range(k0, k1 + 1):
        if k % p or k < 2:
            continue
        S_ = setup(k, p)
        Y1 = find_Y1(S_, N, b)
        line = f"k={k} N={N}=({b})^{p}: j={S_['j']} d={S_['d']} D={S_['D']} Runge Y1={Y1} (~10^{len(str(Y1))-1})"
        if Y1 <= BL:
            nmax = max(0, (Y1 - k - 2) // 2)
            sols = brute(k, N, nmax)
            adm = [(n, m) for (n, m) in sols if m >= n + k]
            line += f"; brute n<={nmax}: all (n,m)={sols}"
        else:
            r = iroot(N, k)
            if r ** k == N:
                print(line + "; PENDING (N^(1/k) rational, Y1 above brute limit)", flush=True); continue
            Dd = 2 * (len(str(Y1)) + 12)
            assert isqrt(10 ** Dd) // 10 ** 10 >= Y1
            sols_mn, h = CF.search(k, N, 1, Dd, 2000, out=lambda *x, **kw: None)
            adm = [(n, m) for (m, n) in sols_mn]
            line += f"; cf_search height 10^{h} >= Y1: admissible (n,m)={adm}"
        print(line + f"\nVERDICT k={k} N={N}: {'NOT representable' if not adm else 'REPRESENTABLE ' + str(adm)}", flush=True)


if __name__ == "__main__":
    main()
