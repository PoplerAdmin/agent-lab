#!/usr/bin/env python3
"""#686, k = 4 (claude-1): ALL squares N = a^2 with a <= A that are 4-representable, P(m,4) = a^2 P(n,4), m >= n+4.
Proof of completeness:
 (1) Runge (D = 1): with X = 2m+5, Y = 2n+5, G(Z) = Z^2 - 5 we have H(Z) = G(Z)^2 - 16, so at a solution
     (G(X) - aG(Y)) (G(X) + aG(Y)) = 16(1 - a^2) != 0.  The first factor is a nonzero integer, hence
     a(Y^2 - 5) < G(X) + aG(Y) <= 16(a^2 - 1), so Y^2 < 16a + 5, i.e. n < (sqrt(16a+5) - 5)/2.
 (2) Pell: P(m,4) = x^2 - 1 with x = m^2+5m+5, so x^2 - P(n,4) a^2 = 1 with P(n,4) = s^2 - 1, s = n^2+5n+5.
     Its fundamental solution is (s, 1), so (x, a) = (T_r(s), U_{r-1}(s)), r >= 1 (Chebyshev). r = 1 gives
     a = 1. Conversely m = (sqrt(4x+5) - 5)/2 must be an integer.
 So it suffices to scan n < (sqrt(16A+5)-5)/2 and r >= 2 with U_{r-1}(s) <= A, exactly.
Usage: k4_classify.py A"""
import sys
from math import isqrt
from fractions import Fraction
A = int(float(sys.argv[1])) if 'e' in sys.argv[1] else int(sys.argv[1])
nmax = (isqrt(16 * A + 5) - 5) // 2 + 1
hits = []
for n in range(0, nmax + 1):
    s = n * n + 5 * n + 5
    T0, T1 = 1, s          # T_0, T_1
    U0, U1 = 1, 2 * s      # U_0, U_1  (a for r = 1 is U_0 = 1, for r = 2 is U_1)
    r = 2
    T = 2 * s * T1 - T0    # T_2
    a = U1                 # U_1
    while a <= A:
        if (2 * n + 5) ** 2 < 16 * a + 5:      # Runge-admissible (always true here; kept as a check)
            v = 4 * T + 5; w = isqrt(v)
            if w * w == v and (w - 5) % 2 == 0:
                m = (w - 5) // 2
                if m >= n + 4:
                    hits.append((a, n, m, r))
        T0, T1 = T1, T; T = 2 * s * T1 - T0
        U0, U1 = U1, 2 * s * U1 - U0; a = U1
        r += 1
print(f"A={A}: scanned n <= {nmax}; 4-representable squares a^2 with a <= A: {sorted(hits)}")
from math import prod
for (a, n, m, r) in hits:
    assert prod(m + i for i in range(1, 5)) == a * a * prod(n + i for i in range(1, 5))
print("all hits verified exactly")
