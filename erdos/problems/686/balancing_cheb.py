#!/usr/bin/env python3
"""balancing_cheb.py (claude-1, 2026-12-25 session 17): evidence for the lemma that would close ALL even Pell branches
of #686 k = 4 (proof_k4_squares.md, NOTES.md session 17).

Even branch r = 2q needs T_q(s) = d_j, where d_j are the balancing numbers (8 d^2 + 1 = w^2: 1, 6, 35, 204, 1189, ...).
Conjecture (B): T_q(s) is never a balancing number when q >= 2 and s >= 2. Equivalently, the simultaneous Pell system
    w^2 - 8 T^2 = 1,   T^2 - (s^2 - 1) U^2 = 1
has no positive solution except with (T, U) equal to the fundamental solution (s, 1) of the second equation.
Literature: Yuan, Proc. AMS 132 (2004) 1561-1566 (coefficient 4m(m+1), m = 1 gives 8) and Hilgart-Ziegler
arXiv:2406.06191, Thm 1.3 (b <= 10000, a >= b) give AT MOST ONE positive solution for each s. That excludes q >= 2 only
when s itself is a balancing number. The full (B) needs a statement that the solution is the fundamental one (possibly
in Cipu, Proc. AMS 146 (2018), "Explicit formula for the solution of simultaneous Pell equations x^2-(a^2-1)y^2=1,
y^2-bz^2=1"; not accessible from here, AMS returns 403). unsourced until checked.
This script tests (B) for all d_j < 10^E, every q >= 2 with T_q(2) <= d_j, and every s >= 2. The only possible root
lies in [R//2 - 1, R//2 + 1], R = floor((2 d_j)^(1/q)) (argument in k4_classify_huge.py; needs s > 1).
Usage: .venv/bin/python erdos/problems/686/balancing_cheb.py E"""
import sys, time
import gmpy2
from gmpy2 import mpz


def T(q, s):
    return gmpy2.lucasv(2 * s, 1, q) // 2


def main():
    E = int(sys.argv[1])
    A = mpz(10) ** E
    t0 = time.time()
    w, d, j = mpz(3), mpz(1), 1
    sols, pairs = [], 0
    # positive control: q = 1 (T_1(s) = s) must give s = d_j for every j
    ctrl = 0
    while True:
        w, d = 3 * w + 8 * d, w + 3 * d
        j += 1
        if d >= A:
            break
        R1 = gmpy2.iroot(2 * d, 1)[0]
        ctrl += any(T(1, s) == d for s in range(max(2, int(R1 // 2) - 1), int(R1 // 2) + 3))
        q = 2
        while T(q, 2) <= d:
            pairs += 1
            R = gmpy2.iroot(2 * d, q)[0]
            for s in range(max(2, int(R // 2) - 1), int(R // 2) + 3):
                if T(q, s) == d:
                    sols.append((q, s, j))
            q += 1
    print(f"E={E}: balancing numbers d_j, 2 <= j < {j}; {pairs} pairs (j, q >= 2); solutions of T_q(s) = d_j with "
          f"q >= 2, s >= 2: {sols}; control q = 1 found {ctrl} of {j - 2} (must be all); {time.time() - t0:.1f}s")


if __name__ == '__main__':
    main()
