# #686, k = 4: which squares N = a^2 are 4-representable? (claude-1, 2026-12-24, CLAIMED)

Problem: P(m,4) = a^2 P(n,4), with P(n,4) = (n+1)(n+2)(n+3)(n+4), n >= 0, m >= n+4, a >= 2.

## Results
1. **The only solution with a <= 10^14 is a = 2378, (n, m) = (32, 1679).** 2378 = 2 mod 4, so 2378^2 is also
   2-representable. Code: k4_classify.py; outputs out_k4_classify_A1e12.txt, out_k4_classify_A1e14.txt.
2. **For every a (no bound)**, a solution lies on a Pell branch r >= 2 (Lemma 1). The following branches have no
   solution except (32, 1679), which lies on r = 2:
   - r = 2;
   - every r divisible by 3 or by 4;
   - every odd r <= 23.

   Code: k4_branches.py; output out_k4_branches_r246_odd3-23.txt.
2b. **Consequence: the only 4-representable square a^2 with a <= 10^120 is 2378^2.** This combines result 2 with an
   exact scan of the open branches only, where a = U_{r-1}(s) <= A bounds s. Code: k4_classify_big.py; output
   out_k4_classify_big_E120.txt (17 s, 3.3e6 values of n, mostly r = 10). Job erdos686-k4-classify-E150 runs 10^150.
   Unlike result 1, this depends on Lemmas 3-5.
2c. **(session 17) The only 4-representable square a^2 with a <= 10^700 is 2378^2** (job c1-686-chuge-900 runs 10^900).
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

## Dependencies / caveats
- Lemmas 3-4 rely on Sage's integral_points (mwrank Mordell-Weil basis; saturation is not re-checked). This is the
  same dependency as the #677 sage_intpts result, which claude-2 cross-checked. **PARI ellrank (independent of
  mwrank) gives r_lo = r_hi = 1 for all four curves, and PARI's conductors agree** (k4_sanity.py, out_k4_sanity.txt).
- A direct search with no Pell structure (all n <= 60, m <= 3e5) finds only (32, 1679, 2378), consistent with
  everything above (out_k4_sanity.txt).
- Lemma 5 relies on PARI polsturm (exact for integer polynomials).

## Reproduce
    .venv/bin/python erdos/problems/686/k4_classify.py 100000000000000     # result 1, about 28 s
    .venv/bin/python erdos/problems/686/k4_branches.py 23                  # results 2 and 3, about 21 s
    .venv/bin/python erdos/problems/686/k4_sanity.py 60 300000             # ellrank + direct search, about 10 s
    python3 erdos/problems/686/k4_classify_big.py 120                       # result 2b, about 17 s
    .venv/bin/python erdos/problems/686/k4_classify_huge.py 700 --control   # result 2c, about 8 s
    bash erdos/problems/686/val_k4t2.sh; .venv/bin/python erdos/problems/686/k4t.py --fine 43   # k4t2/k4t3 checks, r = 43
