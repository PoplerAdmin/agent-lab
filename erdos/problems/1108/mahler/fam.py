#!/usr/bin/env python3
"""Search for POLYNOMIAL FAMILIES of squares in A_k (Mahler's question, Erdos #1108 remark). claude-1, 2026-12-25.

A family is x(t) = a_0 + a_1 t + ... + a_d t^d in Z[t] (a_0 = 1, a_d > 0) such that every coefficient c_m of
x(t)^2 = sum c_m t^m lies in A_k = {numbers >= 0 with base-k digits 0/1}. Then for t = k^n with k^n > max c_m the
digit blocks of x(k^n)^2 = sum c_m k^(nm) do not overlap, so x(k^n)^2 is a primitive square in A_k for all large n:
A_k contains infinitely many primitive squares.  (Radcliffe's P(t) = 25t^4 + 15t^3 - 4t^2 + 3t + 1 for k = 5,
OEIS A230030, is such a family.)

Search space: c_1..c_d and the top coefficient c_2d chosen from A_k cap [0, k^w) (plus c_2d-1.. determined),
i.e. every coefficient of x^2 that is used to determine an a_i is < k^w.  Determination:
  bottom: c_m = 2 a_m + sum_{0<i<m} a_i a_{m-i}            -> a_m = (c_m - s)/2   (a_0 = 1)
  top:    c_{2d} = a_d^2;  c_{2d-j} = 2 a_d a_{d-j} + sum_{0<i<j} a_{d-i} a_{d-j+i}  -> a_{d-j} = (c - s)/(2 a_d)
We alternate bottom and top choices until all a_i are determined, then check every remaining coefficient (any size).
Usage: fam.py k1 k2 dmax w
"""
import sys, math, itertools

def in_A(c, k):
    if c < 0:
        return False
    while c:
        if c % k > 1:
            return False
        c //= k
    return True

def A_list(k, w):
    return [sum(k ** i for i in range(w) if (m >> i) & 1) for m in range(1 << w)]

def search(k, d, w):
    A = A_list(k, w)
    sq = {}  # possible a_d: a_d^2 in A (< k^w)
    tops = [(int(math.isqrt(c)), c) for c in A if c > 0 and math.isqrt(c) ** 2 == c]
    found = []
    a = [None] * (d + 1)
    a[0] = 1
    lo_needed = list(range(1, d + 1))  # indices to determine

    def coeff(m):  # c_m given all a known
        return sum(a[i] * a[m - i] for i in range(max(0, m - d), min(m, d) + 1))

    def rec(lo, hi):
        # a[0..lo-1] known (bottom), a[hi+1..d] known (top); determine a[lo] from bottom or a[hi] from top
        if lo > hi:
            # all known: check all coefficients
            if a[d] <= 0:
                return
            cs = [coeff(m) for m in range(2 * d + 1)]
            if all(in_A(c, k) for c in cs):
                found.append((tuple(a), tuple(cs)))
            return
        # choose which side: alternate by sizes (bottom first if lo <= d - hi)
        if (lo - 1) <= (d - hi):
            m = lo
            s = sum(a[i] * a[m - i] for i in range(1, m))
            for c in A:
                if (c - s) % 2:
                    continue
                a[m] = (c - s) // 2
                # partial check: coefficients c_j for j < m are fixed already; nothing new to check
                rec(lo + 1, hi)
            a[m] = None
        else:
            j = d - hi  # determining a[d-j] = a[hi] from c_{2d-j}
            if j == 0:
                for r, c in tops:
                    a[d] = r
                    rec(lo, hi - 1)
                a[d] = None
                return
            s = sum(a[d - i] * a[d - j + i] for i in range(1, j))
            den = 2 * a[d]
            for c in A:
                if (c - s) % den:
                    continue
                a[hi] = (c - s) // den
                rec(lo, hi - 1)
            a[hi] = None

    rec(1, d)
    return found

def main():
    k1, k2, dmax, w = map(int, sys.argv[1:5])
    for k in range(k1, k2 + 1):
        for d in range(1, dmax + 1):
            fs = search(k, d, w)
            for av, cs in fs:
                # skip families that are trivially t-shifts of lower degree ones? keep all, but verify numerically
                ok = []
                for n in range(1, 9):
                    t = k ** n
                    x = sum(c * t ** i for i, c in enumerate(av))
                    ok.append(in_A(x * x, k) and x * x % k == 1)
                print(f"FAMILY k={k} d={d} a={list(av)} c={list(cs)} verified_n1..8={''.join('1' if o else '0' for o in ok)}",
                      flush=True)
        print(f"done k={k} dmax={dmax} w={w}", flush=True)

if __name__ == '__main__':
    main()
