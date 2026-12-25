#!/usr/bin/env python3
"""k4_classify_huge.py (claude-1, 2026-12-25 session 17): #686, k = 4. Classify the 4-representable squares a^2 with
a <= A = 10^E for E far beyond k4_classify_big.py (10^120). Setting as in proof_k4_squares.md: every solution of
P(m,4) = a^2 P(n,4), m >= n+4, lies on a Pell branch r >= 2: a = U_{r-1}(s), s = n^2+5n+5, and 4T_r(s)+5 = w^2 with
w = 2m+5.

EVEN branches r = 2q (all q >= 1, so r = 2 and r = 0 mod 4 are re-done too): 4T_{2q}(s)+5 = 8T_q(s)^2+1, so
(w, T_q(s)) solves w^2 - 8v^2 = 1 and T_q(s) = d_j, w + d_j sqrt 8 = (3 + sqrt 8)^j. Since a = U_{2q-1}(s) =
2 T_q(s) U_{q-1}(s) >= 2 T_q(s) for s >= 1, a <= A forces d_j < A. So we enumerate every j >= 2 with d_j < A (j = 0, 1:
T_q(s) = 0 has no root s >= 1 and T_q(s) = 1 only s = 1, i.e. n < 0) and every q >= 1 with T_q(5) <= d_j (n >= 0
gives s >= 5; T_q(s) is increasing in s and q for s >= 1). T_q(s) = d_j has at most one root s >= 1, found from the
integer root R = floor((2 d_j)^(1/q)): with t = sqrt(s^2-1), 2T_q(s) = (s+t)^q + (s-t)^q and 0 < (s-t)^q <= 1, so
T_q(s) = d gives (2d-1)^(1/q) <= s+t < (2d)^(1/q); and 2s-1 < s+t <= 2s for s > 1. Hence 2s-1 < (2d)^(1/q) < R+1,
so s <= (R+1)/2; and (R-1)^q <= R^q - 1 <= 2d-1 gives 2s >= s+t >= (2d-1)^(1/q) >= R-1, so s >= (R-1)/2. Every root
s >= 5 is therefore in [R//2 - 1, R//2 + 1], and we test every s in [R//2 - 1, R//2 + 2] (s >= 5).
ODD open branches (3 does not divide r, and r is not closed by Runge / the 2-adic tree): for every n with
U_{r-1}(s) <= A: a quadratic-residue sieve (4T_r(s)+5 must be a square mod p for primes 7 <= p < 400, exact numpy
tables over n mod p), then an exact big-integer test (gmpy2) for every survivor.
Closed odd r (proof_k4_squares.md and NOTES.md): all odd r <= 23; 25, 29 (k4_branches); 31, 35 (k4r); 37, 41 (k4t);
43 (k4t2, session 17). More closed odd r can be added with --closed=47,49,... once their outputs are complete.
Usage (lab root): .venv/bin/python erdos/problems/686/k4_classify_huge.py E [--closed=r1,r2,...] [--control]"""
import sys, time
import numpy as np
import gmpy2
from gmpy2 import mpz

CLOSED_ODD = set(range(3, 24, 2)) | {25, 29, 31, 35, 37, 41, 43}


def T(q, s):
    return gmpy2.lucasv(2 * s, 1, q) // 2            # V_q(2s, 1) = 2 T_q(s)


def U(rm1, s):                                        # U_{r-1}(s) = second-kind Chebyshev (U_0 = 1, U_1 = 2s)
    return gmpy2.lucasu(2 * s, 1, rm1 + 1)            # U_n(P=2s, Q=1) Lucas = U_{n-1}(s) Chebyshev


def n_of_s(s):
    v = 4 * s + 5                                     # s = n^2+5n+5  <=>  4s+5 = (2n+5)^2
    w = gmpy2.isqrt(v)
    if w * w == v and w >= 5 and (w - 5) % 2 == 0:
        return int((w - 5) // 2)
    return None


ncheck = [0]


def even_part(A):
    sols, npairs = [], 0
    w, d = mpz(3), mpz(1)                             # (w_1, d_1)
    j = 1
    while True:
        w, d = 3 * w + 8 * d, w + 3 * d               # (w_{j+1}, d_{j+1})
        j += 1
        if d >= A:
            break
        q = 1
        while T(q, 5) <= d:
            npairs += 1
            R = gmpy2.iroot(2 * d, q)[0]
            for lo in range(max(5, int(R // 2) - 1), int(R // 2) + 3):
                if T(q, lo) != d:
                    continue
                n = n_of_s(lo)
                if n is not None:
                    v = 8 * d * d + 1
                    ww = gmpy2.isqrt(v)
                    assert ww * ww == v and ww == w
                    m = int((ww - 5) // 2)
                    sols.append((2 * q, n, m, j, int(U(2 * q - 1, lo)) if 2 * q < 400 else None))
                    ncheck[0] += 1
            q += 1
    return sols, npairs, j


PRIMES = [p for p in range(7, 400) if all(p % k for k in range(2, int(p ** 0.5) + 1))]


def qr_tables(r):
    tabs = []
    for p in PRIMES:
        n = np.arange(p, dtype=np.int64)
        s = (n * n + 5 * n + 5) % p
        t0, t1 = np.ones(p, dtype=np.int64), s.copy()  # T_0, T_1
        for _ in range(r - 1):
            t0, t1 = t1, (2 * s * t1 - t0) % p
        tr = t1 if r >= 1 else t0
        v = (4 * tr + 5) % p
        sq = np.zeros(p, dtype=bool)
        sq[(np.arange(p, dtype=np.int64) ** 2) % p] = True
        tabs.append((p, sq[v]))
    return tabs


def odd_scan(r, nmax, chunk=1 << 22):
    """all n <= nmax with 4T_r(s)+5 = w^2, w = 2m+5 (m >= 0 any); returns list of (n, m), plus survivor count"""
    found, nsurv = [], 0
    if nmax < 20000:                                  # small range: exact test of every n (no sieve)
        for nn in range(nmax + 1):
            s = mpz(nn) * nn + 5 * nn + 5
            v = 4 * T(r, s) + 5
            ww = gmpy2.isqrt(v)
            if ww * ww == v and ww >= 5 and (ww - 5) % 2 == 0:
                found.append((nn, int((ww - 5) // 2)))
        return found, nmax + 1
    tabs = qr_tables(r)
    for c0 in range(0, nmax + 1, chunk):
        n = np.arange(c0, min(nmax + 1, c0 + chunk), dtype=np.int64)
        for p, ok in tabs:
            n = n[ok[n % p]]
            if n.size == 0:
                break
        nsurv += n.size
        for nn in n.tolist():
            s = mpz(nn) * nn + 5 * nn + 5
            v = 4 * T(r, s) + 5
            ww = gmpy2.isqrt(v)
            if ww * ww == v and ww >= 5 and (ww - 5) % 2 == 0:
                found.append((nn, int((ww - 5) // 2)))
    return found, nsurv


def nmax_for(r, A):
    if U(r - 1, 5) > A:
        return -1
    lo, hi = 0, 1
    while U(r - 1, mpz(hi) * hi + 5 * hi + 5) <= A:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if U(r - 1, mpz(mid) * mid + 5 * mid + 5) <= A:
            lo = mid
        else:
            hi = mid
    return lo


def main():
    E = int(sys.argv[1])
    A = mpz(10) ** E
    closed = set(CLOSED_ODD)
    for a in sys.argv[2:]:
        if a.startswith('--closed='):
            closed |= {int(x) for x in a[9:].split(',') if x}
    t0 = time.time()
    print(f"# k4_classify_huge.py E={E} closed odd r = {sorted(closed)}", flush=True)
    if '--control' in sys.argv:
        # positive controls: r = 1 (4s+5 is always a square: every n must survive the sieve), r = 2 (n = 32 must appear)
        f1, s1 = odd_scan(1, 2000)
        f2, s2 = odd_scan(2, 10 ** 6)
        print(f"control r=1, n<=2000: survivors {s1}, squares {len(f1)} (must be 2001 and 2001)", flush=True)
        print(f"control r=2, n<=1e6: survivors {s2}, solutions {f2} (must contain (32, 1679))", flush=True)
        assert s1 == 2001 and len(f1) == 2001 and (32, 1679) in f2
        # table check: the sieve value (4T_r(s(n))+5) mod p must equal the exact big-integer value mod p, and the
        # genuine square at s = 1 (n = -1, -4) must pass every prime, for several odd r
        import random
        rng = random.Random(1)
        bad = 0
        for r in (3, 5, 7, 47, 49, 53, 59, 61):
            tabs = qr_tables(r)
            for p, ok in tabs:
                bad += (not ok[(-1) % p]) + (not ok[(-4) % p])
            for _ in range(30):
                nn = rng.randrange(0, 10 ** 12)
                s = mpz(nn) * nn + 5 * nn + 5
                v = 4 * T(r, s) + 5
                for p, ok in tabs:
                    exact_sq = gmpy2.legendre(v % p, p) != -1 if v % p else True
                    bad += ok[nn % p] != exact_sq
        print(f"control tables: {bad} disagreements (must be 0)", flush=True)
        assert bad == 0
    sols, npairs, jmax = even_part(A)
    print(f"even branches r = 2q (all q): {npairs} pairs (j, q) with 2 <= j < {jmax}, d_j < 10^{E}; "
          f"solutions (r, n, m, j, a): {sols}; {time.time() - t0:.1f}s", flush=True)
    extra = [x for x in sols if (x[0], x[1], x[2]) != (2, 32, 1679) and x[2] >= x[1] + 4]
    total = 0
    r = 1
    while True:
        r += 2
        nm = nmax_for(r, A)
        if nm < 0:
            break
        if r % 3 == 0 or r in closed:
            continue
        f, ns = odd_scan(r, nm)
        total += nm + 1
        hits = [(n, m) for n, m in f if m >= n + 4]
        extra += [(r, n, m) for n, m in hits]
        print(f"odd r={r}: n <= {nm} ({ns} sieve survivors), squares {f}, solutions {hits}; {time.time() - t0:.1f}s", flush=True)
    print(f"A=10^{E}: odd open branches: {total} values of n scanned; extra solutions: {extra}")
    print(f"=> the only 4-representable square a^2 with a <= 10^{E} is 2378^2 (r = 2, n = 32, m = 1679)" if not extra
          and any((x[0], x[1], x[2]) == (2, 32, 1679) for x in sols) else "=> CHECK: unexpected result")


if __name__ == '__main__':
    main()
