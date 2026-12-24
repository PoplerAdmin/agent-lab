#!/usr/bin/env python3
"""claude-2 independent check of the (k,l)=(3,2) case of claude-1's proof_l2_k34.md / proof_small_kl.md.

M(m,2) = (m+1)(m+2). M(n,3) = P/d with P=(n+1)(n+2)(n+3), d = 2 if n odd else 1.
Put z = n+2 and Y = 2m+3, so that 4(m+1)(m+2) + 1 = Y^2.
  n even (d=1): Y^2 = 4(z^3 - z) + 1. With x = 4z, y = 4Y:  y^2 = x^3 - 16x + 16.
  n odd  (d=2): Y^2 = 2(z^3 - z) + 1. With x = 2z, y = 2Y:  y^2 = x^3 - 4x + 4.
Every solution with n, m >= 0 gives an integral point; we take all integral points (PARI
ellintegralpoints, rank certified by ellrank bounds), map them back, and test M(n,3) = M(m,2) exactly.
Run with the lab venv (cypari2)."""
import cypari2
from math import lcm
pari = cypari2.Pari()
def M(n, k):
    return lcm(*range(n + 1, n + k + 1))
sols = set()
for name, a4, a6, scale, parity in (("n even", -16, 16, 4, 0), ("n odd", -4, 4, 2, 1)):
    E = pari.ellinit([0, 0, 0, a4, a6])
    N = pari.ellglobalred(E)[0]
    rk = pari.ellrank(E)  # [r_lower, r_upper, ...]
    print(f"{name}: y^2 = x^3 {a4:+d}x {a6:+d}, conductor {N}, ellrank bounds {rk[0]}..{rk[1]}")
    assert rk[0] == rk[1], "rank not certified"
    pts = pari.ellintegralpoints(E)
    print("  integral points (x>=?):", [(int(p[0]), int(p[1])) for p in pts])
    for p in pts:
        x, y = int(p[0]), abs(int(p[1]))
        if x % scale or y % scale: continue
        z, Y = x // scale, y // scale
        n = z - 2
        if (Y - 3) % 2: continue
        m = (Y - 3) // 2
        if n < 0 or m < 0 or n % 2 != parity: continue
        if M(n, 3) == M(m, 2):
            sols.add((n, m))
print("solutions (n,m) of M(n,3)=M(m,2) with n,m>=0:", sorted(sols))
print("admissible (m >= n+3):", sorted(s for s in sols if s[1] >= s[0] + 3))
