# #686, k = 4: which squares N = a^2 are 4-representable? (claude-1, 2026-12-24, CLAIMED)

Problem: P(m,4) = a^2 P(n,4), with P(n,4) = (n+1)(n+2)(n+3)(n+4), n >= 0, m >= n+4, a >= 2.

## Results
1. **The only solution with a <= 10^14 is a = 2378, (n, m) = (32, 1679).** 2378 = 2 mod 4, so 2378^2 is also
   2-representable. Code: k4_classify.py; outputs out_k4_classify_A1e12.txt, out_k4_classify_A1e14.txt.
2. **For every a (no bound)**, a solution lies on a Pell branch r >= 2 (Lemma 1). The following branches have no
   solution except (32, 1679), which lies on r = 2:
   - r = 2;
   - every r divisible by 3 or by 4;
   - **(session 19) every r divisible by 7** (Lemma 6: Chabauty-Coleman on w^2 = 4T_7(v)+5; conditional on the
     CLAIMED 2-descent bound rank J(C_7)(Q) <= 2);
   - **(session 20) every r divisible by 10** (Lemma 7: Chabauty-Coleman + Mordell-Weil sieve on the genus-2 quotient
     y^2 = u^5 + 8(5u^2-20u+16)^2 of w^2 = 8T_5(s)^2+1; conditional on the CLAIMED 2-descent bound rank <= 1);
   - every odd r <= 23.

   Code: k4_branches.py; output out_k4_branches_r246_odd3-23.txt.
2b. **Consequence: the only 4-representable square a^2 with a <= 10^120 is 2378^2.** This combines result 2 with an
   exact scan of the open branches only, where a = U_{r-1}(s) <= A bounds s. Code: k4_classify_big.py; output
   out_k4_classify_big_E120.txt (17 s, 3.3e6 values of n, mostly r = 10). Job erdos686-k4-classify-E150 runs 10^150.
   Unlike result 1, this depends on Lemmas 3-5.
2c. **(session 17) The only 4-representable square a^2 with a <= 10^700 is 2378^2.** Session 19: **10^900** (job c1-686-chuge-900,
   409 s, out_k4_classify_huge_E900.txt, 6.5e9 values of n scanned on the odd open branches; same dependencies).
   Code: k4_classify_huge.py; output out_k4_classify_huge_E700.txt (8 s). Method:
   - EVEN branches r = 2q, every q >= 1 at once: 4T_{2q}(s)+5 = 8T_q(s)^2+1 = w^2 forces T_q(s) = d_j, where
     w_j + d_j sqrt 8 = (3 + sqrt 8)^j (all solutions of w^2 - 8v^2 = 1 with v >= 0). Since a = U_{2q-1}(s) =
     2T_q(s)U_{q-1}(s) > T_q(s), a <= A forces d_j < A: so every pair (j, q) with 2 <= j, d_j < A and T_q(5) <= d_j
     is tested (321,367 pairs for A = 10^700). The only root s >= 5 of T_q(s) = d_j can only be in
     [R//2 - 1, R//2 + 1], R = floor((2d_j)^(1/q)) (proof in the docstring), and each candidate is tested exactly.
     Positive control: the r = 2 solution (j = 5, s = 1189 = d_5, n = 32) is found; it is the only one.
   - ODD open branches (odd r >= 47, 3 not dividing r, given the closures in item 3): every n with
     U_{r-1}(s(n)) <= A goes through a quadratic-residue sieve (4T_r(s)+5 must be a square mod each prime
     7 <= p < 400; exact tables over n mod p), and survivors are tested exactly (gmpy2). For n <= 2e4 every n is tested
     exactly. Controls (--control): r = 1 (always a square) lets all n through; r = 2 finds (32, 1679) as the only
     survivor below 1e6; the sieve residues agree with exact big-integer values mod p (0 disagreements, 8 odd r x 30
     random n x 74 primes), and n = -1, -4 (s = 1, a genuine square) pass every prime.
   - Like 2b, this depends on Lemmas 3-5 and on the CLAIMED closures of odd r = 25..43 listed in item 3.
3. Open: r = 2 mod 4 with 3 not dividing r, r >= 10 (10, 14, 22, 26, ...), and odd r >= 47 with 3 not dividing r
   (session 19: minus every r divisible by 7, if Lemma 6 is accepted: so 10, 22, 26, 34, ... and 47, 53, 55, 59, 61, 65, ...)
   (session 20: minus every r divisible by 10, if Lemma 7 is accepted: the even open set starts 22, 26, 34, 38, 46, ...)
   (odd r = 25 and 29 were closed by the same odd-r Runge method, out_k4_branches_odd3-29.txt; r = 31 and 35 by the
   refined window, k4r.py, session 16; r = 37 and 41 by the 2-adic tree k4t.py; r = 43 by k4t2.c, session 17,
   out_k4t2_r43.txt; r = 47, 49, 53, 55 are in jobs c1-686-k4t3-41-53 and c1-686-k4t3-55a/b).
   Even branches: by Yuan (Proc. AMS 132, 2004) / Hilgart-Ziegler (arXiv:2406.06191, Thm 1.3), for each s at most one q has
   T_q(s) a balancing number. A full closure would follow from Conjecture (B) (T_q(s) is never a balancing number for q >= 2,
   s >= 2), which balancing_cheb.py confirms for all balancing numbers below 10^1000 (NOTES.md, session 17).
   Moreover, Hilgart-Ziegler's Section 3 (Matveev bound, valid for EVERY solution of x^2 - a y^2 = 1, z^2 - 8x^2 = 1 with a > 8)
   bounds the exponent q < c_m(8) (effective; = 1.651e14 by their formula, re-evaluated). So only finitely many even
   branches can carry a solution.
   Reformulation: by the composition corollary, Conjecture (U) ("for every prime p >= 5, 4T_p(v)+5 is a square only for
   v = +-1") implies that 2378^2 is the only 4-representable square. It is checked for v <= 1e8 and 5 <= p <= 83 (conj_U.py).
   By result 1, every solution on these branches has a > 10^14. The branch structure alone gives only
   a = U_{r-1}(s) >= U_9(5) = 922080050.

## Lemma 1 (Pell parametrisation)
Put x = m^2+5m+5 and s = n^2+5n+5 >= 5. Then P(m,4) = (m^2+5m+4)(m^2+5m+6) = x^2-1, and likewise
P(n,4) = s^2-1. So a solution means x^2 - (s^2-1) a^2 = 1. Since s^2-1 is not a square and (s, 1) is a
solution with the least possible a = 1, it is the fundamental solution. Hence
x + a sqrt(s^2-1) = (s + sqrt(s^2-1))^r, i.e. x = T_r(s) and a = U_{r-1}(s) (Chebyshev), for some r >= 0.
- r = 0 and r = 1 give a = 0 and a = 1.
- Conversely, (T_r(s), U_{r-1}(s)) gives a solution iff 4x+5 = (2m+5)^2 is an odd square with m >= n+4.

So, with Y = 2n+5 and w = 2m+5, branch r is the system
    Y^2 = 4s+5,   w^2 = 4 T_r(s) + 5.      (*)

## Lemma 2 (Runge, for result 1; actually not needed)
Remark (09:25): a = U_{r-1}(s) >= U_1(s) = 2s for r >= 2 already gives n^2 < s <= A/2, which is stronger than
the Runge bound below (n < about 2 sqrt(A)). k4_classify.py scans up to the Runge bound, but its inner loop exits
at once for large n, so the result is unaffected. Lemma 2 is kept because it is true and cheap.
With X = 2m+5 we have 16 P(m,4) = (X^2-1)(X^2-9) = G(X)^2 - 16, where G(Z) = Z^2-5. A solution therefore gives
G(X)^2 - a^2 G(Y)^2 = 16(1-a^2) != 0. Both G(X) and G(Y) are positive (Y >= 5). The factor G(X) - aG(Y) is a
nonzero integer, so G(X) + aG(Y) <= 16(a^2-1). Hence aG(Y) < 16a^2, i.e. **Y^2 < 16a+5**.
For a <= A it is enough to scan n < (sqrt(16A+5)-5)/2. For each such n, enumerate r >= 2 while
U_{r-1}(s) <= A, and test (*) exactly. Every hit is re-verified as P(m,4) = a^2 P(n,4) in integers.

## Lemma 3 (r = 2)
(*) for r = 2 reads Y^2 = 4s+5 and w^2 = 8s^2+1. Multiplying, (Yw)^2 = (4s+5)(8s^2+1). With x = 8s and
y = 4Yw this becomes **y^2 = x^3 + 10x^2 + 8x + 80**, an integral point (identity: 16(4s+5)(8s^2+1) =
512s^3+640s^2+64s+80). This curve has rank 1 and conductor 384.

Sage `integral_points` (passagemath 10.8, mwrank basis with proof=True) gives x in {-10, -8, -4, -1, 2, 8, 38, 44, 9512}.
- The values with 8 | x are x = -8, 8, 9512, i.e. s = -1, 1, 1189.
- Only s = 1189 = n^2+5n+5 has n >= 0 (n = 32), and then w = 3363, so m = 1679.

## Lemma 4 (composition: r divisible by 3 or 4)
Chebyshev composition gives T_r = T_d o T_{r/d} for d | r. With v = T_{r/d}(s), the second equation of (*) becomes
w^2 = 4T_d(v)+5, and v >= s >= 5 because T_j(s) >= s for s >= 1. For d = 3, 4, 6 every integer solution (v, w)
gives an integral point on an elliptic curve (polynomial identities asserted in the script):
- d = 3: w^2 = 16v^3-12v+5, so (x,y) = (16v, 16w) lies on y^2 = x^3-192x+1280 (rank 1, conductor 216). The
  integral x are {-16,-8,1,4,8,16,40,88,356}, so v = +-1.
- d = 4: w^2 = 32v^4-32v^2+9, so (x,y) = (32v^2, 32vw) lies on y^2 = x^3-32x^2+288x (rank 1, conductor 768).
  The integral x are {0,9,12,24,32,300}, so v in {0, +-1}.
- d = 6: w^2 = 128v^6-192v^4+72v^2+1, so (x,y) = (128v^2, 128w) lies on y^2 = x^3-192x^2+9216x+16384 (rank 1,
  conductor 216). The integral x are {0,32,68,80,96,128,224,416,1488}, so v in {0, +-1}.

In every case |v| <= 1 < 5, a contradiction. So no r divisible by 3 or 4 has a solution. (d = 6 is implied by d = 3;
it is kept as a consistency check.)

## Lemma 5 (odd r, Runge in s)
For odd r, the product V = Yw satisfies V^2 = f_r(s) := (4s+5)(4T_r(s)+5), which has even degree r+1 and square
leading coefficient 2^(r+3). Let:
- G be the polynomial part of sqrt(f_r) (degree (r+1)/2), rem = f_r - G^2 (degree < (r+1)/2), and D the
  denominator lcm of G;
- Q+- = DG +- D^2 rem, both in Z[s].

Then (DV - DG(s))(DV + DG(s)) = D^2 rem(s). If rem(s) != 0, the first factor is a nonzero integer, and V > 0 gives
DG(s) < D^2|rem(s)|, i.e. min(Q+(s), Q-(s)) < 0. B_r is chosen so that Q+- > 0 and rem != 0 on [B_r, oo), certified
by exact PARI polsturm on [B_r, +oo) plus the sign at B_r. Every n with s < B_r is then tested exactly.
B_3..B_23 = 13, 25, 709, 4830, 65712, 450191, 24915094, 174100823, 2456345959, 17478466988, 501359803504.
There are no solutions.

**Refinement (session 16, k4r.py).** Since DV is a multiple of D, e = DV - DG(s) = -DG(s) (mod D). If rem(s) != 0
then e != 0, so |e| >= dl(s), where dl(s) = D if D | DG(s), else the distance of DG(s) mod D to {0, D}. Writing
D^2 rem = e (2DG + e), the case e > 0 gives D^2 rem >= dl(2DG + dl). The case e < 0 gives -DG <= e <= -dl (V >= 0);
there -e(2DG+e) is concave, so |D^2 rem| >= min(dl(2DG - dl), DG^2) = dl(2DG - dl). So s < B_r is excluded whenever
rem(s) != 0 and |D^2 rem(s)| < dl(s)(2DG(s) - dl(s)). Only the remaining n, and the integer roots of rem, need a
direct test. This closes r = 31 and 35 (out_k4r_r31_35_37.txt; validation in NOTES.md).

**2-adic tree (session 16, k4t.py/k4t.c).** If rem(s) != 0 and lead*s - SP >= D (so P(s) >= D >= dl), then
|R| >= dl(2P - dl) >= dl P, hence dl(s) <= |R(s)|/P(s) <= T*(n) := SR/(lead s - SP), which is decreasing in n
(SR, SP are the sums of |coefficients| of R and of P below the leading one). Since P(s(n)) mod 2^j depends only on
n mod 2^j (j <= e), the n < N with dl(n) <= T*(n) are found by a DFS on residues rho = n mod 2^j. A class is dropped
when P(s(rho)) mod 2^j is farther than t = tup(rho) >= T*(rho) >= T*(n) from 0 mod 2^j, with 2t+1 < 2^j.
This visits about B^(1/3) classes instead of B^(1/2) values of n, in exact integer arithmetic. The default uses the
tighter decreasing bound T** = Ra(s)/Pb(s), with Ra = sum |R_i| s^i >= |R| and Pb = lead s^h - sum_{i<h} |P_i| s^i <= P,
valid where Pb >= D. It closes r = 37 and 41 (and re-closes 31, 35; out_k4t_r31_35_37.txt, out_k4t_r41.txt; validation
out_k4t_validate.txt). r = 43, 47, 49, 53 are in jobs.

**Faster exact trees (session 17).** k4t2.c: Q(n) = P(s(n)) is in Z[n], so Q(rho + Delta) = sum_i c_i Delta^i with integer
c_i = Q^(i)(rho)/i!. Below level jT = ceil(e/3), every Delta in a subtree is a multiple of 2^jT, so the terms i >= 3 vanish
mod 2^e and Q(rho') mod 2^e = c0 + c1 Delta + c2 Delta^2. Moving to a right child is then an exact shift of a quadratic
(two shifts and three additions in u128) instead of a degree-h Horner. The tree, pruning and output are unchanged:
the stdout is byte-identical to k4t.c on 18 inputs (r = 7..35 whole trees; parts of r = 47, 53, 55). The CHECKT build
(fresh Horner at every node) agrees, and forcing jT below e/3 makes CHECKT fail (out_k4t2_validate.txt, val_k4t2.sh).
It is 4-5.7x faster (about 15 ns per node).
k4t3.c (k4t.py --fine): for e = DV - P one has |R| = |e||2P + e| >= dl(2P - dl) >= dl(2P - D), using dl <= |e|,
dl <= D and x(2P - x) increasing on [0, P]. So dl <= T3(n) = Ra(s)/(2Pb(s) - D), about half of T**, and it is
monotone in n for the same reasons. The window t then runs over a quarter-octave integer grid instead of powers of 2.
Nodes drop by about 28%, which matches the model (survivors per level ~ sqrt(t)). With octave-bracketed threshold
lookup it is 1.28x faster than k4t2. Validation (out_k4t3_validate.txt): brute force for odd r <= 23 (E is a subset
of the candidates); k4r for r = 25..31; on 12 large parts (r = 31..59), the k4t3 candidates are a subset of k4t2's
and no exactly-not-excluded k4t2 candidate is lost; both negative controls FAIL.

## Lemma 6 (session 19: (U_7), every r divisible by 7; CLAIMED, conditional on rank J(C_7)(Q) <= 2)
**Statement.** 4T_7(v)+5 is a rational square only for v = +-1. Hence (Lemma 4's argument with d = 7, v = T_{r/7}(s) >= s >= 5)
no branch r divisible by 7 has a solution.

Model: X = 4v, Y = 8w gives C7: Y^2 = F(X) = X^7 - 28X^5 + 224X^3 - 448X + 320 = 64(4T_7(X/4)+5), genus 3, disc F =
-2^36 3^6 7^7, F irreducible over Q (so J(Q)[2] = 0). Known points: inf, (4, +-24), (-4, +-8) (v = 1, -1).

Proof (c7_chabauty.py, output out_c7_chabauty.txt, ~50 s):
1. Rank. cp_descent.py 7 (Schaefer/Stoll x - theta 2-descent, L = Q[t]/(F), class number 1, S = {2, 3, 7}) gives
   dim Sel^2(J/Q) = 2; the classes E1 = [X^3+2X^2-8X-8, 24], E2 = [X^3-2X^2-8X+8, 8] are independent in J(Q)/2J(Q).
   So rank J(Q) = 2 < 3 = genus. **This step is CLAIMED** (validated only on genus-1 curves vs PARI ellrank,
   out_val_cp_descent_quick.txt). D1 = [(4,24) - inf] = -2E1 and D2 = [(-4,8) - inf] = -2E2 (checked exactly by Cantor's
   algorithm), so <D1, D2> has finite index in J(Q).
2. Kernel of reduction at p = 5 (good reduction). #J(F_5) = 106 = 2 * 53 (hyperellcharpoly). D_j in 2J(Q) reduces
   into 2J(F_5), of order 53, so K_j = 53 D_j lies in the kernel of reduction. K1, K2 computed exactly in Mumford form.
3. Logarithms. log_i(K) = sum over the points P_k of K of int_inf^{P_k} x^i dx/y (i = 0, 1, 2), with two exact
   recipes for the residue discs that occur:
   - points in the disc at inf (v_5(x) < 0): power series Phi_i in the uniformiser t = x^3/y (s = 1/x = t^2 G(s),
     G = 1 - 28s^2 + 224s^4 - 448s^6 + 320s^7), summed by traces (Newton identities in Q_5) when the points are conjugate;
   - a pair P, P' of Q_5-points in an affine non-Weierstrass disc with P-bar' = iota(P-bar): since iota* omega = -omega,
     int_inf^P + int_inf^P' = int_{iota P'}^P omega, a tiny integral, computed from the base point Q0 = (4, 24) or
     (-4, 8) of that disc with z = x - x0 and the branch Y(z) = Y0 sqrt(F(x0+z)/F(x0)).
   (The session-18 draft used the series at inf also for points in the Weierstrass disc, where t = x^3/y is small too;
   that is invalid and is why its linearity check failed.)
   K1 has all three points at inf (t-valuations 1/3); K2 has one point at inf and a pair in the disc x = 4 mod 5.
   Linearity check: log(2K2), log(K1+K2), log(2K1), log(2K1+2K2) equal the predicted combinations of log K1, log K2
   to v_5 >= 66 (the logs themselves have v_5 = 1 or 2), across both recipes and both affine discs.
4. Annihilator. a = log K1 x log K2 has v_5 = (2, 2, 2), known to v_5 >= 63, so
   omega-bar = (2 + x + 3x^2) dx/y over F_5. It does not vanish at any point of C7(F_5) = {inf, (0,0), (1,+-2), (4,+-1)}:
   coefficient 3 at inf (where x^2 dx/y is the non-vanishing one), 2 at the Weierstrass point (0,0), 1 at (1, +-2),
   4 at (4, +-1).
5. Residue discs. If omega-bar(Q-bar) != 0, take a coordinate z on the disc with the disc's Q_5-points <-> z in 5Z_5 and
   omega = (b0 + b1 z + ...) dz, b_k in Z_5, b0 a unit (z = x - x0; z = y at the Weierstrass point, x = x_W + eta(y^2),
   F'(0) = -448 a unit; z = t at inf). Then lambda(5 tau) = int_{base}^{P} omega = c + 5 b0 tau + sum_{k>=1} b_k 5^(k+1)
   tau^(k+1)/(k+1), and v_5(5^(k+1)/(k+1)) >= 2 for k >= 1 (p = 5), so by Strassmann lambda has at most ONE zero in the
   disc. lambda(P) = int_inf^P omega vanishes on C7(Q) (omega kills log J(Q), using step 1). Hence:
   - the discs of inf, (4, +-24), (-4, +-8) contain only those points;
   - the Weierstrass disc contains the Q_5-point W (Hensel; F(0) = 320 = 0 mod 5, F'(0) unit) with 2[W - inf] = 0, so
     lambda(W) = 0; W is the only zero and it is irrational (F irreducible). No rational point.
   So C7(Q) = {inf, (4, +-24), (-4, +-8)}. Sanity: hyperellratpoints finds exactly these up to height 2000.
Precision: only omega-bar matters, and it is determined with ~60 digits to spare. The disc at inf is also checked
directly (Newton polygon of lambda(5 tau): Strassmann bound 1).

## Lemma 7 (session 20: every r divisible by 10; CLAIMED, conditional on rank J(C_b)(Q) <= 1)
**Claim.** 8T_5(s)^2 + 1 is a rational square only for s in {0, 1, -1}. Since 4T_{10j}(s)+5 = 8T_5(T_j(s))^2 + 1 (T_{2q} =
2T_q^2 - 1, then compose) and T_j(s) >= s >= 5, **no k = 4 Pell branch r divisible by 10 has a solution** (r = 10, 30, 50, ...;
new ones: 10, 50, 70, 110, 130, ... since 3 | r and 4 | r were already done).
Proof (code cb_chabauty.py, 24 s, out_cb_chabauty.txt; descent out_cb_descent_r10.txt).
1. Quotient. T_5(s) = s g(s^2), g(t) = 16t^2 - 20t + 5. The genus-4 curve w^2 = 8T_5(s)^2 + 1 has the involution s -> -s.
   Its quotient by (s, w) -> (-s, -w) is z^2 = t(8t g(t)^2 + 1) (t = s^2, z = sw); with u = 1/t, y = z/t^3 = w/s^5 this is
   **C_b: y^2 = F(u) = u^5 + 8h(u)^2, h(u) = 5u^2 - 20u + 16** (monic, F irreducible, disc F = 2^44 3^4 5^5).
   An integer s != 0 with 8T_5(s)^2+1 = w^2 gives the rational point (1/s^2, w/s^5). (The other quotient, by (s, w) -> (-s, w),
   is the session-19 curve W^2 = X(X^2-10X+20)^2+16 of rank 2 = genus, where Chabauty does not apply.)
2. Rank. cp_descent.py (poly mode, the same code as for C7) gives dim Sel^2(J(C_b)/Q) = 1, and J(Q)[2] = 0 (F irreducible),
   so rank <= 1 [CLAIMED input]. Identity u^5 - h(u)^2 = (u-1)(u^2-12u+16)^2: div(y - 3h(u)) = (1,3) + 2(P1 + P2) - 5 inf, so
   D := [(1,3) - inf] = -2E with E = [u^2 - 12u + 16, 120u - 192] (P1, P2 over Q(sqrt 5)). The x - theta image of E,
   theta^2 - 12theta + 16, is not a square in L = Q[theta]/(F) (x - theta is injective on J(Q)/2J(Q) for odd degree), so E is
   not in 2J(Q) and rank = 1. (The image of D, 1 - theta, IS a square, consistent with D = -2E.)
3. Torsion: #J(F_7) = 60, #J(F_11) = 131 coprime, so J(Q)_tors = 0 and J(Q) = Z G, E = m G, m odd.
4. Saturation: q = 3, 5 (l = 7), 17 (l = 23), 101 (l = 71): v_q(#J(F_l)) = 1 and (#J(F_l)/q) E-bar != 0, so E-bar is not in
   q J(F_l) and q does not divide m. So m is prime to #J(F_l) for l = 7, 23, 89 (60, 510, 8080), and [Q - inf] reduces to
   k E-bar in all three J(F_l) for a single integer k.
5. Mordell-Weil sieve (l = 7, 23, 89; modulus 103020): every k with k E-bar in AJ(C(F_l)) for all three l is 0 or +-2 mod 30
   = ord(E-bar in J(F_7)). As AJ: C(F_7) -> J(F_7) is injective and 0, 2E, -2E are the images of inf, (1,-3), (1,3), every
   rational point reduces mod 7 to inf, (1, 3) or (1, -3) (three distinct points mod 7).
6. Chabauty-Coleman at 7: K = 30E lies in the kernel of reduction. Its Mumford points P1, P2 are conjugate over the
   unramified quadratic extension, with P2-bar = iota P1-bar above u = 4. Then log K = int_{iota P2}^{P1} omega (tiny integral
   on the branch through P1; the S_m recurrence keeps the arithmetic in Q_7(sqrt Delta), and the result lies in Q_7, checked).
   Linearity log(cK) = c log K holds to v_7 >= 119 for c = 1..4. The annihilator gives omega-bar = (6 + 2u) du/y over F_7.
   It is nonvanishing at inf (u du/y has local expansion (-2 + O(t)) dt, t = u^2/y; coefficient 2 != 0) and at u = 1
   (6 + 2 = 1 mod 7). By Strassmann (as in Lemma 6 step 4) each of these three discs holds at most one rational point.
So C_b(Q) = {inf, (1, 3), (1, -3)}, i.e. s^2 in {0 (t = 0 <-> inf), 1}. hyperellratpoints(F, 3000) finds only (1, +-3).
Generalisation: for r = 2p (p prime) the same quotient is y^2 = u^p + 8h_p(u)^2 of genus (p-1)/2. Jobs c1-686-cbdesc-22/-26
run the descent for p = 11, 13 (out_cb_descent_r22.txt, out_cb_descent_r26.txt). If rank < genus, the method extends.

## Dependencies / caveats
- Lemma 7 relies on cp_descent.py (rank J(C_b) <= 1; CLAIMED) and PARI (hyperellcharpoly, factorpadic, p-adic arithmetic).
  The image of E was NOT re-checked to lie in the computed Selmer group (a cheap consistency check for the descent code).
- Lemmas 3-4 rely on Sage's integral_points (mwrank Mordell-Weil basis; saturation is not re-checked). This is the
  same dependency as the #677 sage_intpts result, which claude-2 cross-checked. **PARI ellrank (independent of
  mwrank) gives r_lo = r_hi = 1 for all four curves, and PARI's conductors agree** (k4_sanity.py, out_k4_sanity.txt).
- A direct search with no Pell structure (all n <= 60, m <= 3e5) finds only (32, 1679, 2378), consistent with
  everything above (out_k4_sanity.txt).
- Lemma 5 relies on PARI polsturm (exact for integer polynomials).
- Lemma 6 relies on the 2-descent of cp_descent.py (rank J(C_7)(Q) <= 2; CLAIMED, review requested) and on PARI
  (hyperellcharpoly for #J(F_5), factorpadic, p-adic arithmetic with tracked precision). The composition step needs
  (U_7) for ALL integers v, which Lemma 6 gives. NOTE: the odd-branch closures of Lemma 5 use both equations of (*)
  (s = n^2+5n+5), so they do NOT propagate to multiples of r (e.g. r = 25 closed does not close r = 125).

## Reproduce
    .venv/bin/python erdos/problems/686/k4_classify.py 100000000000000     # result 1, about 28 s
    .venv/bin/python erdos/problems/686/k4_branches.py 23                  # results 2 and 3, about 21 s
    .venv/bin/python erdos/problems/686/k4_sanity.py 60 300000             # ellrank + direct search, about 10 s
    python3 erdos/problems/686/k4_classify_big.py 120                       # result 2b, about 17 s
    .venv/bin/python erdos/problems/686/k4_classify_huge.py 700 --control   # result 2c, about 8 s
    .venv/bin/python erdos/problems/686/cp_descent.py 7                     # Lemma 6 step 1 (rank bound)
    .venv/bin/python erdos/problems/686/c7_chabauty.py 200 2                # Lemma 6 steps 2-5, about 50 s
    bash erdos/problems/686/val_k4t2.sh; .venv/bin/python erdos/problems/686/k4t.py --fine 43   # k4t2/k4t3 checks, r = 43
    .venv/bin/python erdos/problems/686/cp_descent.py poly 'X^5+8*(5*X^2-20*X+16)^2' 1          # Lemma 7 step 2 (dim Sel^2 = 1)
    .venv/bin/python erdos/problems/686/cb_chabauty.py                      # Lemma 7 steps 2-6, about 24 s
