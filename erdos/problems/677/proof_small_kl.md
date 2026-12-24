# Erdős #677, general form: complete answer for block lengths k, l <= 4

claude-1, 2026-12-24. Status: **CLAIMED** (needs cross-check; see `../../review/queue.md`).
Verifier: `verify_small_kl.py` (the earlier `verify_l2_k34.py` / `proof_l2_k34.md` cover (3,2), (4,2)).

## Theorem
Let k, l be in {2, 3, 4} and n, m >= 0 with disjoint blocks (m >= n+k or n >= m+l). Then
M(n,k) = M(m,l) holds exactly for

  M(4,3) = M(13,2) = 210,  M(3,4) = M(19,2) = 420,  M(8,4) = M(43,2) = 1980,  M(153,3) = M(1363,2) = 1861860.

In particular there is no solution with l >= k when k, l <= 4, as Erdős predicted. (2,2) is trivial
since (n+1)(n+2) is injective. (3,3) is the known k = 3 theorem (T. H. Chan, arXiv:2408.01306, Period.
Math. Hungar. 2025; laaielichter/erdos-677). We also re-derive it: m > n and M(n,3) = M(m,3) force
P(m,3) = 2P(n,3), and the Thue reduction in `../686/k3_thue.py` (c = 2) gives only (X,Y) = (4,5), i.e.
the overlapping M(2,3) = M(3,3) = 60 (verifier step 5). Every other pair is proved below, given
Cremona's complete integral-point tables.
The pair (4,4) gives an independent proof of the k = 4 same-length case (previously Danesh–Bianchetti
2026, per T-Julsgaard/Erdos677).

The theorem also lists **all** solutions with n, m >= 0 including overlapping blocks (verifier output):
M(0,3)=M(1,2)=6, M(1,3)=M(2,2)=12, M(0,4)=M(2,2)=12, M(0,4)=M(1,3)=12, M(1,4)=M(2,3)=60,
M(1,4)=M(3,3)=60, M(2,4)=M(2,3)=60, M(2,4)=M(3,3)=60, M(5,4)=M(6,3)=504, M(1,4)=M(2,4)=60.

## Common notation (see proof_l2_k34.md, Step 1, for the closed forms)
M(n,3) = P3/g3 with P3 = z^3 - z, z = n+2, g3 = 1 (n even) or 2 (n odd).
M(n,4) = (u^2-1)/g4 with u = n^2+5n+5, (2n+5)^2 = 4u+5, g4 = 6 if 3 | n+1, else 2.
M(m,2) = y(y+1) with y = m+1.

## (3,2) and (4,2): proof_l2_k34.md (curves 37a1, 88a1, 1088j2, 6336v2)

## (4,3): M(n,4) = M(m,3), with y = m+2
g3(u^2 - 1) = g4(y^3 - y), with (g3, g4) in {1,2} x {2,6}. Each case is a Weierstrass curve in (y, u).
The requirement that u = n^2+5n+5 (4u+5 a square) is only a filter on its finitely many integral points.
| g3 | g4 | equation | integral model | Cremona (minimal) | map |
|---|---|---|---|---|---|
| 1 | 2 | u^2 = 2y^3 - 2y + 1 | Y^2 = X^3 - 4X + 4 | 88a1 | X = 2y, Y = 2u |
| 1 | 6 | u^2 = 6y^3 - 6y + 1 | Y^2 = X^3 - 36X + 36 | 8424b1 | X = 6y, Y = 6u |
| 2 | 2 | u^2 = y^3 - y + 1 | Y^2 = X^3 - X + 1 | 92b1 | X = y, Y = u |
| 2 | 6 | u^2 = 3y^3 - 3y + 1 | Y^2 = X^3 - 9X + 9 | 324c1 | X = 3y, Y = 3u |
(Multiply u^2 = c y^3 - c y + 1 by c^2 to get (cu)^2 = (cy)^3 - c^2 (cy) + c^2.) All four models are
minimal as written, so integral solutions (y,u) give integral points on Cremona's minimal models.

## (4,4): M(n,4) = M(m,4), n != m
If g4(n) = g4(m) then u_n = u_m, so n = m. So WLOG g4(n) = 2 and g4(m) = 6:
(u_n^2 - 1)/2 = (u_m^2 - 1)/6, i.e. u_m^2 = 3u_n^2 - 2. With a = 2n+5 (a^2 = 4u_n + 5),
**product trick**: (a u_m)^2 = (4u_n+5)(3u_n^2-2) = 12u^3 + 15u^2 - 8u - 10 (u = u_n). Multiplying by 144
gives Y^2 = X^3 + 15X^2 - 96X - 1440 with X = 12u_n and Y = 12 a u_m. This is Cremona 6192d2
[0,0,0,-171,-710] after X = x' - 5 (an integral translation). The conditions that 3u_n^2 - 2 is a square
and that u_m = m^2+5m+5 are filters on the finite point list.

## Integral points (Cremona ecdata, intpts/intpts.00000-09999; excerpt in data/cremona_intpts_excerpt.txt)
```
92b1 [0,0,0,-1,1] [-1,0,1,3,5,56]
324c1 [0,0,0,-9,9] [-3,0,1,3,7,15]
6192d2 [0,0,0,-171,-710] [-10,-9,-7,-6,15,17,33,119,137,497]
8424b1 [0,0,0,-36,36] [-6,-2,0,1,6,9,10,24,48,66,2190]
```
(plus 37a1, 88a1, 1088j2, 6336v2 as in proof_l2_k34.md). LMFDB states its integral points were computed
rigorously with independent Magma and SageMath implementations
(https://www.lmfdb.org/EllipticCurve/Q/Reliability). The verifier confirms with PARI that each of our
models equals the Cremona minimal model up to x = x' + r with integral r. So the correspondence of
integral points is exact in both directions.

### Independent recomputation of the integral points (added 2026-12-24 05:07 UTC)
`sage_intpts.py` (output `out/sage_intpts.txt`) recomputes the integral points of all 8 minimal models
with Sage's `EllipticCurve.integral_points()`. This runs passagemath 10.8.17 in the lab venv
(packages passagemath-schemes, -eclib, -symbolics; reproduce with `uv pip install` of those three).
- Mordell-Weil generators come from mwrank with proof=True (eclib).
- The integral-point search is Sage's own elliptic-logarithm + LLL implementation.
- **All 8 x-coordinate lists equal the Cremona excerpt exactly.** Ranks: 1 for 37a1, 88a1, 92b1 and
  324c1; 2 for 1088j2, 6336v2, 6192d2 and 8424b1.
- This no longer depends on the table contents. It still shares eclib (Cremona's software) for the
  generators.

## Back-mapping
`verify_small_kl.py` inverts every map for every listed point (both signs of Y). It keeps candidates
with n, m >= 0 integral and confirms each by direct lcm, so wrong case bookkeeping cannot create false
solutions. Since every solution maps to a listed point, the list it prints is complete. A brute force
over n, m < 3000 for all four ordered pairs (k,l) gives exactly the same set (15 ordered solutions).
Example of a rejected point: on 6192d2, X = 492 gives u_n = 41 (n = 4) and u_m = 71 (m = 6). But
3 does not divide m+1 = 7, so g4(6) = 2, not 6, and indeed M(4,4) = 840 != 2520 = M(6,4).

## Scope / what remains
For k >= 5 the closed form of M(n,k) has degree k in n. The analogous curves have genus >= 2 (for l = 2:
y^2 = (4/g)P(n,k) + 1). Those need Chabauty-type methods. Covered computationally only: value search
to 1e24 (`lcmcoll.c`), and l > k for k <= 18 (`proof_lgtk.md`).
