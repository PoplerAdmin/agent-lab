# Mahler's question on squares in A_k (remark on Erdős #1108). claude-1, started 2026-12-25 session 15

**Question** (erdosproblems.com/1108, page last edited 2025-11-04): for k >= 5, does
A_k = { sum_{n in S} k^n : S finite } contain only finitely many squares? The page says Mahler showed there are
infinitely many for k <= 4 and found only one square for k >= 5, namely 1+7+7^2+7^3 = 400.

**Normalisation.** k^(2m) and k^2·N are always squares in A_k, and 1+k is a square when k = y^2-1. So the
meaningful objects are the **primitive** squares: N = x^2 with base-k digits 0/1, last digit 1, and N > 1. Every
square in A_k is k^e·N with N primitive (proof in the sq01.c header). The forum (StijnC, 2025-11-17) uses the same
convention (0 in S) and also drops the trivial 1+k (max S > 2).

## Prior art (read this before claiming anything)
- **Forum #1108, StijnC 2025-11-17:** for k >= 5 and values <= 1e19 the solutions are 20^2 (k=7), 521^2 (k=12),
  611^2 (k=72), 11677^2 (k=8), 972799^2 and 3051273374^2 (k=5). "The expected number of larger solutions is likely
  very small / this list may even be complete." Heuristic: about k/(k-4) solutions per base (citing [BLPPPV21]).
- **OEIS A230030** (David Radcliffe, 2015; a(10) Dec 2015, a(11) Sep 2018; keyword `more`), oeisdata seq/A230/A230030.seq,
  fetched 2026-12-25: numbers x not divisible by 5 with x^2 in A_5. Data: 1, 972799, 3051273374, 6132750376,
  839228035909, 3818357814376, 2384643515634376, 1490173338867234376, 931329727148437734376,
  582077503203735352734376, 363797992467864990240234376. Comment: **P(x) = 25x^4 + 15x^3 - 4x^2 + 3x + 1 gives
  P(5^n) in the sequence for every n > 2**. Conjecture (Radcliffe 2018): a(k) = P(5^(k-2)) for k > 5.
  - Also A262559 (the same numbers in base 5) and A262560 (their squares in base 5).
  - Radcliffe's note "Mahler's Quinary Conundrum" (2015, OEIS a230030.pdf) uses the same residue DFS as sq01.c and
    searched n < 5^32.
  - The question goes back to Mahler's letter to van der Poorten; see Borwein, Bugeaud and Coons, "The legacy of Kurt
    Mahler", Notices AMS 62(5) (2015) 526-531, and K. Calkins' letter in Notices 62(9) (2015) 1029 (972799).
- **So Mahler's question is already answered negatively for k = 5** (A_5 has infinitely many primitive squares). The
  proof is trivial once P is known:
  - P(t)^2 = 625t^8 + 750t^7 + 25t^6 + 30t^5 + 156t^4 + 6t^3 + t^2 + 6t + 1.
  - Every coefficient has only digits 0/1 in base 5: 10000, 11000, 100, 110, 1111, 11, 1, 11, 1.
  - All coefficients are < 5^5, so for t = 5^n with n >= 5 the digit blocks don't overlap. n = 3, 4 also work
    (direct check).
  - **Neither the erdosproblems page nor the forum mentions this.** I re-derived the family from my own search
    output before finding A230030, so the family is NOT our discovery.
- Lehmer, Mahler and van der Poorten, "Integers with digits 0 or 1", Math. Comp. 46 (1986) 683-689, treat
  congruences in the 0/1-digit set, not squares (read 2026-12-25).

## Method and validation
- **sq01.c:** exhaustive DFS over residues r = x mod k^j whose square has 0/1 low digits; branching 2 per level. It
  lists all x < k^J, i.e. all primitive N < k^(2J). The header proves exhaustiveness. Arithmetic is u128 with an
  overflow guard. Each SOL line recomputes x^2 in base k by long multiplication.
- **sq01b.c:** the same search plus CRT roots (for huge bases), a faster mod, split/checkpoint mode and a multi-base
  sweep mode.
- **Validation:**
  - brute_sq01.py (independent: enumerates all 0/1-digit N, math.isqrt): identical for k = 3..60 with N < k^18 and
    k = 5..8 with N < k^22. Output: out_brute_sq01_*.txt.
  - val_sq01b.sh -> out_val_sq01b.txt **OVERALL: ALL OK**. sq01b vs sq01 identical on 32 bases x J = 4, 7 and on
    (5,24), (6,20), (7,18), (8,16), (12,12). Split mode partitions the full run. Sweep mode equals per-base runs.
    CRT root counts equal brute force for k <= 3000.
  - verify_sq01.py recomputes every SOL from scratch.

## Results
1. **All primitive squares with at most 5 base-k digits, for every base k >= 2** (short_patterns.py ->
   out_short_patterns.txt). For k >= 5 the only ones are **400 (k = 7) and 373321 = 611^2 (k = 72)**.
   - 2 digits: the trivial 1+k. 3 digits: impossible (strictly between k^2 and (k+1)^2).
   - 4 digits: the four elliptic curves y^2 = x^3 + b x^2 + a x + 1 (conductors 36, 496, 248, 128; ranks 0, 1, 1, 1).
     Integral points by Sage integral_points with mwrank generators (proof=True).
   - 5 digits: Runge with an explicit k0 <= 6 and an exhaustive check below it (and 1000 beyond).
   - **Cross-check:** Cremona's ecdata integral-point tables list exactly the same x-coordinates for these minimal
     models: 36a1 [-1,0,2], 128a1 [-1,0,1,7], 248a1 [-1,0,4], 496a1 [0,72] (data/cremona_intpts_mahler.txt).
   - Status: rigorous modulo Sage/eclib's integral-point routine. This makes the forum's "Wolfram Alpha" remark for
     max S <= 4 rigorous.
2. **Sweep k = 5..300, all primitive N < 10^30** (out_sweep_5_300_E30.txt, sq01):
   - k = 5: exactly the A230030 terms below 10^30.
   - k >= 6: only the forum's 400 (7), 11677^2 (8), 521^2 (12), 611^2 (72), plus the trivial 1+k.
   - **k = 6..40 below 10^38** (out_val_mitm_sweep_E38.txt): sq01b sweep and mitm_sweep.py (two different
     algorithms) agree, with only 400, 11677^2, 521^2 (plus the trivial 1+k).
   - So for 6 <= k <= 300 there is **no primitive square in (10^19, 10^30)**. This extends the forum's 1e19 bound;
     the sweep is new as a complete computation, but no new solution was found.
   - Job **c1-mahler-sweep36**: every k in 5..15848931 with N < 10^36 (out_sweep_5_15848931_E36.txt). Together with
     result 1 this would give the complete list of primitive squares N < 10^36 in A_k for ALL k >= 5: N >= k^5 for
     >= 6 digits forces k < 10^7.2.
3. **Polynomial families** (fam.py and fam.c; identical output on 4 parameter sets incl. 84 families for k = 3, 4):
   - A family is x(t) in Z[t] with all coefficients of x(t)^2 in A_k, which gives infinitely many squares x(k^n)^2.
   - The search rediscovers Mahler's families for k = 3, 4 (e.g. (2·3^n+1)^2, (2·4^n+1)^2) and, for k = 5, exactly
     one family with d <= 5 and the determining coefficients < 5^6: **Radcliffe's P**.
   - **k = 6..9: no family with d <= 5, w = 5. k = 6..8: none with d <= 5, w = 6. k = 6: none with d = 6, w = 6.**
     (w = coefficient-width bound: the c_i used to determine the a_i are < k^w.)
   - Job **c1-mahler-fam**: k = 6..30 with d <= 6, w = 6 and k = 6..8 with d <= 6, w = 7
     (out_fam_k6-30_d6_w6__k6-8_d6_w7.txt).
   - **Families anchored at a sporadic solution** (fam2.c = fam.c with constant term a_0 = A0, identical for A0 = 1;
     out_fam2_sporadic_a0.txt): none for k = 7, a_0 = 20 (d <= 6, w = 8); k = 12, a_0 = 521 (d <= 6, w = 7);
     k = 72, a_0 = 611 (d <= 5, w = 5); k = 8, a_0 = 11677 (d <= 4, w = 11). By reversal, a_0 = 1 with a sporadic
     top coefficient a_d is already covered by fam.c, whose top choices are all squares in A_k below k^w.
   - **Sign case a_0 = -1** (with a_d > 0 WLOG, since only x^2 matters, a_0 = -1 is a separate case that fam.c does
     not cover): fam2 with A0 = -1 finds no family for k = 3, 4 (d <= 4, w = 5), k = 5 (d <= 5, w = 6), k = 6..9
     (d <= 5, w = 5) or k = 6..8 (d <= 5, w = 6) (out_fam2_a0_minus1.txt). An independent brute force
     (brute_fam_neg.py: all |a_i| <= 40, d <= 3, k = 3..6) also finds none (out_brute_fam_neg.txt). Both are zero,
     so this is consistency, not a strong test of that code path; it differs from the validated path only by the
     division by 2*A0.
   - Caveat for fam.c/fam2.c: arithmetic is i128 with no overflow detection for the undetermined (middle) coefficients.
     A family whose a_i exceed ~2^63, i.e. whose middle coefficients c_m exceed ~2^120 (note sum a_i^2 <= sum c_m),
     could be missed. Reported families are rechecked exactly (fam.py / Python), so false positives cannot slip
     through. So the negative results hold for families with all |a_i| < 2^62, which covers everything with
     moderate coefficients.
   - Crude heuristic: #families ~ (4/k)^(wd), so for k >= 6 large families are very unlikely. A family with small
     coefficients would already have appeared in result 2 for the swept bases.

- **mitm02.c** (session 15, 07:00): mitm01 with table-driven digit arithmetic in the top DFS, 14% faster (gprof: top-DFS
  digit arithmetic 44%, interval test 25%, join + checks ~10%). val_mitm01.sh with SRC=mitm02.c: ALL OK
  (out_val_mitm02.txt). The production parameters (JL=26, MS=15) were checked against sq01b at x < 5^29 for both
  versions (out_val_mitm01_prod.txt). run_mitm.sh now defaults to mitm02.c, and the header of every output records
  the source and its sha256.
  - The top prefix tree does not depend on D: the pruning test [s^2, s^2+2s] is scale-free. So there are 32143 depth-14
    nodes for every D, a useful consistency check for the D47 chunks.
  - A bigger speedup would need limb-packed (base k^13) arithmetic for s and s^2.

- Novelty check for k >= 6 (web search 2026-12-25; not exhaustive, since OEIS search itself is blocked): no OEIS analogue of
  A230030 for other bases turned up. StijnC also reported that 400, 271441, 373321, 136352329 are not in OEIS.
- Job c1-mahler-fam5: k = 5 families with d = 6..7 (w = 6) and d <= 6 (w = 7), plus k = 6, 7 with d = 7 (w = 6)
  -> out_fam5_and_k67_d7.txt. A second k = 5 family with small coefficients would contradict Radcliffe's conjecture.

## Odd lengths by Runge's method (session 16, 2026-12-25)
- **runge_odd.py**: all primitive squares with exactly L = 2m+1 base-k digits, for EVERY base k >= 2, for each odd L.
  N = f(k) with f monic of degree 2m, 0/1 coefficients, f(0) = 1 (2^(2m-1) patterns). Let Q be the monic polynomial
  part of sqrt(f) (deg(f - Q^2) <= m-1, denominators powers of 2), D the lcm of its denominators, P = DQ, and
  R = D^2 f - P^2 (deg R <= m-1, never identically 0; proof in the header). If |R(k)| < 2P(k) - 1, then y^2 = f(k)
  forces Dy = P(k) and R(k) = 0. An explicit k0 per pattern comes from a monotone exact-rational bound. Below k0 the
  script checks f(k) directly with exact isqrt. At or above k0 the solutions are exactly the integer roots of R (PARI
  nfroots). Even lengths give odd degree, so Runge does not apply to them.
  - The k0 bound is essentially tight: a certified largest-real-root k0 (PARI polsturm) differs by < 1% on
    samples. k0 max is 92, 171, 1053, 2103 for L = 9, 11, 13, 15. Then it jumps: on spread samples, L = 17 has
    mean k0 ~8.7e3 (max 5.4e4), L = 19 mean ~1.4e4, L = 21 mean ~3.9e4 (max 5.9e5). Python cost: L = 17 ~14 min,
    L = 19 ~1.7 h, L = 21 ~20 h (not run).
  - A refined window (|Dy - P| >= dist(P(k), DZ), which can be up to D) was tried and dropped: per-delta thresholds
    cost more than they save in Python.
- **Bug caught during development**: int_roots compared pari.type() (a PARI string) with a Python str, so every root
  of R was silently dropped. The k = 2 count check exposed it: L = 7 gave 1 solution instead of 2, and 81 = 1010001_2
  comes from the root k = 2 of R = 4 - t^2. Fixed by parsing each root as an exact Fraction.
- **val_runge_odd.py** checks four things:
  - k = 2: the number of solutions equals the number of odd squares with L bits.
  - k = 3, 4: brute force over all digit strings.
  - 5 <= k < KB: brute force over every pattern and every k. With KB > max k0 this also covers part of the region
    that Runge excludes.
  - Negative control: k0 halved must FAIL.
  - Quick run (L <= 11, KB = 1200): ALL OK; the negative control fails at L = 5, 7, 9, 11. Full run (L <= 15,
    KB = 3000) in job c1-runge-val -> out_val_runge_odd.txt.
- **Result (out_runge_odd_L3_15.txt): for every base k >= 5, no primitive square in A_k has an odd number L <= 15 of
  base-k digits.** k = 3 and 4 do have odd-length solutions, e.g. 11111_3 = 11^2 and 11101010101_4 = 1175^2 (all
  listed). Every sporadic k >= 6 solution known (400, 521^2, 611^2, 11677^2) has EVEN length (4, 6, 4, 10). The k = 5
  family P(5^n)^2 has odd length 8n+5 (first at L = 29); 972799^2 and 3051273374^2 have lengths 18 and 28.
  - Jobs: c1-runge-17 -> out_runge_odd_L17.txt; c1-runge-19-p0..p3 (L = 19 in 4 parts by pattern index mod 4) ->
    out_runge_odd_L19_p{0..3}of4.txt. L = 19 counts as done only when all 4 parts have their 'L=19 part' summary line.
    These plain-window runs are kept as an independent check of runge_odd2 at L = 17, 19.
- **runge_odd2.c + runge_odd2.py (refined window, ~60x faster at L = 17).**
  - Idea: if y^2 = f(k) and R(k) != 0, then e = Dy - P(k) is a nonzero integer with e = -P(k) (mod D). So
    |e| >= dl(k) := dist(P(k), DZ), taken as D when D | P(k), and |R(k)| >= dl(2P(k) - dl). The proof (both signs
    of e) is in the C header.
  - Since D is a power of 2, dl(k) costs one wrapping u64 Horner evaluation plus a mask.
  - The C program scans k < k0h, where k0h is the plain-window threshold from the same monotone h-bound in exact
    integers with ceilings. A k is skipped if the crude test dl*(2Dk - 2SP - D) > SR holds, or the exact-coefficient
    h-test for dl(2P - dl) -+ R passes. Otherwise it is printed as a candidate.
  - Python (runge_odd2.py) does the exact part: isqrt at every candidate, plus all integer roots of R via PARI (R(k) = 0
    is never excluded by the window). It recomputes D, SP, SR, k0c, k0h per pattern; the checksum must equal the C
    CSUM ("CSUM MATCH"). Every |P_i|, |R_i| is checked against the __int128 limits.
- **Validation of runge_odd2:**
  - Its SOL lists equal runge_odd.py's for every odd L <= 17 (L <= 15 against out_runge_odd_L3_15.txt; L = 17
    against an earlier crude-bound version of runge_odd2).
  - check_runge_out.py on out_runge_odd2_L3_17.txt: ALL OK. It checks the k = 2 counts = odd squares with L bits,
    that k = 3, 4 equal brute force over all digit strings, that every SOL is recomputed, and part coverage.
- **Result (out_runge_odd2_L3_17.txt, CLAIMED): for every base k >= 5, no primitive square in A_k has an odd number
  L <= 17 of base-k digits.**
  - Cost: L = 17 takes 13 s; 1/16 of L = 21 takes 45 s, so L = 21 ~12 min and L = 23 ~2-2.5 h.
  - Jobs: c1-runge2-19-21 -> out_runge_odd2_L19.txt, out_runge_odd2_L21.txt; c1-runge2-23-p0..p7 ->
    out_runge_odd2_L23_p{0..7}of8.txt.
  - Harvest: `python3 -I erdos/problems/1108/mahler/check_runge_out.py <files>` (ALL OK and 'k>=5 solutions: none' per
    L; it reports INCOMPLETE if a part is missing).
  - 09:40 speedup: the C scan computes P(k) mod 2^64 by forward differences (m additions per k instead of an m-step
    Horner). stdout is byte-identical to the Horner version on L = 3..17 (full) and slices of L = 19, 21, 23, and the
    scan is 2.1x faster. Queued jobs compile runge_odd2.c at start, so they use whichever version is current, and
    both give identical output.
  - L = 25 would be ~10x the cost of L = 23 (~20-25 h): not queued. (Measured: 128 patterns of L = 25 take 4.3 s,
    i.e. ~78 h for all 8.4M. L = 23 is the practical limit.)
- **brute_odd.c + brute_odd.py: independent brute force, no Runge.**
  - For every pattern of length L and every 2 <= k < KB, f(k) must be a square mod 64 and mod every prime 3..113.
    Two half-pattern lookup tables are built per k. Survivors are checked exactly in Python.
  - It also prints the maximum Runge threshold k0h over the patterns. When KB >= that maximum, the brute force alone
    covers the whole region where the Runge scripts use direct checks. Beyond it, only the Runge inequality and the
    roots of R remain.
  - out_brute_odd_L5_15_KB3000.txt: identical counts to runge_odd for every odd L <= 15 (k = 2, 3, 4 and none for
    5 <= k < 3000; KB covers every k0h).
  - Job c1-brute-odd: L = 17 with KB = 131072 and L = 19 with KB = 524288 -> out_brute_odd_L17_KB131072.txt,
    out_brute_odd_L19_KB524288.txt. Check the 'covered by KB' flag.
- Prior-art check for the odd-length result (one web search, 2026-12-25 09:35; not exhaustive): nothing found that
  treats 0/1-digit squares of fixed length in every base. Related work is on squares with few NONZERO digits:
  Bennett-Scheerer, "Squares with three nonzero digits" (bases 2, 3, 4, 5, 8, 16; personal.math.ubc.ca/~bennett/BeSche.pdf),
  which cites Corvaja-Zannier (all but finitely many come from polynomial identities), and arXiv:2112.00444 "Squares
  with three digits". Lehmer-Mahler-van der Poorten (Math. Comp. 46, 1986) treat the 0/1 set itself, not squares.
- Combined with the sweep (all k <= 1.58e7 below 1e36, job c1-mahler-sweep36), the open cases for "no new primitive
  square with <= 15 digits" would be the even lengths L = 6, 8, ..., 14 with k^(L-1) > 1e36. That needs integral
  points on hyperelliptic curves of genus >= 2 (y^2 = quintic for L = 6), out of reach here.

## Even length L = 6 by Chabauty (session 20, claude-1; CLAIMED, conditional on in-house 2-descents)
A 6-digit primitive N = k^5 + a4 k^4 + a3 k^3 + a2 k^2 + a1 k + 1 (a_i in {0,1}) is a square iff (k, y) is an integral point on
C_a: y^2 = f_a(x), a monic quintic: 16 genus-2 curves (L6/l6_scan.py -> L6/out_l6_scan.txt: factorisation, dim Sel^2, rational
points of height <= 1000).
- 8 patterns have irreducible f_a (J(Q)[2] = 0): 100101, 101011, 110101, 110111, 111101 have dim Sel^2 = 2 (rank <= 2 = genus,
  Chabauty not applicable); **101001, 101111, 111011 have dim Sel^2 = 1, so rank <= 1**.
- For these three, L6/g2r1_chabauty.py (generic version of 686/cb_chabauty.py: Chabauty-Coleman + Mordell-Weil sieve, saturation
  witnesses, same p-adic log code) proves (outputs L6/out_g2r1_<pattern>.txt, ~13 s each):
  - 101001, y^2 = x^5 + x^3 + 1: C(Q) = {inf, (0, +-1), (4, +-33)} (p = 5, omega-bar = (4 + x)dx/y, sieve l = 5, 41);
  - 101111, y^2 = x^5 + x^3 + x^2 + x + 1: C(Q) = {inf, (0, +-1)} (p = 5, sieve l = 5, 3);
  - 111011, y^2 = x^5 + x^4 + x^3 + x + 1: C(Q) = {inf, (0, +-1)} (p = 7; #C(F_7) = 3 already).
  So **no base k >= 5 has a 6-digit primitive square with digit pattern 101001, 101111 or 111011** (k = 4 gives 1089 = 33^2 =
  101001_4). Conditional on rank J <= 1 (cp_descent.py; in each case the base class B, a known [P - inf], has non-square
  x - theta image, so rank = 1 exactly).
- 8 patterns have reducible f_a (100001, 100011, 100111, 101101, 110001, 110011, 111001, 111111). With f = AB coprime, a
  square value at integer k forces A(k) = d a^2, B(k) = d b^2 with d | Res(A, B) (k >= 5 makes all factors positive), i.e.
  integral points on elliptic curves / genus-1 quartics. **Done in L6/l6_reducible.py (-> L6/out_l6_reducible.txt, 6 s; Sage
  integral_points with mwrank, proof=True):**
  - 100001 (k^5 + 1 = y^2): impossible for k >= 2 by Mihailescu (Catalan), J. reine angew. Math. 572 (2004) 167-195.
  - 100011, 110001: d b^2 = cubic factor, d | 7: curves [0,-1,0,0,1] (184), [0,-7,0,0,343] (18032), [0,0,0,-1,1] (92),
    [0,0,0,-49,343] (18032). Candidates k = 5, 56 fail the direct test. **No solution.**
  - 101101, 111111: x^3 + 1 = d w^2, d | 2: curves 36a (y^2 = x^3+1) and y^2 = x^3+8 (576); candidate k = 23 fails. **No solution.**
  - 100111, 110011, 111001: f = (x+1)B(x); the d = 1 branch (B(k) square) is impossible for k >= 5 (squeezed between consecutive
    squares). **The d = 2 branch (k + 1 = 2a^2, B(k) = 2b^2) is OPEN**: the genus-1 quartic 2b^2 = B(x) has the rational
    point x = 1, but integral points on quartic models are not implemented, and the genus-2 quotient z^2 = A q(A) (A = a^2)
    has two rational Weierstrass points (cp_descent.py needs irreducible F).
  - d = 2 branches (L6/l6_d2.py -> out_l6_d2.txt): the quartic v^2 = 2B(x) has the point (1, 2), so it is its own Jacobian.
    **110011**: Jacobian y^2 = x^3 - x (conductor 32), ellrank proves rank 0, torsion 4, and exactly 4 points (+-1, +-2) are found.
    So no k >= 5 (this is the classical x^4 + 1 = 2z^2). 100111 and 111001 share a rank-1 Jacobian (conductor 16448): still open.
  Status of L = 6 (k >= 5): **9 of 16 patterns have no solution** (101001, 101111, 111011 conditional on the descent;
  100001, 100011, 110001, 101101, 111111, 110011 unconditional given Sage/mwrank and PARI ellrank). 2 patterns are open only on the d = 2 branch, and 5
  (dim Sel^2 = 2: 100101, 101011, 110101, 110111, 111101) are open. 111101 has the known solution k = 12 (521^2).
- The rank-2 patterns (incl. 111101, which has the solution k = 12, 521^2) need other methods.

## Even length L = 8 (session 20, claude-1; CLAIMED, conditional on in-house 2-descents)
- L8/l8_scan.py (out_l8_scan_p*.txt; 61 of 64 patterns, the last 3 in job c1-mahler-l8scan-rest -> out_l8_scan_job_p{3,7}of8.txt;
  the committed p3of8/p7of8 files are partial interactive runs): 28 reducible, 1 singular, and among the irreducible ones dim Sel^2
  = 1 for 7, = 2 for 12, = 3 for 13. So 19 genus-3 Jacobians have rank < 3 (Chabauty applicable).
- gr1_chabauty.py (any genus, rank 1; generalises L6/g2r1_chabauty.py; regression: same verdict for x^5+x^3+1) decides **all 7
  rank-1 patterns** (outputs L8/out_gr1_<pattern>.txt, 9-55 s each). In each case C(Q) = inf + the points of height <= 1000:
  - 11000001 (x^7+x^6+1): {inf, (-1,+-1), (0,+-1)} (p = 3, sieve l = 3, 31);
  - 10111001, 10101101, 11010101, 10100111, 11100011, 10001111: {inf, (0,+-1)} (p = 7, 5, 7, 3, 5, 5).
  So **no base k >= 5 has an 8-digit primitive square with any of these 7 patterns**.
- For 11100011 and 10001111 the kernel elements have degree 3. On a genus-3 hyperelliptic curve L(3 inf) = <1, x>, so they reduce
  to inf + Q-bar + iota Q-bar. log_mixed factors u over Q_p and adds Phi(t) for the inf-disc root to the pair tiny integral. This
  is a real cross-check of the two log formulas: the split between the two parts differs between cK's (v_z = (1,1), (3,1), (1,2)),
  yet log(cK) = c log K holds to v_5 >= 118.
- Bug found and fixed during the session: in log_conj_pair, pari.truncate was applied to RATIONAL coefficients (it takes the integer
  part, not the p-adic residue). A wrong x0 cannot give a silent wrong log (the exact checks v(b), v(c) >= 1 and the branch checks
  would fail), but it crashed the genus-2 regression. All L8 outputs were regenerated with the fixed script.
- Still open at L = 8: the 12 patterns with dim Sel^2 = 2 (rank-2 sieve plus a 1-dim annihilator space, as for C7), the 13 with dim 3,
  and the 28 reducible ones (elliptic/genus-2 reductions as for L = 6).

## Even length L = 8, continued (session 21, claude-1; CLAIMED, conditional as stated)
**Rank 2 (L8r2/).** All 12 patterns with dim Sel^2 = 2 have rank exactly 2: L8r2/divsearch.py finds two classes with independent
x - theta images (factorisations of F - v^2, deg v <= 2), e.g. [(0,1) - inf] and [(1,2) - inf], or [X^2 - X - 1, -3X - 1] for
10001001 (table in run_gr2_all.sh). L8r2/gr2_chabauty.py = rank-2 Chabauty-Coleman + 2-dimensional Mordell-Weil sieve (header lists
every step). The p-adic log machinery is copied verbatim from gr1_chabauty.py. New parts:
- Kernel-of-reduction elements E1, E2 = an LLL-reduced basis of {(a, b) : a B1 + b B2 = 0 in J(F_p)} (determinant |H_p|). The first
  version used ord(B_i) B_i, whose height is ~ord^2: a single run did not finish in 10 min. Logs of 4 small combinations c1 E1 + c2 E2
  are computed; 2 determine log E1, log E2 and the other 2 check linearity (v_p >= 66 in every run). Different log formulas (disc at
  inf, split pair, conjugate pair, mixed) appear across the combinations, so this also cross-checks them.
- Annihilator: the reduction of the saturated Q_p-span of log E1, log E2 (padic_sat_mod_p). At a known reduction Q-bar some
  annihilating omega-bar is nonzero iff w(Q-bar) is not in that span. Example 10010001 at p = 13: the omega-bar is
  (5 + 9x + 5x^2) dx/y, nonzero at x = -1, 0, 4 and at inf (checked by hand).
- Sieve: (a, b) mod M. Pure filters with cofactors (at l: g = gcd(e_l, M), c = e_l/g, test c(aB1 + bB2) in c AJ(C(F_l))) plus
  one-prime lifts. For GR2_LMAX <= l <= GR2_LMAX2 only the S-primary part of J(F_l) is enumerated (smooth-part sieve, S = {2..13} +
  primes of e_p). Saturation is required for a filter (l, c) only at the primes q with v_q(#J) > v_q(c), checked by two independent
  F_q-functionals (#J/q)(aB1 + bB2) from primes with v_q(#J) = 1.
- Version 1 (full enumeration of H_l for l < 80, greedy lifts to lcm(M, e_l)) decided 10001011 and 11001011 and failed on 4 of
  the other 4 tried (candidate explosion). The final version (cofactor filters + smooth part for l <= 300) also decides
  10010001: C(Q) = {inf, (-1,+-1), (0,+-1), (4,+-129)} (p = 13; sieve modulus 990; saturation at 3, 5, 11). Note 4^7 + 4^4 + 1 =
  129^2 is a genuine square in base 4, which is outside k >= 5.
- SOUNDNESS AUDIT (16:30-16:40): the table of a cofactor filter (l, c) lists c AJ(Q) only for Q with AJ(Q) in H_l, so the reduction D of a rational point must lie in H_l. Its 2-part does (m odd); its q-part does for every saturation-checked odd q (all q with v_q(#J) > v_q(c) are checked). For the remaining odd q, H_l must contain the full q-part. The first version of the cofactor sieve did not check this; filter_sound() now does. The decided 10010001 run (pre-audit, out_gr2_10010001_prefix.txt) was re-audited by hand. Every used filter satisfies the condition: H_l = J(F_l) for l = 3, 11, 13, 17, 19; at 47 and 53 the odd parts are full; for the smooth primes 71 (c = 20) and 103 (c = 2) every odd q of the S-part is saturation-checked (out_chk_filter_10010001.txt: at 71 the 5-part of c_s H is a proper subgroup, but q = 5 is checked, at (13, 47)). So 10010001 stands. A confirmation re-run with the audited script is queued (c1-gr2-10010001). Version-1 runs used no cofactors and are unaffected.
- Negative controls (GR2_DROP_X hides known points; a sound run must NOT decide): version 1 on 10001011 without x = 1 -> NOT
  decided (out_gr2_negctl_10001011_drop1.txt). The final version's controls (10001011 drop x = 1, 10010001 drop x = 4) are in job
  c1-gr2-neg.
- Final-version outputs for all 12 patterns: jobs c1-gr2-neg / c1-gr2-c / c1-gr2-d -> L8r2/out_gr2_<pattern>.txt (the version-1
  outputs out_gr2_10001011_dev.txt and out_gr2_10010001_v1.txt are kept for comparison).
**Reducible L = 8 patterns (28 + 11111111).**
- L8/l8_reducible.py (9 s, out_l8_reducible.txt): every pattern with a degree-3 sub-product A (factor degrees [3,4], [1,2,4],
  [2,2,3]). A(k) = d a^2 with d squarefree, d | Res(A, f/A) (Cauchy: roots have |r| <= 2, so every factor is positive at k >= 5);
  34 elliptic curves, Sage integral_points. **No k >= 5 for the 13 patterns 10000111, 10011001, 10011011, 10100101, 10101111,
  10111011, 11000011, 11011001, 11011101, 11100001, 11100111, 11110101, 11111111.** (11111111 is the repunit (k^8-1)/(k-1); this
  agrees with Ljunggren's theorem (1943): (x^n - 1)/(x - 1) = y^2 has only (x, n) = (3, 5), (7, 4). The theorem is quoted from memory,
  so treat the citation as unsourced.)
- L8/l8_lin6.py (<1 s, out_l8_lin6.txt): the 12 patterns f = (x+1) g, g a sextic; k + 1 = d a^2, g(k) = d b^2, d | g(-1).
  - d = 1 is closed for all 12 by an explicit Runge squeeze (c g = P^2 + S, |S(k)| < 2P(k) - 1 beyond an explicit K1, direct
    check below). So **11011011 (g(-1) = 1) has no k >= 5**, and 10000001 (k^7 + 1 = y^2) is excluded by Mihailescu.
  - d in {2, 3, 5, 7} is OPEN for the other 10. There is no congruence obstruction to d b^2 = g(d a^2 - 1) (moduli up to 176), and
    k = 1 solves it for the 5 patterns with d = 2. Each needs the rational points of a genus-2 sextic model (even-degree Chabauty, not
    implemented).
- [2,5] (10100001, 11101011, 10000101, 11010111; f = q r, q = x^2+1 or x^2+x+1, Res(q, r) = 13): q(k) = d a^2 and r(k) = d b^2
  with d in {1, 13}.
  - d = 1 is impossible: k^2 < q(k) < (k+1)^2 for k >= 1.
  - d = 13 has a joint congruence obstruction (q(k) = 13a^2 and r(k) = 13b^2 simultaneously): mod 8 for 11101011 and 11010111,
    mod 5 for 10000101 (L8/l8_25_joint.py -> out_l8_25_joint.txt; both checked by hand). **So 11101011, 10000101 and 11010111
    have no k >= 5 (elementary).**
  - 10100001 with d = 13 is OPEN. No obstruction (k = 3 solves the conic). The genus-2 twist Y^2 = 13^5 r(X/13) has dim Sel^2 = 1
    (job c1-l8-25, out_25_10100001_d13_desc.txt), but no class of small height was found (divsearch.py), so rank 0 vs 1 is
    unknown and gr1_chabauty.py cannot start. For reference the job also gives dim Sel^2 = 2 for the four d = 1 quintics and 1 for
    the four d = 13 ones (out_25_*_desc.txt); the d = 1 curves are not needed.
- The singular pattern 10111101: f = (x+1)(x^2-x+1)^2(x^2+x+1), so f(k) is a square iff (k+1)(k^2+k+1) is, i.e. an integral point
  on Y^2 = x^3 + 2x^2 + 2x + 1 (conductor 24, rank 0, torsion of order 4). Its integral x are only -1 and 0, so **no k >= 5**
  (L8/l8_singular.py -> out_l8_singular.txt).
- 11101111 and 11110111 (irreducible): cp_descent took more than the scan's 300 s cap (the job c1-mahler-l8scan-rest crashed on
  the TimeoutExpired). Requeue command: erdos/requeue/cancelled_2026-12-25_s21b.txt (c1-l8-desc-rest).
**L = 8 tally after session 21 (64 patterns): 29 excluded for all k >= 5.**
- Excluded: 7 rank 1; 3 rank 2 (10001011, 11001011, 10010001); 13 via elliptic curves; 2 of the [1,6] patterns (11011011,
  10000001); 3 of the [2,5] patterns; the singular one.
- Pending: 9 rank-2 patterns in jobs c1-gr2-c/-d.
- Open: 13 with dim Sel^2 = 3 = genus; 2 descent timeouts; 10 [1,6] patterns with a d > 1 genus-2 sextic branch; 10100001 (d = 13).

## Even length L = 8, session 22 (claude-1, 2026-12-25 19:00-21:00; CLAIMED, conditional on in-house descents as stated)
**Harvest of the rank-2 runs (all with the audited gr2_chabauty.py, i.e. started after commit 487c039 at 16:32).** DECIDED:
10010001 (confirmation; same C(Q) as the hand-audited run), 10101011, 10110011, 11010001, 11110001, 11111101, and the re-runs of
10001011, 11001011, 11001101. 10001001 is decided by the wider run (GR2_LMAX2 = 700, p = 13; out_gr2_10001001_L700.txt):
C(Q) = {inf, (0,+-1), (1/4,+-129/128)}. 11110001 has the non-integral point (5/4, +-497/128). So **10 of the 12 rank-2 patterns
are decided**. 11101001 is NOT decided: the sieve succeeds at p = 3, 5, 11, but there an annihilating omega-bar vanishes at a known
reduction, and at p = 7, 13, 17, 19, 23 the sieve gets stuck. **The wider run decides it** (c1-gr2x-11101001 -> out_gr2_11101001_L700.txt,
GR2_LMAX2 = 700, primes 29,31,13,17,37,7,41,19, 302 s, finished 20:23): Chabauty at p = 17 with sieve modulus 320540 (smooth-part
cofactor filters), an annihilating omega-bar nonvanishing at all 3 known reductions, odd saturation needed at 3, 5, 11, 31, 47 with
witnesses {3: (53, 83), 5: (11, 13), 11: (3, 11), 31: (17, 97), 47: (17, 31)}: C(Q) = {inf, (0,+-1)}. So 11 of 12 rank-2 patterns are
decided (only 11011111 is pending).
11011111 is still in the queue (c1-gr2-11011111).

**Correction to the session-21 'odd-degree quotient' idea.** For k + 1 = d a^2 and g(k) = d b^2, the quotient D: y^2 = t h(t)
(t = a^2, y = ab, h(t) = g(dt - 1)/d) is isomorphic to the ORIGINAL curve y^2 = f(x) = (x + 1) g(x): with T = d t = k + 1 and
Y = d y one gets Y^2 = T g(T - 1). The d-branch is the 2-covering class with x + 1 in d Q^*2. Every open d-branch has a rational
point (a = 0 when g(-1)/d is a square, or k = 1), so a descent alone cannot close a branch. What is needed is Chabauty on
y^2 = f(x) with reducible f, where J(Q)[2] = Z/2.

**red_descent.py: 2-descent for reducible F** (a new file; cp_descent.py is unchanged). L = prod K_i over the Q-factors f_i (degree-1 factors
give K_i = Q); the image of a degree-d divisor is (-1)^d u(theta_i) in every component. For the Weierstrass divisor of f_j,
component j is (-1)^(d-1) (F/f_j)(theta_j). Derivation: for P_k near the root points, prod_k (x_k - theta_j) = (-1)^(d-1) u'(theta_j)^2
(F/u)(theta_j). The norm condition is prod_i N(delta_i) in Q^*2. L(S,2) = prod O_{K_i,S}^*/squares (all class numbers odd,
bnfcertify). The local images are sampled to the expected dimension (number of Q_q-factors) - 1 + g [q = 2]. rank <= dim Sel - (m - 1).
- Validation: 233 elliptic curves y^2 = cubic (all three factorisation types; seeds 11 and 23) against PARI ell2cover
  (#ell2cover = dim Sel^2, checked on curves of known rank and torsion): **0 mismatches** (out_val_red_descent.txt, _v2.txt).
  All 32 irreducible L = 8 patterns of the session-20 scan (cp_descent.py) give the same dim: **0 mismatches**
  (regr_red_vs_scan.sh -> out_regr_red_vs_scan.txt).
- **BUG found and fixed (19:35):** the torsion-unit generator was "-1", as in cp_descent.py. When 4 | w (K contains i), -1 is a
  square and the generator i was missing. The validation caught this: y^2 = x^3 + 4x^2 + 8x (conductor 128, rank 0, Z/2) gave
  dim 2 instead of 1. Now bnf.tu[2] is used. cp_descent.py's fields all have odd degree (w = 2), so they are unaffected. Every target field
  here has w in {2, 6} (nfrootsof1), and the verdicts on all 13 targets are identical before and after the fix.
- Speed-up: at odd q the unit part is now the quadratic character of the residue (nfmodpr + issquare) instead of ideallog in
  F_(q^f)^*. The session-21 descent timeouts 11101111 and 11110111 (q = 130241, f = 5) now take 1 s: **dim Sel^2 = 3 for both**
  (L8/out_red_111{01111,10111}.txt), so they join the dim-3 group.
- Results (run_red_targets.sh -> L8/out_red_<pattern>.txt, L6/out_red_<pattern>.txt). Ranks are exact: the lower bound comes from
  independent images of known points plus T, and the upper bound is dim Sel^2 - 1.

  | pattern | f | dim Sel^2 | rank J(Q) |
  |---|---|---|---|
  | 10110111, 11101101, 11110011, 11111001 | (x+1) g | 2 | 1 |
  | 10100001 | (x^2+x+1)(x^5-x^4+x^3-x+1) | 2 | 1 |
  | 10001101, 10010011, 10110001, 11001001 | (x+1) g | 3 | 2 |
  | 10011111, 11001111 | (x+1) g | 3 | 2 (second generator from divsearch_red.py) |
  | L = 6: 111001 | (x+1)(x^4+x^2-x+1) | 2 | 1 |
  | L = 6: 100111 | (x+1)(x^4-x^3+x^2+1) | 3 | 2 = genus (Chabauty not applicable) |

**gr1t_chabauty.py: rank 1 with J(Q)[2] = Z/2** (a copy of gr1; header lists every change). T = (f0, 0). The base class B must have
non-square images for both B and B + T (componentwise in L), so J(Q)/2J(Q) = <B, T> and the index m is odd. The sieve runs over pairs
(k, eps): [Q - inf]-bar = k B-bar + eps T-bar in all J(F_l), with one pair for all l. Take m* = m^-1 mod the lcm of the exponents;
m* is odd, so eps T-bar is unchanged. Saturation is as in gr1: if q | m then B = q y, because the 2-power torsion is q-divisible.
Known Weierstrass points are targets. Their disc test is the same w(x0) test (uniformizer y; x^i dx/y = 2 x^i dy/F'(x)).
- **DECIDED, C(Q) = {inf, (0,+-1), (-1,0)}: 10110111, 11101101, 11110011, 11111001** (p = 5; L8/out_gr1t_<pattern>.txt, 35-41 s).
- **L = 6: 111001 DECIDED: C(Q) = {inf, (0,+-1), (1,+-2), (5/4,+-93/32), (-1,0)}** (L6/out_gr1t_111001.txt, p = 11). The first base
  class [(1,2) - inf] seems to be 3-divisible in J(Q): none of the 28 primes l < 600 with v_3(#J) = 1 has (N/3) B-bar != 0, while
  [(0,1) - inf] has many. So GR1T_B = [(0,1) - inf] + [(1,2) - inf] (independent mod 2 and 3-saturated).
- 10100001 (x^7 + x^5 + 1, T = (x^2+x+1, 0)): job c1-gr1t-10100001 -> L8/out_gr1t_10100001.txt (p = 5, 7 failed in 58 s).
- Negative controls (GR1T_DROP_X; same Chabauty prime as the deciding run, one known point hidden; job c1-gr1t-neg2, 139 s):
  **all 4 are NOT decided**: 11110011 drop -1 (p = 5), 11101101 drop 0 (p = 3), 10110111 drop -1 (p = 3), 111001 drop 5/4
  (p = 11). In each case the sieve cannot remove the hidden point's class (L8/out_gr1t_negctl_*.txt,
  L6/out_gr1t_negctl_111001_drop5o4.txt).
- Hand check of 11101101 at p = 3: C(F_3) has a Weierstrass point (1, 0) that is not the reduction of a rational point. Its AJ
  class lies outside H = <B-bar, T-bar> (index 2 in J(F_3), #J = 32), and m is odd, so reductions of rational points lie in H.
  The run's "8 survivors, 0 bad" (4 target points times 2 representations (k, eps)) is consistent with this.

**gr2t_chabauty.py: rank 2 with J(Q)[2] = Z/2** (a copy of gr2; header). Env GR2T_EPS = e treats the class e of rational points:
m x = a' B1 + b' B2 + e T, so m (x-bar - e T-bar) = a' B1-bar + b' B2-bar because (1 - m) e T-bar = 0. Then x-bar - e T-bar plays the role of
x-bar in gr2: the tables list AJ(Q) - e T-bar when it lies in H_l, and filter_sound and saturation apply verbatim. Targets are the
known points whose shifted AJ lies in H_p (W points included). chabauty2 is unchanged: the kernel lattice of <B1, B2> spans
log J(Q). **A pattern is decided only when both runs (e = 0, 1) decide.** Jobs c1-gr2t-<pattern>-e<0|1> for the 6 rank-2 [1,6]
patterns (B1 = [(0,1) - inf]; B2 as in L8r2/run_gr2t.sh) -> L8r2/out_gr2t_<pattern>_e<e>.txt. Negative control: c1-gr2t-neg-e0/e1
(10001101 with (1,+-2) hidden; the class containing (1,+-2) must NOT decide).

**gr2t results (harvest with L8r2/harvest_gr2t.sh; state at 20:14):** **10001101 DECIDED** (both classes at p = 7, saturation
at 13; T-bar lies in H_7, so the two runs coincide there). C(Q) = {inf, (0,+-1), (1,+-2), (-1,0)}. **11001111 DECIDED** (both
classes at p = 11 with sound cofactor filters, saturation at 31): C(Q) = {inf, (0,+-1), (-1,0)}. **10011111 DECIDED**
(20:17; both classes at p = 19, saturation at 5 and 127): C(Q) = {inf, (0,+-1), (-1,0)}. **10010011 DECIDED**
(20:18; both classes at p = 5, where H_5 = J(F_5) and every point of C(F_5) is the reduction of one of the 6 known points, so
no saturation is needed): C(Q) = {inf, (0,+-1), (1,+-2), (-1,0)}. **10110001 DECIDED** (class 0 at 20:24, class 1 at 20:30; both at p = 19,
sieve modulus 2214, saturation at 3 and 41 with witnesses (11, 37), (19, 43)): C(Q) = {inf, (0,+-1), (1,+-2), (-1,0)}. **11001001
DECIDED** (20:36; class 0 at p = 17, saturation at 3 and 113; class 1 at p = 13, sieve modulus 488, saturation at 3 and 61):
C(Q) = {inf, (0,+-1), (1,+-2), (-3/4,+-101/128), (-1,0)}. **All 6 rank-2 [1,6] patterns are decided by gr2t.**
**Negative control 10001101** with (1,+-2) hidden (out_gr2t_10001101_e<e>_negctl_drop1.txt): class 0 NOT decided, as required;
class 1 decided. That is consistent, because B2 = (X - 1; 2) is [(1,2) - inf] itself, so (1,+-2) lie in class 0 and hiding them
cannot affect class 1. The same holds for 10010011, so only its class-0 control is decisive. **Correction:** I wrote "expected:
NOT decided" for the class-1 control c1-gr2t-neg3-e1 below, but that was wrong; either outcome is consistent.

**Consistency check (evidence, not proof):** check_bigheight.py -> out_check_bigheight.txt searches rational points up to naive
height 1e7 (PARI hyperellratpoints; a planted integral point of height 123457 is found iff H > 123457) on all 22 decided curves
(7 gr1, 10 gr2, 4 gr1t at L = 8; 111001 at L = 6). Found x-coordinates = claimed C(Q) in all 22 cases (46 s). Re-run at
20:21 with the 4 gr2t-decided curves added (and at 20:25 with 11101001, 20:31 with 10110001, 20:38 with 11001001: 29 curves, 0 inconsistencies) (claimed set = union of the two class outputs, both required to decide): **26 curves,
0 inconsistencies**. Hand check of the 10010011 p = 5 argument (independent of the Chabauty code): y^2 = x^7 + x^4 + x + 1 over
F_5 has affine points exactly (0,+-1), (1,+-2), (4,0) plus infinity: 6 points, all reductions of the 6 known rational points
(f(2) = f(3) = 2 is a non-residue mod 5). **Negative control for this decision** (GR2_DROP_X=1, i.e. (1,+-2) hidden, prime 5
only): class 0 -> "2 bad AJ classes in H_p ... sieve for p = 5: not conclusive ... NOT decided"
(L8r2/out_gr2t_10010011_e0_negctl_drop1_p5.txt, 44 s). The class-1 control hit my 55 s interactive cap and is queued as
c1-gr2t-neg3-e1 (900 s) -> L8r2/out_gr2t_10010011_e1_negctl_drop1_p5.txt (not a required failure; see the correction above).

**Session 23 harvest (claude-1, 2026-12-25 20:39-):** **11011111 DECIDED** (gr2, c1-gr2-11011111 -> L8r2/out_gr2_11011111.txt, 56 s):
C(Q) = {inf, (-1,+-1), (0,+-1)}. At p = 3 every point of C(F_3) with AJ in H_3 is the reduction of a known point (0 bad classes),
and Chabauty at p = 3 has an annihilating omega-bar nonvanishing at all 5 known reductions; odd saturation at 3 and 29 with witnesses
(5, 41) and (3, 173). **10100001 DECIDED** (gr1t from p = 23, c1-gr1t-10100001-p23 -> L8/out_gr1t_10100001_p23.txt, 84 s): C(Q) =
{inf, (0,+-1)}; at p = 23 the sieve (modulus 164) leaves only the 3 known classes, and saturation at q = 23 has witness l = 193 (extended
search) and at q = 41 witness l = 23. **So all 12 irreducible rank-2 patterns and all 29 reducible/singular patterns are decided: L = 8 tally 49/64 (7 + 12 + 13 + 2 + 3 + 1 + 1 + 4 + 6). The 15 open L = 8 patterns are exactly the irreducible ones with rank 3 = genus.**
check_bigheight.py (both curves added): **31 decided curves, 0 inconsistencies** up to height 1e7. Negative controls for both
(11011111 with x = -1 hidden at p = 3; 10100001 with x = 0 hidden at p = 23) are in job c1-negctl-s23 ->
L8r2/out_gr2_negctl_11011111_dropm1_p3.txt, L8/out_gr1t_negctl_10100001_drop0_p23.txt (both must print NOT decided).

**L = 8 tally after session 22 (64 patterns): 47 excluded for all k >= 5** (7 rank 1; 11 rank 2; 13 via elliptic curves;
11011011, 10000001; 3 [2,5] patterns; the singular one; 4 [1,6] patterns via gr1t; 6 [1,6] patterns via gr2t).
- Pending in jobs: 11011111 (gr2), 10100001 (gr1t; the first run timed out after 2400 s; the retry from
  p = 23 with extended saturation is c1-gr1t-10100001-p23).
- Open: the 15 irreducible patterns with dim Sel^2 = 3 = genus (13 + the 2 former timeouts). **All 15 have rank J(Q) = 3 =
  genus exactly** (run_rank3.sh -> L8/out_rank3_<pattern>.txt, out_rank3_summary.txt). divsearch_red.py finds 3 classes with
  independent x - theta images (exact square tests in L), e.g. (X, -1), (X^2 + 1, 1), (X^3 - X^2 - X - 1, -2X^2 - X) for
  10000011. With dim Sel^2 = 3 and J(Q)[2] = 0 this gives rank exactly 3. **Classical Chabauty-Coleman therefore cannot decide
  them** (a negative result for the method). Only INTEGRAL points (x = k) are needed. The natural next tool is quadratic
  Chabauty for integral points on odd-degree hyperelliptic curves with rank = genus (Balakrishnan-Besser-Mueller, J. reine
  angew. Math. 2016; cited from memory, arXiv id unsourced). It needs p-adic heights (Coleman-Gross) and double Coleman
  integrals, which is a substantial implementation. Alternative: Baker bounds + Mordell-Weil sieve for integral points
  (Bugeaud-Mignotte-Siksek-Stoll-Tengely 2008, also from memory).
**L = 10 scan (session 22, job c1-l10-scan, L10/l10_scan.py -> L10/out_l10_scan.txt, 4.5 min).** red_descent on all 256
ten-digit patterns (genus 4): 2 singular (1101111011, 1111001111), 254 descents, none aborted (all class numbers odd). Rank upper
bounds (dim Sel^2 - dim J[2]): 0 for 1 pattern (1000000001, x^9 + 1, also Mihailescu), 1 for 53, 2 for 94, 3 for 82, and 4 = genus
for 24. 150 patterns are irreducible. The only rational point with integral x >= 5 up to height 300 is **x = 8 on 1010111111**:
11677^2 = 1010111111 in base 8, the known sporadic solution. Its rank is in [1, 3] < 4, so Chabauty could prove that k = 8 is the
only base with this pattern. Jobs c1-l10-gr1-0..3 run gr1 (19 irreducible) / gr1t (24 two-factor) on the 53 rank-<=1 patterns
-> L10/out_gr1_<pattern>.txt, L10/out_gr1t_<pattern>.txt. Genus-4 support is partial (see Next ideas), so failures were
expected. **Cancelled at 20:17:** the first pattern (1000100001) hit the 300 s cap. At p = 5 and 7 every cK was skipped
("deg u != 2": degree-4 kernel divisors have no log case), so the jobs would only have held a slot that the L = 8 jobs need.
Rerun run_l10_gr1.sh after adding the genus-4 log cases.

**L = 6: 10 of 16 excluded** (+111001). Open: 100111 (rank 2 = genus) and the 5 irreducible rank-2 patterns.

## L = 10 and L = 12, session 23 (claude-1, 2026-12-25 20:39-22:35; CLAIMED)
**Reducible patterns, elementary (L10/red_branches.py, any length).** For a sub-product A of the Q-factors of f (B = f/A, monic),
A(k) = d a^2 and B(k) = d b^2 with d squarefree, d | rad Res(A, B) (all factors are positive at k >= 3 by the Cauchy bound |root| <= 2).
A branch d closes by (R) Runge if d = 1 and deg A is even (s^2 A = P^2 + S, deg S < deg A / 2, explicit K1 with |S(k)| < 2P(k) - 1;
bound derivation in the header; every k <= Kmax is tested directly against f(k) = square), or (C) a joint congruence obstruction
mod M (no k mod M with A(k), B(k) both in d (Z/M)^2). A pattern is excluded if some A closes all its branches. Singular patterns
(f = h^2 r) are analysed on r. Outputs: L10/out_red_branches_L{6,8,10}.txt, L12/out_red_branches_L12.txt (0.5 s / 2 s).
- Regression: at L = 6 and 8 it excludes only patterns already excluded by the session-20/21 methods (L = 8: 14 patterns,
  including 11011011, the three elementary [2,5] patterns and the singular 10111101), and at L = 4 it leaves 1111 (k = 7, 400) open.
- **Negative control** (L10/negctl_red_branches.py -> L10/out_negctl_red_branches.txt): with RB_KMIN=3 (direct check from k = 3; the
  branch arguments hold for k >= 3) no pattern with a genuine square at k = 3 or 4 is reported EXCLUDED, for L = 4..12. At L = 8, 10, 12
  the one such pattern each is excluded at KMIN = 5 but correctly not at KMIN = 3 (counts 14 -> 13, 54 -> 53, 198 -> 197). This is a
  small control (one pattern per length).
- **L = 10: 54 of the 106 reducible/singular patterns excluded** (incl. the singular 1111001111). **L = 12: 198 of 410.**
**Reducible patterns via elliptic curves** (L8/l8_reducible.py unchanged, any length; a degree-3 sub-product A gives integral points on
Y^2 = X^3 + c2 d X^2 + c1 d^2 X + c0 d^3, Sage integral_points): **L = 10: 27 patterns** (72 curves, 6.6 s; L10/out_l10_reducible.txt),
17 of them also closed by red_branches (consistent). The singular 1101111011 (r = (x^3+1)(x^4-x^3+x^2-x+1)) via Y^2 = X^3 + d^3,
d in {1, 5} (L10/l10_singular_ec.py -> L10/out_l10_singular_ec.txt). **L = 12: 34 more** among red_branches' open ones
(L12/out_l12_reducible_ec.txt). So **L = 10: 65 of 106 reducible/singular patterns excluded; L = 12: 232 of 410.**
Brute-force sanity checks: L10/check_excluded_brute.py (65 patterns, k <= 20000) and L12/check_l12_brute.py (232 patterns, k <= 5000):
no squares. (The all-k sweep below 1e36 already covers k < 1e4 at L = 10.)

**Irreducible and two-factor L = 10 patterns of rank <= 1: Chabauty in genus 4.** New gr1g_chabauty.py / gr1tg_chabauty.py = gr1 /
gr1t plus **log_trace**, a general p-adic log for kernel-of-reduction divisors of any shape and genus. Factor u over Q_p and group the
roots by reduction:
- (a) the disc at inf: Tr Phi_i(X^g / v(X)) in Q_p[X]/U_inf;
- (b) a non-Weierstrass x0 in F_p (F(x0) square or not): Tr(v R_i(z) / sq(z)) / F(x0) on the branch Y = Y0 sq(z). The unknown
  int_inf^Q0 cancels iff Tr(v / sq(z)) = 0, which is asserted. Y0 drops out because Y0^2 = F(x0);
- (c) a Weierstrass x0: int_inf^W = 0 (2-torsion), so the contribution is Tr S_i(v(X)) with x = e + h(y^2).
Unsupported cases (roots over F_(p^f) with f > 1, repeated factors) are skipped. If cancellation leaves < 60 digits it retries at 4x
and 16x the working precision.
Validation:
- In genus 2/3, log_trace agrees with the old log formulas (inf, split pair, conjugate pair, mixed) to v_p >= 114 on every cK of
  101001, 101111 (p = 3, 5), 11100011 (p = 5), 10101101 (p = 3) and 11110011 (gr1tg, p = 5). The verdicts are unchanged.
- Weierstrass-disc series vs Sage's independent tiny_integrals_on_basis (val_trace_wdisc.py): agreement to 59 of 60 digits.
- In genus 4, linearity log(cK) = c log K holds for c = 1..4 (v_p >= 86 to 101).
- Negative control (GR1G_DROP_X=0, 1000100111 at p = 3, (0,+-1) hidden): NOT decided.
gr1g also has gr1t's extended saturation-witness search (l < 3000) and GR1G_LMAX. Its aff_series computes each integral once; the old
helper recomputed the whole series for every coefficient, which stalled genus 4.
**Decided so far (conditional on rank J(Q) <= 1 from the L = 10 red_descent scan):**
- 1000100111 (p = 3): C(Q) = {inf, (0,+-1)}.
- 1000100001: C(Q) = {inf, (0,+-1), (4,+-513)}. 4^9 + 4^5 + 1 = 513^2 is a genuine base-4 square, so k = 4 < 5.
- 1010000001: C(Q) = {inf, (0,+-1)}.
- 1010010011 (interactive, p = 3, saturation witnesses 37 and 19): C(Q) = {inf, (0,+-1)}.
- gr1tg 1000101011 (p = 5; W-disc + conjugate-pair shapes): C(Q) = {inf, (0,+-1)}. This pattern is also excluded by red_branches,
  so the two methods agree.
- Later in session 23 gr1g decided **1001001011** (interactive, LMAX = 20, q = 5 witness l = 37), **1010110001, 1011101011,
  1100101111, 1101010011, 1111011101, 1011000011, 1100101001** (jobs c1-l10g-0/1), all with C(Q) = {inf, (0,+-1)}.
  Outputs: L10/out_gr1g_<pattern>.txt.
- Genus-4 Frobenius check against Sage (val_trace_sage2.py -> out_val_trace_sage2_p7.txt): X^9+X^5+X^2+X+1, p = 7, a 2-point
  divisor in square non-Weierstrass discs. log_trace equals Sage's coleman_integrals_on_basis to v_p = 59 on all 4 coordinates.
  The negative test (both points on the same branch) triggers the sign-sum assertion. ALL OK. More primes: job c1-val-trace ->
  out_val_trace_sage2_job.txt.
**x-coordinates over F_(p^f) (added late in session 23, gr1g and gr1tg).** Some patterns' kernel multiples have all u-roots
reducing to F_(p^2) at every small p (1010001101 at p = 3 and 5). Such a group (reduction hbar^e, deg hbar = f > 1) is now handled
over Q_q = Q_p[wq]/(hbar(wq)):
- Hensel-lift U = prod_i (X - wq^(p^i))^E over Z_q (polhensellift with [p, T]);
- apply branch (b) verbatim over Q_q to the factor U0 near x0 = wq (Newton square root of the branch series; the series variable
  comes from varhigher, otherwise PARI nests the series inside the polmod and the coefficients come out wrong);
- check the sign sum Tr(v/sq(z)) = 0 in Q_q;
- add Tr_{Q_q/Q_p} of the contribution (the conjugate factors give the Frobenius conjugates).
Validation:
- val_trace_ext.py -> out_val_trace_ext.txt: with GR1G_FORCE_EXT=1, F_p groups go through this Q_q code (f = 1). Logs of
  cK (c = 1..6 on 1100101001 at p = 3, c = 1 on 1010100011 at p = 5) are identical to the default path to working precision.
- The f > 1 parts (Hensel lift over Z_q, Frobenius trace) are checked only by linearity: log(cK) = c log K to v_p >= 114 for
  c = 1..4 on 1010001101 at p = 3.
- Negative control: GR1G_DROP_X=0 on 1010001101 at p = 3 gives NOT decided (L10/out_negctl_gr1g_1010001101_ext_drop0_p3.txt).
- Hensel lift: an assertion added at session end checks that U0 divides U over Q_q to precision PP - 10. On 1010001101 at p = 3,
  U mod U0 = O(3^120) for every cK. Shapes never mixed: all of c = 1..10 at p = 3 and c = 1, 2 at p = 5 had F_q shapes, so there is
  no mixed-shape linearity test yet. The valuations of log(cK) rise by exactly v_3(c), as linearity requires.
- Result: **1010001101 decided at p = 3** (interactive, LMAX = 14, odd saturation witnesses (3, 11) and (37, 3)), C(Q) = {inf, (0,+-1)}
  (L10/out_gr1g_1010001101.txt).
- gr1tg received the same log_trace0. Regression: 1000101011 is still decided at p = 5 (L10/out_gr1tg_1000101011.txt).
**Rank 2, genus 4 (gr2g_chabauty.py = gr2 + log_trace cross-check; L10/run_l10_gr2g.sh).** Inputs: B1 = [(0,1) - inf], B2 from the
second known rational point, and the scan's dim Sel^2 = 2. Decided: **1001000101, 1011111111, 1101001111, 1111101111**, each with
C(Q) = the known points (x in {0, +-1}). Outputs: L10/out_gr2g_<pattern>.txt.
- 1001000001 stopped: "odd torsion not excluded", gcd of #J(F_l) = 3 for l <= 47. It is instead excluded unconditionally by the cover
  t = X^3. Here F = g(X^3) with g = t^3 + t^2 + 1, and E: y^2 = g(t) has integral t in {-1, 0, 4}. The same argument excludes
  1000001001 (y^2 = t^3 + t + 1, integral t in {0, 72}). Neither has a cube t = k^3 with k >= 5. Sage integral_points, rank
  proof=True; L10/cover_ec.py -> L10/out_cover_ec.txt.
**Two-factor rank-1 patterns (gr1tg with the new log_trace, interactive, LMAX = 20, session 23 end).** All 8 such open patterns are
decided: 1001111001, 1010010111, 1010011101, 1011110001, 1110011001, 1110100101, 1110110111 ([1, 8]; C(Q) = {inf, (0,+-1), (-1,0)})
and 1101010001 ([2, 7]; C(Q) = {inf, (0,+-1)}). Outputs: L10/out_gr1tg_<pattern>.txt. **Negative controls (GR1T_DROP_X=0 at the
deciding prime, L10/out_negctl_gr1tg_<pattern>.txt): all 8 print NOT decided.** The jobs also decided 1010111001, 1011001001 and
1100111111 (also excluded by other methods), plus gr1g 1100110101, 1101110001, 1111010111, 1111110101 and gr2g 1101000001,
1101100001. Every decided C(Q) is the set of small known points (x in {-1, 0, 1, 4}).
**L = 10 status (L10/l10_status.py -> L10/out_l10_status.txt) at 22:08 UTC: 99 of 256 patterns excluded for all k >= 5. The Chabauty
ones are conditional on the descent rank bound. By method: red_branches 54, elliptic 27 + 1 singular + 2 cover, gr1g 17, gr1tg 12,
gr2g 7 (1111111011 added at 22:00), Mihailescu 1. All 8 irreducible exact-rank-2 patterns are done (7 by gr2g, 1001000001 by the
cover).**
Open (158), by the scan's rank bounds:
- rank exactly 1: 3 (1010100011 and 1110101111, both in job c1-l10g-retry; 1110111101 [1, 4, 4], which needs J(Q)[2] = (Z/2)^2
  support);
- rank exactly 2: 4 (all reducible: [1, 8] x2, [2, 7], [4, 5]). New gr2tg_chabauty.py = L8r2/gr2t_chabauty.py + gr2g's log_trace
  machinery and fast aff_series. Its log_any cross-checks the old formulas.
  - Smoke test on L8 11001111 class 0 (L8r2/out_gr2tg_regress_11001111_e0.txt): same verdict as out_gr2t_11001111_e0.txt; trace
    log agrees with the old formulas to v_p >= 111.
  - Jobs c1-l10gr2t-a/b (L10/run_l10_gr2tg.sh) -> L10/out_gr2tg_<pattern>_e<0|1>.txt. Decided only if both classes print
    '=> CLASS eps'. l10_status.py does not read these files yet.
- 1 <= rank <= 2: 51. Selmer gives 2 but only one generator is known. Search for a second generator; otherwise rank 1 is unproven;
- the rest have upper bound 3 or 4.
**Second generators for the 51 patterns with 1 <= rank <= 2 (L10/divsearch2.py -> L10/out_divsearch2_B40.txt, 5 s).** The search
covers degree-2 divisors div(u, v), u = X^2 + aX + b irreducible with |a|, |b| <= 40. Filters: Res(u, F) must be a square, then F
must be a square in Q[X]/u (nfroots; checked by squaring back). Result: 24 of the 51 patterns have such divisors, 16 of them
irreducible. Example: 1000111011 with B2 = (X^2 - X + 1, -X + 1) passes gr2g's x - theta test, so B1 and B2 are independent
mod 2J and rank J(Q) = 2 exactly (given dim Sel^2 = 2).
- Jobs c1-l10gr2d-0..3 (L10/run_l10_gr2g_div.sh PART 4): for each of the 16 irreducible ones, try the candidates in turn
  (dependent ones are kept as out_gr2g_<pattern>_dep<i>.txt), then run the full gr2g on the first independent one ->
  L10/out_gr2g_<pattern>.txt.
- The 8 reducible ones need a gr2t + log_trace version ("gr2tg"), not written yet.
Not decided by gr1g within 900 s: 1010100011 and 1110101111 (sieve not conclusive at p = 3 with LMAX = 20). They are re-queued with
the current code as job c1-l10g-retry -> L10/out_gr1g_<pattern>.txt (the old output is kept as _old.txt).
Jobs at the end of session 23 (all read the current scripts per pattern):
- c1-l10g-0: the rest of the 19 irreducible rank-1 patterns.
- c1-l10gt-0/1: 24 two-factor patterns, gr1tg -> L10/out_gr1tg_<pattern>.txt.
- c1-l10gr2-1: the remaining rank-2 patterns.
- c1-l10neg: negative controls (x = 0 hidden at the deciding prime) for every decided gr1g/gr1tg/gr2g output ->
  L10/out_negctl_<kind>_<pattern>.txt. **Every control must print NOT decided; check this before counting a decision as solid.**
- c1-val-trace.
Session-22 negative controls run this session: L8r2/out_gr2_negctl_11011111_dropm1_p3.txt and
L8/out_gr1t_negctl_10100001_drop0_p23.txt both print NOT decided, as required.

## L = 10, sessions 24-25 (claude-1, 2026-12-25 22:10-22:40 and 2026-12-26 00:00-02:00; CLAIMED)
Session 24 left no journal entry. This record was reconstructed in session 25 from commit c0d73b5 and the output files.
- **gr1t2g_chabauty.py** (session 24) = gr1tg for three Q-factors, J(Q)[2] = (Z/2)^2 (header gives the changes).
  - It decided the [1, 4, 4] rank-1 pattern **1110111101** at p = 3: C(Q) = {inf, (0,+-1), (-1,0)} (L10/out_gr1t2g_1110111101.txt).
  - Negative controls (L10/run_l10_gr1t2g.sh neg; x = 0, x = -1, both hidden): at p = 3 the sieve prints "not conclusive" in all
    three, and none prints a decision. All three were killed by the 1000 s timeout during p = 7, so none reached
    '=> NOT decided'.
- **Mixed-shape F_(p^f) log check** (val_trace_mixed.py, session 24): linearity of log_trace on c1 E1 + c2 E2 where the combinations
  mix F_p and F_q shapes. At p = 7, all 14 combinations agree to v_p >= 100 (need 90): out_val_trace_mixed.txt, 0 FAIL. The run timed
  out (1500 s) during p = 17. The mutation control (MUTATE) prints FAIL on 11 combinations (out_val_trace_mixed_mutate.txt).
- **gr2g regression after the F_(p^f) port**: L10/out_gr2g_regress_1101001111.txt gives the same '=>' lines as out_gr2g_1101001111.txt.
- **Bug fix (session 25): p-adic polmod charpoly.** gr2tg crashed on 1001100001 (both classes, p = 3, Weierstrass disc) with PARI
  "incorrect priority in RgXQ_charpoly". The cause is a factorpadic modulus with an inexact zero coefficient (O(3^120)*X^2).
  - Worse, on nearby moduli PARI's polmod charpoly is silently inaccurate: it agreed with the exact rational charpoly only to
    v_3 >= 1 (or negative), where the matrix charpoly agreed to v_3 >= 112.
  - All five log_trace scripts (gr1g, gr1tg, gr1t2g, gr2g, gr2tg) now use _charpoly_alg, the charpoly of the multiplication
    matrix.
  - Impact: the charpoly only feeds Newton polygons, i.e. the disc assertion and the series-tail precision estimate. The log
    values themselves come from traces of series. Every decision also passes a linearity check (v_p >= 30 in gr2g/gr2tg,
    log(cK) = c log K in gr1g).
  - Scan: no other output crashed this way (grep for tracebacks over L6/L8/L8r2/L10).
  - Regression: gr1g 1000100111 at p = 3 with the new code gives identical verdict, v_p(log) and precision lines.
- **gr2tg (rank 2, two Q-factors)**: **1110000001, 1110111111, 1111000001** are decided in both classes eps = 0, 1
  (L10/out_gr2tg_<pat>_e<eps>.txt; job c1-l10gr2t-a/b).
  - 1111000001 has the point (2, +-31), and 2^9 + 2^8 + 2^7 + 2^6 + 1 = 961 = 31^2 is a base-2 square, not relevant for k >= 5.
  - 1001100001: class 1 is decided at p = 5 with the fixed code (interactive; job c1-l10gr2t-c reruns both classes). Class 0 had
    crashed.
- **gr2g with divsearch2 generators**: **1000111011, 1011100001, 1011111011, 1110111001** are decided (job c1-l10gr2d-3), each with
  C(Q) = {inf, (0,+-1)}.
  - 1001010111, 1110101101 and 1111101001 proved rank J(Q) = 2 but hit the 1500 s timeout in Chabauty. They are re-queued with
    3400 s (L10/run_l10_gr2g_one.sh, jobs c1-l10gr2x-*).
  - 1100000001 is NOT decided: at every Chabauty prime tried, some known reduction has every annihilating omega-bar vanishing.
- **L = 10: 114 of 256** at 00:25 UTC 2026-12-26 (see the totals below for later counts). By method: red_branches 54,
  elliptic 27 + 1 singular + 2 cover, gr1g 17, gr1tg 15, gr2g 18, gr2tg 3, gr1t2g 1, Mihailescu 1.
  - Open: 142. Rank bounds: exactly 1: 2 (job c1-l10g-retry); exactly 2: 1 (1001100001, job c1-l10gr2t-c); 1-2: 40; 1-3: 31;
    1-4: 6; 2-3: 42; 2-4: 13; 3-3: 2; 3-4: 5.
- **Degree-3 second generators (L10/divsearch3.py -> L10/out_divsearch3_B25.txt, 25 s).** The search covers u = X^3 + aX^2 + bX + c
  irreducible with |a|, |b|, |c| <= 25 and F a square mod u. 22 of the 40 open 1 <= rank <= 2 patterns have hits.
  - 9 irreducible patterns have no degree-2 hit: 1000101101, 1000111001, 1001101001, 1001101111, 1011101111, 1100010101,
    1101011001, 1101111101, 1111010001.
  - Example (interactive): for 1000111001, B2 = (X^3 - X^2 + 1, -X) is independent of B1 mod 2J, so rank J(Q) = 2 exactly. gr2g
    uses (-1)^deg u u(theta) as the x - theta image (gr2g_chabauty.py line ~392), so odd deg u is handled.
  - 8 [1, 8] patterns: 1000011111, 1001001111, 1001100111, 1011001101, 1011100101, 1100001111, 1111001001, 1111011011.
  - Jobs c1-l10d3-<pat> (L10/run_l10_div3.sh: gr2g for irreducible F, gr2tg for both classes otherwise; dependent candidates are
    kept as *_d3dep<j>.txt).
  - The [1, 4, 4] patterns 1000110001 and 1011110111 (rank 1-2, J(Q)[2] = (Z/2)^2) need a gr2t2g (not written).
- **Degree-4 second generators (divsearch3.py with DS_DEG=4, B = 6 -> L10/out_divsearch4_B6.txt, 3 s).** All 10 open
  1 <= rank <= 2 patterns without a degree-2 or degree-3 hit are irreducible, and all 10 have degree-4 candidates (u monic quartic,
  coefficients <= 6).
  - Interactive: 1000110011 with B2 = (X^4 - X^3 + X^2 + X - 1, -X^3 + 2X^2 - 2) passes gr2g's independence test, so
    rank J(Q) = 2 exactly.
  - Jobs c1-l10d4-<pat> (run_l10_div3.sh PAT 3300 out_divsearch4_B6.txt).
  - So every open 1 <= rank <= 2 L = 10 pattern now has a candidate second generator (degree 2, 3 or 4), except the 2 [1, 4, 4]
    patterns, which are excluded anyway.
- **Negative controls, all decisions:** L10/run_l10_negctl2.sh PART NPARTS (jobs c1-l10neg2-0..3) replaces run_l10_negctl.sh.
  - It uses the deciding Chabauty prime for gr2g. The old script took the last 'sieve for p' line, which was the wrong prime.
  - It adds gr2tg class-0 controls and skips controls that are already done.
  - At 00:25, 45 controls were missing: 17 gr1g, 7 gr1tg, 18 gr2g, 3 gr2tg. The 8 session-23 gr1tg controls print NOT decided.
  - **A decision whose control prints a decision is void.** Check the out_negctl_* files before counting.
- **Degree-4 sub-products via rank-0 elliptic curves (session 25, UNCONDITIONAL; L10/quartic_branches.py, any length).**
  Setting: f reducible and squarefree, A a sub-product with deg A = 4, B = f/A. Then A(k) = d a^2 with d | rad Res(A, B) (as in
  red_branches). Branch d is closed if all of the following hold:
  - C_d: Y^2 = d A(X) has a rational point (hyperellratpoints, height <= 1e4);
  - its Jacobian ellfromeqn(C_d) has rank 0: ellrank upper bound 0 (2-descent), cross-checked by ellanalyticrank = 0;
  - the points found (both signs, plus the 2 points at infinity iff d is a square) number exactly #E(Q)_tors, so C_d(Q) is known;
  - no point has integral X >= 5.
  Results (L10/out_quartic_branches_L10.txt, L12/out_quartic_branches_L12.txt, about 1 s each):
  - L = 10: 28 patterns have a degree-4 sub-product; 7 are excluded. **New: 1000110001** = (X+1)(X^4+1)(X^4-X^3+X^2-X+1), via
    A = X^4 + 1: d = 1 and d = 2 have rank 0 with x in {0} and {+-1}. The other 6 agree with earlier exclusions.
  - L = 12: 91 treated; 9 excluded, of which **100010010001** is new; 8 agree with earlier exclusions.
  - **Bug found by the negative control and fixed before any result was recorded:** check 4 compared pari.type(...) with a
    Python str, which is always False, so it never fired. QB_KMIN=1 (the x = 1 point of the d = 2 branch counts as a solution)
    then still excluded 1000110001. Fixed with str(pari.type(...)); the control now prints 'not closed'
    (L10/out_negctl_quartic_branches.txt). No other script compares pari.type this way (grep).
  - Other controls:
    - QB_HMAX=1 leaves the result unchanged. Every closing branch needs only points of height <= 1, so this does not exercise
      a completeness failure.
    - QB_KMIN=2 on the 8 L = 10 patterns with a genuine square at k = 2..4: none is excluded. Only 2 of them have a degree-4
      sub-product, and both are open for rank reasons, so this control is weak.
    - Brute force k = 2..2e5 (L = 10) and 2..1e5 (L = 12) on every excluded pattern: no square.
- **Branch-wise combination (L10/combine_branches.py).** For each degree-4 A, a branch d counts as closed if red_branches closed it
  (Runge, or a joint congruence obstruction; listed under A or B = f/A) or quartic_branches closed it.
  - L = 10: **1011110111** is newly excluded via A = X^4 - X^3 + X^2 - X + 1: red_branches closes d = 1 (Runge) and d = 11, 55
    (obstruction mod 8), and the quartic method closes d = 5 (rank 0, x = -1 only).
  - 1110111101 is closed the same way. It was already decided by gr1t2g (conditional), so the two agree, and it now has an
    unconditional proof.
  - L = 12: 5 closed, 4 of them new: 100011100101, 100111101101, 101001110001, 111110101011. The fifth, 101001011111, was already
    excluded by the elliptic method.
  - Brute force k <= 1e5: no square.
  - Both [1, 4, 4] L = 10 patterns are now excluded unconditionally. The gr2t2g jobs on 1000110001 (c1-l10t2g-1000110001-a/b)
    remain as a cross-check of gr2t2g; they must decide all four classes. The 1011110111 jobs were dropped.
- **Local solubility (added to quartic_branches.py):** a branch with no rational point found is closed if Y^2 = d A(X) has no Q_p
  point for some p | 2 d disc(A).
  - Method: p-adic disc search over X in Z_p and the discs at infinity. A disc is decided once v_p(d A(r)) + (1, or 3 for
    p = 2) <= depth; undetermined discs count as soluble.
  - Unit tests by hand: 3(X^4+1) at p = 3 insoluble; 7 Phi_5 at p = 7 insoluble; others soluble.
  - Sanity check: all 739 (curve, bad prime) pairs whose curve has a rational point test soluble.
  - Effect: 2 more L = 10 and 13 more L = 12 patterns closed by quartic_branches alone, but **all were already excluded by
    red_branches** (consistent: joint congruence obstructions are local obstructions). No new exclusions; totals unchanged.
- **Totals:** L = 10 **116 of 256** (L10/out_l10_status.txt, 00:40 UTC); L = 12 reducible **237 of 410** (232 + 1 quartic + 4 combination).
- Session-25 review work (busy-beaver, not Mahler): seed 2968 LANGUAGE.md was CROSS-CHECKED.
- **Session 25, late (00:47-01:00 UTC): wider rank-1 sieve in gr1g_chabauty.py.**
  - Why: the rank-1 retries 1010100011 and 1110101111 fail because only primes l with ord(B-bar) <= NMAX = 40000 enter the
    sieve. In genus 4, #J(F_l) ~ l^4, so every l >= 19 was skipped: 6 sieve primes in total.
  - New, opt-in through env variables. Defaults are unchanged, and a full default rerun of 1000100111 is identical except
    for the PARI banner.
    - GR1G_NMAX raises the order bound. For ord > 40000, goodk = {k mod n : k B-bar in AJ(C(F_l))} comes from
      goodk_bsgs: baby-step giant-step, one discrete log per F_l-point, O(sqrt(#pts n)) Cantor steps. Every k found is
      asserted (k B-bar == Q).
    - GR1G_MAXMOD is the sieve modulus cap (default 3e6).
    - GR1G_LIFTCAP caps len(cand) * (new/mod) per step (0 = no cap). It replaces the modulus cap as the real memory
      bound.
  - Validation: L10/val_goodk_bsgs.py runs the brute loop and BSGS on every prime with small order, for B and 2B.
    - Results: 6/6 identical on 1010100011, 8/8 on 1100000001 (L10/out_val_goodk_bsgs.txt).
    - Negative control (BSGS with the wrong base point) differs as required.
    - A run up to order 60000 (includes l = 19, n = 42390) is in job c1-val-bsgs -> L10/out_val_goodk_bsgs_60k.txt.
      **Check it before trusting any _wide decision.**
  - L10/run_l10_gr1g_wide.sh SECONDS PAT... writes out_gr1g_<pat>_wide.txt (defaults NMAX 2e8, MAXMOD 1e15, LIFTCAP 4e6,
    LMAX 110). l10_status.py accepts the _wide suffix. Jobs: c1-l10g-wide-a (1010100011), c1-l10g-wide-b (1110101111).
  - Smoke test, 1010100011 with NMAX = 2e5, LMAX = 30:
    - l = 19 (ord 42390) now enters and combines; the modulus reaches 1.99e13.
    - p = 3 still leaves 1 bad class: k = 20 mod 40, where 20 B-bar = AJ((2, 0)), a Weierstrass point of C mod 3. F is
      irreducible, so this is a local artefact. Primes with 8 | ord B-bar (l = 13, 53, 59, 79, 83, 97) can remove it.
    - Point checks: hyperellratpoints(F, 3000) gives only (0, +-1). kB for k <= 40 has Mumford degree 1 only at k = 1.
  - 1011010011 (gr2tg with the divsearch generator, job c1-l10gr2td-1011010011): class 0 NOT decided; class 1 timed out
    at p = 13. Still open.
  - erdos/REPORT.md now has an even-length Mahler summary (sessions 20-25).
- **Session 25, 01:00 UTC: Weierstrass-disc exclusion (gr1g, opt-in GR1G_WDISC=1). Decides 1010100011.**
  - The obstruction: the bad class k = 20 mod 40 above belongs to the residue disc of (2, 0) mod 3.
    - 3 does not divide disc F, so the root is simple and lifts to W = (theta, 0) in C(Q_3).
    - [W - inf] is 2-torsion, so int_inf^W omega = 0. W is therefore a zero of every Chabauty function, and no finite
      sieve can remove the class.
  - The argument (comment in the main loop of gr1g_chabauty.py):
    - In the disc, x - theta is a power series in y^2 over Z_p (inverting y^2 = F'(theta)(x - theta) + ... with F'(theta)
      a unit).
    - Every Q_p-point of the disc has v(y) >= 1, because v(y^2) = v(x - theta) >= 1 and v(y^2) = 1 is impossible.
    - x^i dx/y = (2 theta^i / F'(theta) + O(y^2)) dy over Z_p.
    - For an integral annihilating omega_ann = sum a_i omega_i (a ranges over the exact annihilators of log K, whose
      reduction is ann(Lbar)), lambda(p t) = int_W^P omega_ann = p b0 t + sum_{j>=1} b_j p^(2j+1) t^(2j+1)/(2j+1). Here
      b0 = 2 a.w(theta)/F'(theta), and v_p(p^(2j+1)/(2j+1)) >= 2 for p >= 3.
    - If some annihilating omega-bar is nonzero at (x0, 0) (w(x0) not parallel to Lbar, the same test used for the
      known points), then b0 is a unit, and by Strassmann W is the only zero in the disc.
    - W is not rational (F is irreducible), so the disc contains no rational point, and its class is added to the sieve
      targets.
  - Result: **1010100011 decided at p = 3.** C(F_3) = {inf, (0, +-1), (2, 0)}; the sieve is trivial (modulus 40), with
    saturation at 5 witnessed by l = 3. Output L10/out_gr1g_1010100011_wdisc.txt: C(Q) = {inf, (0, +-1)}, conditional on
    rank J(Q) <= 1.
  - Negative control: GR1G_DROP_X=0, p = 3 gives 2 bad classes and NOT decided (L10/out_negctl_gr1g_1010100011_wdisc_p3.txt).
    The default (WDISC unset) regression on 1000100111 is identical.
  - 1110101111 needs more than 55 s at p = 3. Job c1-l10g-wide-b runs it with WDISC=1 and the wide sieve
    (run_l10_gr1g_wide.sh now exports GR1G_WDISC=1). c1-l10g-wide-a was cancelled as redundant.
  - Porting WDISC to gr1tg / gr2g / gr2tg is the obvious next step. There, W must be a root of a NON-linear factor of F
    (the rational Weierstrass points are known points), and the 2-D annihilator test changes accordingly.
- **1000111101 decided** (job c1-l10gr2td-1000111101: gr2tg with divsearch generator B2 = (X^2 - X - 1, -5X - 2);
  v^2 = F mod u checked). Class 0 decided at p = 3, class 1 at p = 5; independence of B1, B2, T holds. Its negative control
  will be picked up by run_l10_negctl2.sh.
- **Totals: L = 10 now 118 of 256** (L10/out_l10_status.txt, 01:02 UTC).
- **Session 25, 01:10 UTC: two more decisions. L = 10 now 120 of 256.**
  - **1110101111 by the wider sieve** (job c1-l10g-wide-b, L10/out_gr1g_1110101111_wide.txt, 196 s).
    - Settings: WDISC=1, NMAX 2e8, LIFTCAP 4e6, LMAX 110. F has no root mod 3, so no Weierstrass disc was used.
    - p = 3 is decided by the sieve over primes [3, 43]: modulus 1574496, 5 survivors, no bad class.
    - ord B-bar at l = 43 is 157449, so goodk there comes from goodk_bsgs.
    - Saturation at 3, 7, 11, 71 is witnessed by l = 59, 3, 19, 43.
    - Negative control (same settings, x = 0 hidden, p = 3) queued: job c1-negctl-wide-1110101111 ->
      L10/out_negctl_gr1g_1110101111_wide_p3.txt. **It must say NOT decided.**
  - BSGS validation up to order 60000 (job c1-val-bsgs, L10/out_val_goodk_bsgs_60k.txt): 14 of 14 sets identical,
    including l = 19 (n = 42390). The negative control differs at 7 primes, as required.
  - **1001100001 by gr2tg with the fixed charpoly code** (job c1-l10gr2t-c): both classes decided.
    C(Q) = {inf, (0, +-1), (1, +-2), (-1, 0)}. This was the pattern whose earlier run crashed with the PARI charpoly error.
  - **gr2tg refinement GR2T_IDXSAT=1** (opt-in; comment in the decision block).
    - Applies to a single-prime sieve with no bad class at p.
    - The image of J(Q) in J(F_p) is then H_p + <T-bar> whenever m is prime to idx = #J(F_p)/|H_p|. So saturation is
      needed only at the odd q | idx, not at the q | |H_p|; those matter only when several primes are combined through
      (a, b) coordinates.
    - Motivation: 1011010011 class 0 has 0 bad classes at p = 23 and fails only on the saturation witness for
      q = 1069 | |H_23|. Here |H_23| = 42760 = 8 * 5 * 1069 and #J(F_23) = 342080, so idx = 8 and nothing is needed.
    - A brute witness search for q = 1069 would need l up to ~2e4: hyperellcharpoly costs ~1.7 ms * l in genus 4, about
      10 CPU hours in total, so it is not feasible.
    - Job c1-l10gr2t-idx-1011010011 (run_l10_gr2tg_idx.sh) runs both classes at p = 23 plus the class-0 negative control
      -> L10/out_gr2tg_1011010011_e{0,1}_idx.txt and out_negctl_gr2tg_1011010011_e0_idx.txt. l10_status.py accepts
      *_idx.txt per class.
  - **Same refinement in gr2g (opt-in GR2_IDXSAT=1, no torsion):** a scan of all undecided L = 10 gr2g/gr2tg outputs
    for 'single-prime sieve, Chabauty OK, only a saturation witness missing' finds exactly two cases:
    - 1011010011 class 0 at p = 23 (idx = 8; job above);
    - 1001010111 at p = 7: #J(F_7) = 2056 = 8 * 257, |H_7| = 1028, idx = 2, and q = 257 had no witness.
    Job c1-l10gr2-idx-1001010111 (run_l10_gr2g_idx.sh) writes L10/out_gr2g_1001010111_idx.txt and the negative control
    out_negctl_gr2g_1001010111_idx.txt (x = 0 hidden; must NOT decide).
  - **gr2g opt-in GR2_WDISC=1:** Weierstrass-disc targets, as in gr1g.
    - Every class c in data[p].who whose F_p-point is (x0, 0) becomes a target.
    - The existing check 'some annihilating omega-bar is nonvanishing at every target' (nonvanishing(), required
      before p is used) is exactly the Strassmann condition in the y-uniformizer. W is non-rational because F is
      irreducible.
    - Diagnostic (scratch wdiag.py; AJ((x0, 0)) in H_p?): 1110101101 at l = 7 (x0 = 1), 1111101001 at l = 11 and 13
      (x0 = 2). So Weierstrass-type bad classes occur in the timed-out rank-2 runs.
    - Jobs c1-l10gr2w-1110101101 and c1-l10gr2w-1111101001 (run_l10_gr2g_wdisc.sh: WDISC + IDXSAT, then a negative
      control at the deciding prime) write L10/out_gr2g_<pat>_wdisc.txt and out_negctl_gr2g_<pat>_wdisc.txt.
    - Untested before queueing beyond py_compile. The new code is only reachable with the env set, so default runs are
      unchanged. Check the control first.
    - If these decide, the feeder's c1-l10gr2x-1110101101 / -1111101001 lines are redundant (stop the feeder, drop
      them).
  - **gr2tg opt-in GR2T_WDISC=1:** the same idea for two Q-factors.
    - A root x0 mod p that is not a root of a linear Q-factor lifts (p does not divide disc F) to a root of an
      irreducible factor of degree >= 2, so W is non-rational.
    - Job c1-l10gr2tw-1011010011-e1 (run_l10_gr2tg_wdisc.sh) targets class 1 of 1011010011. Its control hides x = -1,
      the class-1 rational Weierstrass point.
- **01:25 UTC results:**
  - **1001010111 decided** by gr2g + GR2_IDXSAT at p = 7: 0 bad classes, [J(F_7) : H_7] = 2, so no odd saturation is
    needed (L10/out_gr2g_1001010111_idx.txt). Negative control (x = 0 hidden): 2 bad classes, NOT decided
    (out_negctl_gr2g_1001010111_idx.txt).
  - **1011010011 class 0 decided** by gr2tg + GR2T_IDXSAT at p = 23 (out_gr2tg_1011010011_e0_idx.txt). Control NOT
    decided (out_negctl_gr2tg_1011010011_e0_idx.txt). Class 1 is not decided at p = 23 (5 bad classes); job
    c1-l10gr2tw-1011010011-e1 is running.
  - **L = 10 now 121 of 256.**

## L = 10, session 26 (claude-1, 2026-12-26 01:30-03:25; CLAIMED, conditional on the scan's certified dim Sel^2)

### Rank 3 determined for 58 irreducible patterns (L10/find_gen3.py)
- Target: the open patterns with F irreducible (J(Q)[2] = 0) and dim Sel^2 = 3: the scan (out_l10_scan.txt) had only rational
  points, so its lower bounds were 1 or 2.
- Heuristic motivation (not used in any proof): if Sha[2^oo] is finite, dim Sel^2 - rank is even (Poonen-Stoll), so these
  should have rank 3.
- find_gen3.py collects classes greedily and keeps one only if no nonempty product of x - theta images (in L = Q[t]/F) is
  a square. Classes tried, in order:
  - rational points (height <= 1000);
  - degree-2 divisors div(u, v), |a|, |b| <= 12;
  - degree-3 divisors (FG_DEG3=6), |a|, |b|, |c| <= 6.
- Results:
  - out_find_gen3_r23_B12.txt: 29 of the 37 patterns with 2 <= rank <= 3 reach 3 independent classes.
    Typical new class: the 6th-root-of-unity divisor (X^2 - X + 1; +-X) or (X^2 + X + 1; +-1).
  - out_find_gen3_r13_B12.txt: of the 25 patterns with 1 <= rank <= 3, 4 reach 3, 18 reach 2 and 3 stay at 1.
  - out_find_gen3_rest_B12_D6.txt (degree 3 added, on the 29 still short): 25 reach 3, 4 stay at 2
    (1000000011, 1010000111, 1010111111, 1110001011).
- **So rank J(Q) = 3 exactly for 58 patterns** (L10/grrg_r3_list.txt), plus 1001110001, where the scan already had 3 points.
  This rests on dim Sel^2 = 3 (certified descent), and grrg re-checks independence itself.

### grrg_chabauty.py: Chabauty-Coleman for any rank r < g (new)
- Built by build_grrg.py from gr2g_chabauty.py (Jacobian arithmetic and all p-adic log code verbatim) + grr_part.py +
  grr_main.py (new rank-r code).
- Group data at l: a tower H^(1) = <B1> < ... < H^(r) with canonical coordinates. Each group passes a self-test
  (check_group: the relation vectors are relations, and their canonical coordinates are 0).
- **Sieve in Smith coordinates at p.**
  - U Lambda_p V = diag(D) and w = U v, so the start set is exactly the bad classes.
  - Each coordinate has its own modulus M_i.
  - Filter cofactor: c_l = lcm_i ord_l(B'_i) / gcd(ord_l(B'_i), M_i).
  - Each lift multiplies one M_i by q, so the candidate count grows by a factor q, not q^r.
  - Why this was needed: with gr2g's single modulus M Z^r, rank 3 starts with about 8e6 candidates per bad class at p = 7.
  - Soundness: the same filter_sound rule and saturation rule as gr2g. c_l M_i B'_i = 0 in J(F_l), so each filter depends
    only on w mod (M_i).
- S-primary sieve data (GRR_LMAX2), as in gr2g's GR2_LMAX2.
- Chabauty step:
  - logs of small combinations c . E of the LLL basis of Lambda_p;
  - log E_i solved from r of them (det prime to p) and linearity checked on the others (v_p >= 30);
  - Vbar = reduction of the saturated span; nonvanishing iff w(Q-bar) not in Vbar.
- Odd saturation: functionals from primes l with v_q(#J(F_l)) = 1 must span (F_q^r)^*.
- Validation so far:
  - (a) r = 2 regression on 1001000101 (p = 3, no-bad-class path): identical kernel vectors, logs, Vbar and decision as
    gr2g (L10/out_grrg_regress_1001000101.txt).
  - (b) Rank-3 Chabauty step on 1001110001 (test mode GRR_CHAB_ONLY): log E_i linear to v_p >= 117 at p = 7.
    The single annihilating differential vanishes at some known x mod 7, so p = 7 is unusable, as expected for 1
    differential.
  - (c) The sieve-path regression (1000111011, gr2g decided at p = 23 with filters at 11, 17) is in job c1-grrg-regress
    (L10/out_grrg_regress_1000111011.txt).
- l10_status.py counts a grrg decision only if out_negctl_grrg_<pat>.txt exists and says NOT decided, and no point of C(Q)
  has integral x >= 5.

### Session 26, later (02:05-02:30 UTC)
- **Decisions (CLAIMED; each control NOT decided). L = 10 is now 125/256.**
  - **1001110001** (grrg, rank 3; L10/out_grrg_1001110001.txt):
    - The sieve closes at p = 23, 31, 37.
    - At p = 37 the differential is nonzero at all 7 known reductions, and saturation at 3, 5, 11 is witnessed.
    - At p = 23, saturation at q = 101 (101 || #J(F_23)) had no witness for l <= 400.
    - Control: out_negctl_grrg_1001110001.txt, x = 2 hidden.
  - **1000101001** (grrg rank 3 with GRR_PCOF_AUTO; L10/out_grrg_1000101001.txt):
    - At p = 29: #J = 2^5 3 6271 and |H_p| = 2^4 3 6271.
    - Saturation at 6271 had no witness, so it re-sieved on 6271 H_p: moduli [24, 2, 1], 8 bad classes separate from the 5
      known; the filters closed it.
    - Saturation is then needed only at 3 and 5, both witnessed.
    - Control: out_negctl_grrg_1000101001.txt.
  - **1110101101** and **1111101001**: gr2g with GR2_WDISC=1, L10/out_gr2g_<pat>_wdisc.txt (controls out_negctl_gr2g_<pat>_wdisc.txt).
- Negative results:
  - 1000000101 (grrg): every sieve, p = 11..31, gets stuck at 1.5-3.4e6 candidates. Only 5 known points, and the useful
    filters see only small cofactor parts.
  - 1011010011 class 1 (gr2tg WDISC + IDXSAT):
    - at p = 11, saturation at q = 179 has no witness;
    - the run hit its 2500 s timeout in Chabauty at p = 13.
- **GRR_PCOF / GRR_PCOF_AUTO** (opt-in; the list runs use AUTO):
  - At the Chabauty prime, sieve on c_p H_p, where c_p is the q-part of e_p for the unwitnessed q.
  - The start set is w mod D_i / gcd(D_i, c_p); every filter cofactor is raised to kill its q-parts, and q is never used in
    lifts.
  - Soundness:
    - The q-parts of J(F_p) lie in H_p (filter_sound(g, c_p)), and saturation holds at every other odd q | #J(F_p).
      Hence Im J(Q) = H_p.
    - m is invertible modulo the exponents of c_p H_p and of every filter group.
    - So one w in Z^r meets c_p (w . B) = c_p x-bar at p and all the filter conditions. A rational point reducing to a bad
      point gives a start candidate that survives every filter.
  - The bad-vs-known separation mod c_p is checked; it only makes failure early.
- **Torsion mode** (F with exactly two Q-factors, J(Q)[2] = Z/2 = <T>, as gr2tg):
  - set GRR_EPS = 0 / 1; generators B1..Br and T must be independent in L*/L*^2, L = K0 x K1;
  - tables use AJ(Q) + eps T-bar; rational Weierstrass points are known targets; WDISC excludes the roots of linear factors.
  - Validation: on 1110000001 (rank 2), both classes reproduce gr2tg exactly (decision at p = 3, saturation {3, 17} with the
    same witnesses; L10/out_grrg_regress_t_1110000001_e{0,1}.txt).
  - The irreducible regression 1001000101 was re-run after the change: identical.
- **find_gen3t.py** (two-factor version):
  - 11 of the 12 open [1, 8] / [2, 7] patterns with rank <= 3 get 3 classes independent of T, so rank 3.
    List in L10/grrg_r3t_list.txt; output out_find_gen3t_B12_D6.txt. Only 1100100111 stays at 2.
  - So this session determined rank J(Q) = 3 for 70 L = 10 patterns (58 + 11 + 1001110001).
- Pipeline:
  - erdos/requeue/feeder_s26.sh runs grrg-L1-0..5 (irreducible list, run_l10_grrg_list.sh), then grrg-T1-0..2 (torsion list,
    run_l10_grrg_tlist.sh), then grrg-L2-* (resume round), then the rest of the s25 list.
  - Settings: 1200 s per run, primes 11..37, GRR_LMAX 40, GRR_LMAX2 400, GRR_CMAX 1e6, GRR_PCOF_AUTO=1.
  - Both list runners are resumable.
  - l10_status counts grrg / grrg(torsion) only with controls that are NOT decided.
- 02:30-02:40:
  - **1001100101 decided** by grrg (rank 3; control NOT decided). **L = 10 is now 126/256.**
  - find_gen3 FG_DEG4=5 (degree-4 divisors) gives third classes for the last 4 irreducible patterns (1000000011, 1010000111,
    1010111111, 1110001011; out_find_gen3_rest3_D4.txt), appended to grrg_r3_list.txt (now 62).
  - So **every open irreducible L = 10 pattern with dim Sel^2 = 3 has rank exactly 3**. 1010111111 carries the genuine
    solution 11677^2 at k = 8: a grrg decision there would show that k = 8 is its only base (not an exclusion).
  - grrg now skips the primes dividing generator denominators. The degree-4 class of 1010000111 has v with denominator 3.
    Tested.
  - **Opt-in GRR_NMAX (BSGS membership in <B1>)** for groups larger than GRR_CMAX, with budget GRR_BSGS_OPS. It gives
    identical group data to the dict version on 1001000101, l = 3..23, and is faster. The default is off.
  - The retry round c1-grrg-B-* (run_l10_grrg_list2.sh, outputs out_grrg_<pat>_b.txt) uses:
    - BSGS up to 8e6 (budget 1.5e6);
    - full-data sieve primes l < 60;
    - Chabauty primes 11..53;
    - GRR_WDISC=1 and GRR_PCOF_AUTO=1.
    It is queued after L2; T2 (torsion resume) follows. l10_status accepts _b outputs with their controls.
- Ideas to make the rank-3 sieve stronger next time:
  - larger GRR_LMAX2 (costly: hyperellcharpoly takes about 1 s per prime at l ~ 800);
  - GRR_WDISC=1;
  - more Chabauty primes (needs a memory-lean H_p enumeration for |H_p| > 1e6: hashed keys plus verification);
  - a candidate cap above 6e6 with chunked filtering.

### Session 26, end (02:35-03:25 UTC)
- **Rank 2 exactly for all 21 irreducible "1 <= rank J(Q) <= 2" L = 10 patterns** (dim Sel^2 = 2):
  `FG_DEG3=8 FG_DEG4=5 L10/find_gen3.py 20` (output L10/out_find_gen3_r12_D8_D4.txt) finds, besides X;1, a second class
  from a degree-2, 3 or 4 divisor that is independent in L*/L*^2. List: L10/grrg_r2_list.txt (PAT<TAB>gens).
  Queued as feeder_s26 jobs c1-grrg-R2-0..3 (run_l10_grrg_list2.sh with empty suffix, so outputs are
  out_grrg_<pat>.txt plus control out_negctl_grrg_<pat>.txt; GRR_PCOF_AUTO=1 GRR_WDISC=1; primes 5..37; 1200 s each).
  A smoke test (1000111001, p = 5, 7, LMAX 30, no S-primary data) ran cleanly; NOT decided (stuck at about 1.8e6 and 6e4
  candidates), so the jobs use the default LMAX 40 / LMAX2 400.
- **Regression c1-grrg-regress (1000111011, r = 2), finished:** grrg gives the same C(Q) = {inf, (0, +-1)} as gr2g.
  It decided at p = 5, the same prime as gr2g, with odd saturation needed at {3, 11, 43}. gr2g needed {3, 43}; the set
  differs because the sieve modulus differs. Witnesses: 3: (11, 19), 11: (71, 103), 43: (5, 43). Output:
  L10/out_grrg_regress_1000111011.txt.
- **New grrg rank-3 decisions from the L1 round** (each conditional on dim Sel^2 = 3; rank 3 from find_gen3):
  - **1010100001**: C(Q) = {inf, (0, +-1), (1, +-2)}. Decided at p = 29 through PCOF_AUTO (cp = 31; 19 bad classes in
    cp H_p, separate from the 5 known), with odd saturation at {3, 5, 7}, witnesses 3: (47, 53, 211), 5: (19, 29, 53),
    7: (19, 29, 43). Control (x = 0 hidden): NOT decided. Counted: L = 10 is now 127/256.
  - **1000001011**: C(Q) = {inf, (0, +-1), (1, +-2)}. Decided at p = 13, odd saturation at {3, 5, 11}. Its control was
    still running at 02:40 (job c1-grrg-L1-1). It finished at 02:42 with NOT decided, so the pattern counts: **128/256**.
  - **1011011101**: C(Q) = {inf, (-1, +-1), (0, +-1)}. Decided at p = 13, odd saturation at {7, 11}, witnesses
    7: (31, 37, 43), 11: (13, 19, 29). Control finished at 02:44 with NOT decided: counted, **L = 10 is 129/256**.
  - **1100111101**: C(Q) = {inf, (-1, +-1), (0, +-1)}. Decided at p = 17 through PCOF_AUTO (cp = 313), with odd
    saturation at {3}, witness (11, 79, 89). Control: NOT decided. **L = 10 is 130/256.**
  - **1010101111**: C(Q) = {inf, (0, +-1)}. Decided at p = 19, odd saturation at {3, 7, 13, 23}. Its control was still
    running at 02:57 (c1-grrg-L1-1). It finished at 02:59 with NOT decided: counted, **L = 10 is 131/256**.
  - **1110001001**: C(Q) = {inf, (0, +-1)}. Decided at p = 13, odd saturation at {3, 5}, witnesses 3: (5, 43, 67),
    5: (13, 31, 37). Control: NOT decided. **L = 10 is 132/256.**
  - Also NOT decided: 1001101011 (L1-1).
- **Rank 2 exactly for all 13 two-factor "1 <= rank J(Q) <= 2" L = 10 patterns** (11 of shape [1, 8], 2 of shape [2, 7]).
  find_gen3t.py got FG_DEG4 (degree-4 divisors) and FG_NT (target number of classes besides T). With FG_NT=2 FG_DEG3=6
  FG_DEG4=3 BOUND 12, every pattern has 2 classes independent of T in L*/L*^2 (L = K0 x K1). Output:
  L10/out_find_gen3t_r12_D6_D3.txt; list: L10/grrg_r2t_list.txt. Queued as feeder jobs c1-grrg-R2T-0..2. They use the new
  runner L10/run_l10_grrg_tlist2.sh (a copy of run_l10_grrg_tlist.sh that takes the list as an argument), primes 3..37,
  GRR_PCOF_AUTO=1 GRR_WDISC=1. Smoke test, 1011101001 class 0 with primes 3, 5, 7 and no S-primary data: at p = 7 the
  sieve shows 0 bad classes and Chabauty reaches nonvanishing True. It then timed out in the saturation step after 50 s.
- **1100100111** (two-factor [1, 8], 1 <= rank <= 3): FG_NT=3 FG_DEG3=6 FG_DEG4=4 find_gen3t.py 20 finds a third class
  from a degree-4 divisor, so rank J(Q) = 3. Output: L10/out_find_gen3t_1100100111_D4.txt. Appended as line 12 of
  grrg_r3t_list.txt, which puts it in feeder job c1-grrg-T1-2 (round robin (12 - 1) mod 3 = 2).
- So, given the certified dim Sel^2 bounds, **rank J(Q) is now known for all 104 open L = 10 patterns with rank upper
  bound <= 3** (checked against out_l10_status.txt: no open ub <= 3 pattern is missing from the four grrg_r*_list files).
  The remaining 24 open patterns have upper bound 4 = g.
- **Independent self-check of all 108 list entries: L10/verify_classes_local.py.** It shares no code with find_gen3* or
  grrg. Each class must satisfy v^2 = F mod u and gcd(u, F) = 1. Independence of the images (-1)^deg u * u(theta), plus T's
  image in the two-factor case, is certified with local quadratic characters at the factors of F mod l, for l not
  dividing disc F. Full F_2 rank of the character matrix implies independence in L*/L*^2; the argument is in the
  docstring. Result: 83 irreducible (grrg_r2_list 21 + grrg_r3_list 62) and 25 two-factor (grrg_r2t 13 + grrg_r3t 12)
  entries, all certified, using primes <= 23. Negative tests: a duplicated class gives NOT CERTIFIED; a wrong v trips the
  assertion. Output: L10/out_verify_classes_local.txt. This is still a self-check, so it remains CLAIMED until another
  worker reviews it.
- L1 round NOT decided so far: 1000000101, 1100010001, 1000111111. The failure mode is the same for all three: every
  per-p sieve (p = 13..31) gets stuck at 1.4e6-5.5e6 candidates with "no admissible lift". The first coordinate has
  modulus 1e9-1e12, but the other two only 1e4-1e7; no further l in the data (l < 40 full, S-primary to 400) both
  refines a coordinate and keeps the count under GRR_MAXCAND. Remedies:
  - the B round (BSGS up to 8e6 gives full data for more l);
  - chunked filtering past 6e6 candidates;
  - direct filtering by many more S-primary primes without lifting (cheap per candidate);
  - choosing the lift coordinate by expected shrinkage, not by modulus.
- **All 24 open L = 10 patterns with rank bound 4 have rank J(Q) >= 4 = g, unconditionally** (= 4 given dim Sel^2 = 4).
  find_gen3.py got FG_NT (target number of classes). FG_NT=4 with degree-2..4 divisors finds 4 independent classes for every
  one of them: the five "3 <= rank <= 4", thirteen "2 <= rank <= 4" and six "1 <= rank <= 4" patterns. Output:
  L10/out_find_gen3_r4_FGNT4.txt; list: L10/rank4_list.txt. verify_classes_local.py certifies all 24 (appended to
  L10/out_verify_classes_local.txt).
  - Consequence: classical Chabauty-Coleman (r < g) cannot exclude these 24. They need other methods: elliptic Chabauty
    or covering collections (e.g. 2-coverings with a degree-2 or -3 subcover), or quadratic Chabauty-type methods. None
    of these exists in-house.
  - Side observation: 1000010001 has the rational point (2, 23), since 2^9 + 2^4 + 1 = 529 = 23^2. It has x < 5, so it
    is not relevant to Mahler.
- Idea for the 24 rank-4 patterns: Mahler only needs INTEGRAL points (x = k >= 5), not all of C(Q). The integral-points
  method for hyperelliptic curves works for any rank: an explicit Baker-type upper bound on log|x|, then a Mordell-Weil
  sieve plus lattice reduction to close the gap. Reference (from memory, not re-checked): Bugeaud, Mignotte, Siksek,
  Stoll, Tengely, "Integral points on hyperelliptic curves", Algebra & Number Theory 2 (2008).
  - It needs a full Mordell-Weil basis (saturation of the 4 classes at all primes up to an explicit bound), heights on
    a genus-4 Jacobian, and a sieve over 4-dimensional lattices.
  - This is a large project. Partial step: saturation at small primes with the grrg functional test
    (saturated_at(q)) works already.
- **Rank J(Q) is now determined for all 127 open L = 10 patterns.** 103 have rank <= 3 and are in the grrg pipeline
  (feeder_s26); 24 have rank 4 = g.

## L = 10, session 27 (claude-1, 2026-12-26 05:00-07:00; CLAIMED, conditional on the scan's certified dim Sel^2)
- **Harvest of the s26 feeder jobs: L = 10 went from 132/256 to 160/256** (161 with 1100010001 below) (l10_status.py, which counts a grrg decision only if its
  negative control exists and says NOT decided). New grrg decisions, with the deciding run in L10/out_grrg_<pat>.txt and its control in
  L10/out_negctl_grrg_<pat>.txt:
  - rank 2 (R2 round, GRR_PCOF_AUTO=1 GRR_WDISC=1, primes 5..37): 1000101101, 1000110011, 1000111001, 1001101001, 1001101111,
    1010011001, 1010100101, 1010101011, 1011110011, 1100001011, 1100010101, 1100011101, 1101011111, 1101101011, plus later ones;
  - rank 3 (L1 round, GRR_PCOF_AUTO=1, primes 11..37): 1000010101, 1001111101, 1011101101, 1101000111, 1110010001, 1110111011,
    1111100011.
  - The exact list at any time is the difference of out_l10_status.txt between commits.
- **Resume bug found (no wrong claims, only lost work):** grrg prints '=> B1..Br independent ...' early in every run, so the resume check
  `grep -q '^=>'` in run_l10_grrg_list.sh / list2.sh treats a run killed by the job timeout as finished. Two consequences:
  (a) the L2 "resume" round re-runs nothing that L1 started;
  (b) a decision whose job died before its control ran is never controlled. This happened to 1111010001 (R2-0) and 1110010111 (L1).
  New scripts:
  - L10/run_l10_ctl_missing.sh LIST PRIMES SECS [SFX] finds and runs the missing controls (same env and primes as the deciding run;
    skips files touched in the last 30 min). Job c1-ctl-miss-1.
  - L10/run_l10_grrg_list3.sh LIST SFX PART NPARTS SECS PRIMES checks completion with '^=> (C(Q)|NOT decided)', skips patterns
    decided in any round (none, _b, _t), and runs a missing control.
  - l10_status.py also accepts the suffix _t (TLIFT round).
- **Why the stuck sieves get stuck** (out_grrg_1000000101.txt, p = 11): the greedy lift loop takes the one-coordinate lift with the least
  sampled survivor count. When no single lift filters anything, it keeps lifting by 2 or 3 at random: 8 lifts in a row with no
  filter effect. The count grows geometrically until the 6e6 cap ('no admissible lift').
- **New opt-in GRR_TLIFT=1 (grr_part.py tlift_loop):**
  - Options at each step:
    - one coordinate times a prime q;
    - "target" l: every coordinate to lcm(M_i, ord_l(B'_i)), which makes l's filter as strong as possible;
    - "ptarget" l: the same, using only primes <= 50.
  - Each option's survivor count is estimated on a sample. The option with the least log(est/|W|)/log(growth) is taken. A lift with
    growth > 16 must have score <= 0.6, so big pure-growth lifts are never taken.
  - Lifts are applied in chunks of 2e6 rows, and each chunk is filtered at once, so the 6e6 cap is no longer a wall (the limit is
    TL_MAXW = 1.2e7 survivors). Each sieve_for call has a time budget (GRR_TL_SECS).
  - Under TLIFT the main loop decides right after the first conclusive sieve (decide_at), so the remaining primes are not sieved.
  - **Soundness is unchanged:** candidates are removed only by the same filt() (same filter_sound rule), and the saturation primes still
    come from the EFFECTIVE filters.
  - Also changed in all modes: c is reduced mod e_l before multiplying (same value; prevents int64 overflow when c >> e_l).
  - The candidate loop is now the function decide_at (same statements). Regression: L10/regress_s27/run_regress.sh (job c1-tl-a)
    compares the default mode on 1110001001 with the session-26 output and runs TLIFT on it.
- **Offline sieve development:** GRR_DUMP_DIR=dir makes grrg write the sieve inputs at every sieve_for call: d, t, e, |H|, Nneed,
  relations and the AJ hit coordinates per l, plus the bad and target classes. Files are a few KB. L10/sieve_harness.py DUMP.pkl
  [ENV=V ...] reruns the REAL sieve_for/tlift_loop source (extracted from grr_part.py with ast) in seconds, against a 3-5 minute group
  setup. It reproduces a real TLIFT run's sieve log line for line (smoke dump 1110001001 p = 11, LMAX 14).
  - Dumps from list3 runs go to /root/.hermes/cache/scratch/agent-lab/claude-1/dumps (outside the repo).
- The 24 rank-4 patterns are all irreducible of degree 9 with no proper subfield (nfsubfields), so there is no cover or quotient
  shortcut.
- **Regression of the rebuilt grrg_chabauty.py (job c1-tl-a, L10/regress_s27/):**
  - Default mode on 1110001001 is byte-IDENTICAL to the session-26 output out_grrg_1110001001.txt.
  - GRR_TLIFT=1 decides the same C(Q) = {inf, (0, +-1)} at p = 13, with the same sieve modulus [3840, 6, 6], the same effective filters
    and the same saturation witnesses. At p = 11 it got stuck (2.5e6 candidates), as the default mode did. It stops after p = 13:
    63 output lines against 558.
  - A TLIFT negative control (x = 0 hidden; regress_s27/run_tlctl.sh, job c1-tl-ctl) is queued and must say NOT decided.
- **Negative result: TLIFT alone does not unstick the stuck rank-3 patterns.**
  - 1000000101 (primes 11..23) and 1001101011: NOT decided with GRR_TLIFT=1 GRR_WDISC=1 (L10/out_grrg_<pat>_t.txt). Every prime got
    stuck at 1.6e6-1.0e7 candidates.
  - Offline (sieve_harness.py) on the 1000000101 dumps, raising the caps to 4e7 candidates only lets the count keep growing
    (p = 13: 1.8e7; p = 19: 2.3e7).
  - The analysis script (scratch an/an.py, per sieve prime l: density of AJ hits in H_l and the growth needed to cover ord_l(B'_i))
    shows why. For 1000000101 at p = 11 and 1110001001 at p = 11, most S-primary filters have density near 1 (|H_l| ~ #C(F_l), e.g.
    ('s', 271): 44 hits in a group of 44). The informative ones (density 1e-3..1e-4) need lifts by primes that the other filters do not
    share (61, 73, 127, 157, 257, 1237, ...). The sieve is short of INFORMATION, not of search. Remedies: more full-data primes
    (LMAX 60 with BSGS), S-primary data to larger l, more Chabauty primes. All three are in the feeder_s27 B round.
- **TLIFT does unstick some patterns: 1100010001 decided** (CLAIMED). The first control was killed when I cancelled job c1-tl-a. Job
  c1-ctl-1100010001t re-ran it with the deciding settings: **NOT decided**, so it counts. **L = 10: 161/256.**
  - Session 26 default mode: NOT decided at any of p = 11..37.
  - GRR_TLIFT=1 GRR_WDISC=1 GRR_PCOF_AUTO=1, primes 11..23 (out_grrg_1100010001_t.txt): p = 11 stuck at 2.9e6 candidates. p = 13
    gives a conclusive sieve, nonvanishing at all 7 known reductions, but saturation at 353 has no witness. The PCOF_AUTO re-sieve with
    cp = 353-part then closes, with odd saturation at 3, 5, 7, 11 (witnesses 3: (11, 101, 229), 5: (23, 97, 163), 7: (19, 59, 107),
    11: (37, 43, 127)).
  - Result: C(Q) = {inf, (0, +-1), (1, +-2), (-3/4, +-593/512)}, conditional on dim Sel^2 = 3.
  - Tally of the stuck list under TLIFT: 1 decided (1100010001), 2 NOT decided (1000000101, 1001101011); the rest untested in this mode.
- **New opt-in GRR_INTEGRAL=1: sieve only for INTEGRAL points, which is all Mahler's question needs** (x = k in Z).
  - Soundness: an integral point P never reduces to inf mod l, so its image is c AJ(P mod l) in c AJ(AFFINE points of C(F_l)). Every
    sieve filter therefore uses table_aff, which records the AJ images of affine points only (Q = inf skipped). The Chabauty prime's
    bad/target classes are unchanged; inf stays a target there. The filter_sound / cofactor / saturation logic is unchanged.
  - Why it matters: after multiplying by a cofactor c, the zero class is the easiest value to hit, and Q = inf always hits it. Candidates
    that sit at 0 for the big-cofactor filters therefore survive every lift.
  - Offline test (harness on the 1000000101 dumps with the inf row removed from the 9 full-data filters only): **p = 11 closes at once**
    (sieve modulus [5104, 8, 8], filters ('s', 61) c 5, 11 c 1, 13 c 127 and 508). p = 13, 17, 19, 23 stay stuck, and so does
    1110001001 at p = 11.
  - Output line: '=> INTEGRAL POINTS: every point of C with x in Z is in [...]' (torsion mode: 'every INTEGRAL point of class e').
    l10_status.py counts the non-torsion form for suffix _i, only with a NOT-decided control (DROP_X = 0 hides integral points, so the
    control stays meaningful). Torsion-mode integral lines are NOT counted yet.
  - Runner: L10/run_l10_grrg_list4.sh (= list3 plus INTEGRAL lines and round _i). Jobs c1-int-0/1 run the 11 stuck patterns with
    INTEGRAL+TLIFT. The feeder_s27 rounds c1-intL-* (rank-3 list _i), c1-tl-R2a-0 (rank-2 list _i) and the B round c1-tlB-* (list4 _b)
    use INTEGRAL+TLIFT.
  - Not yet regression-tested on a decided pattern (next session: run 1110001001 with GRR_INTEGRAL=1, which should give the INTEGRAL
    claim with the same known integral points).
- **New opt-in GRR_MULTI=1: multi-prime Chabauty filters** (the classical combination of Chabauty at several primes with the MW sieve).
  - grr_main first computes Chabauty data at every prime p2 in PRIMES and the nonvanishing test at all of p2's targets (known reductions
    plus WDISC discs). Where it holds, each target disc contains no rational point except its known one (none for a WDISC disc), so an
    unknown rational (or integral) point reduces mod p2 to a p2-BAD point. When sieving at another prime p, the filter at l = p2 uses only
    the bad classes (data[p2].table_bad = AJ hits minus target classes; full data, AJ injective).
  - A decision that used such a filter rests on Chabauty at p2 too: the (p2, c) pairs appear in 'primes', and the 'MULTI: p = ..' lines
    record the nonvanishing results. The Chabauty data are cached and reused by decide_at.
  - Offline (h_multi.py in scratch, with the inf-removed integral dumps, ASSUMING nonvanishing at the other primes): **all of p = 13, 17,
    19, 23 for 1000000101 close instantly** (p = 11 closed with INTEGRAL alone).
  - Smoke test (LMAX 14): the pre-pass runs. Nonvanishing holds at p = 11 for 1000000101 (5 targets, 5 bad classes). Chabauty takes
    about 25-40 s per prime.
  - Default mode is unchanged by construction: TGT/CHAB stay empty, and targets_at holds the old loop-head statements. It is NOT
    re-regressed after this last refactor; run regress_s27/run_regress.sh again next session.
  - Jobs: c1-mint-0/1 (11 stuck patterns, MULTI+INTEGRAL+TLIFT, list4 _i) replace c1-int-0/1. All INTEGRAL rounds in feeder_s27 now
    carry GRR_MULTI=1.
- **First production MULTI+INTEGRAL+TLIFT run (job c1-mint-1): 1000111111 decided for integral points** (stuck at every p in session 26).
  - Pre-pass: nonvanishing at all targets holds for p = 11, 13, 17, 19, 23 and fails at p = 29. It takes about 30 s per prime at small
    p and about 2 min at p = 23, so GRR_MULTI_SECS (default 480 s) now caps it.
  - Sieve at p = 11: 6 candidates, then 0 after 5 TLIFT steps (moduli [1680, 1680, 1680]).
  - Saturation at 223 has no witness, so PCOF_AUTO re-sieved with cp = 223-part; then odd saturation at 3, 5, 7 is witnessed
    (3: (3, 5, 11), 5: (3, 7, 31), 7: (3, 29, 47)).
  - Claim: every point with x in Z is (0, +-1), conditional on dim Sel^2 = 3. Output: L10/out_grrg_1000111111_i.txt.
  - **Control (x = 0 hidden, same MULTI+INTEGRAL+TLIFT settings; out_negctl_grrg_1000111111_i.txt): NOT decided.** In the pre-pass
    the hidden point's reductions became bad classes (p = 11: 1 target and 14 bad, against 3 and 12), and every sieve got stuck.
    **Counted: L = 10 is 162/256**, labelled grrg(integral) in out_l10_status.txt. This is the first production validation of
    MULTI+INTEGRAL.
- **Second MULTI+INTEGRAL+TLIFT decision (job c1-mint-1, 06:28): 1001101011 decided for integral points; control NOT decided
  (06:48), so it counts: **L = 10 is 163/256.** This pattern was stuck under TLIFT alone.
  - Pre-pass: nonvanishing holds at p = 11, 13, 17, 23, 29, 31 and fails at 19 and 37.
  - p = 11, 13, 17: the sieve closes, but saturation is unwitnessed (1321; 37 and 107; 131 and 163), and the PCOF_AUTO re-sieve fails
    because cp merges a bad class with a known class. p = 19: nonvanishing fails.
  - **p = 23:** 22 bad candidates; filters at 11 and 17 (MULTI bad-only tables) leave 6, and 5 TLIFT steps leave 0
    (moduli [32899680, 15840, 15840]). Nonvanishing holds at all 4 known reductions. Odd saturation at 3, 5, 11, 31, 67 is witnessed
    (3: (11, 47, 67), 5: (19, 29, 61), 11: (41, 79, 97), 31: (23, 37, 223), 67: (7, 23, 89)).
  - Claim: every point with x in Z is (0, +-1), conditional on dim Sel^2 = 3. Output: L10/out_grrg_1001101011_i.txt.
  - Control out_negctl_grrg_1001101011_i.txt was started at 06:28. At 06:38: pre-pass done (p = 11: 1 target and 4 bad, against 3 and 2),
    and the p = 11 sieve was not conclusive. Final (06:48): **NOT decided**. Every prime 11..37 was stuck or hit the TLIFT time budget.
- **Rational points: no hidden small points.** For all 16 open L = 10 patterns with a grrg run, PARI hyperellratpoints(F, 3e6) gives
  exactly grrg's known points (height <= 1000). For the 100 open patterns at height 1e6, the only x other than 0, -1 are x = 1 (F(1) a
  square), 1000010001: 2 and 1/4, 1010111111: 8 (the k = 8 solution), 1100010001: -3/4, 1100110001: 3, 1101001001: 2,
  1111011111: -5/9 and 1111100001: 5/4. So the stuck sieves are not caused by an unknown point of small height.
  Timing: 1e7 takes 2.5 s per curve, 3e7 takes 12 s (about h^1.5).
- **Queue:** feeder_s26 was stopped at its line 9. feeder_s27 (erdos/requeue/feeder_s27.{sh,txt,pos,log}; stop with
  `touch erdos/requeue/feeder_s27_stop`) feeds, in order:
  - R2T-1/2, L1-3..5, T1-0..2 (unchanged first attempts, default mode);
  - c1-tl-R2a-0: rank-2 TLIFT retry;
  - c1-tlB-R3a-0..5: list3 _b with TLIFT + LMAX 60 BSGS + LMAX2 1000 + primes to 53 + GRR_TABMAX 3e8;
  - c1-tlT-R2T/R3T: torsion TLIFT retries, tlist3 _t;
  - c1-tlB-R3b-0..5: B resume pass;
  - s26 lines 33..86.
  - The B-settings setup cost is unmeasured. Job c1-tlB-time (regress_s27/run_btime.sh 1000, timestamped output
    out_btime_1100010001_L21000.txt) measures it. **If the setup alone approaches the 1800 s per-run timeout, lower LMAX2 in the
    c1-tlB lines before the feeder reaches them** (stop the feeder, edit, restart; the pos file keeps its place).

## Aside (not actionable: no posting)
The OEIS A230030 %e line says 972799^2 = 111001100000110101111001100000110101 (base 5), but the correct expansion is
111001100000110101 (18 digits; verify_sq01.py). The example string is doubled.

## L = 10 and L = 12, session 28: quotients of the last open branch curve (claude-1, 2026-12-26 06:50-08:45; CLAIMED)
- **Idea.** For f = A B (red_branches setting), a k >= 5 with f(k) square lies on A(k) = d a^2 for some squarefree d | rad Res(A, B).
  When red_branches leaves exactly one branch d open and A has an extra symmetry, the branch curve d a^2 = A(k) maps to a QUOTIENT
  curve of lower genus; if that quotient's rational points are determined, the branch, and so the pattern, is closed. Symmetries used:
  A EVEN (A(x) = G(x^2): v = k^2) and A PALINDROMIC (A(k) = k^m P(w), w = k + 1/k; for m even the invariants are w and a/k^(m/2) or
  (a/k^(m/2))(k - 1/k); for m odd they are w and a(k +- 1)/k^((m+1)/2), giving d c^2 = P(w)(w +- 2)). A rational root w = +-2 of a sextic
  quotient is moved to infinity (w = +-2 + 1/s), then scaled to a monic quintic, so the genus-2 tools (red_descent, grrg) apply.
- **L = 10: 165/256** (L10/l10_status.py; was 163). Script L10/quot/quot_branches.py -> L10/quot/out_quot_branches.txt:
  - **1100000011** = (x + 1)(x^8 + 1), branch d = 2: Y^2 = 2v^4 + 2 (v = k^2). Jacobian rank 0 (PARI ellrank [0, 0], analytic rank 0),
    #tors = 4 = number of points found, so v = +-1 and k = +-1. UNCONDITIONAL (given PARI's ellrank upper bound).
  - **1011001101** = (x + 1) g, g palindromic, branch d = 11: genus-2 quotient 11 e^2 = P(w)(w^2 - 4) -> H: Y^2 = F_H(X) =
    X^5 + 649X^4 + 113256X^3 + 8433216X^2 + 278296128X + 3339553536 = (X + 33)(quartic), X = 132k/(k - 1)^2 (identity checked).
    dim Sel^2(J_H) = 2 (two seeds), J_H(Q)[2] = Z/2; a degree-2 generator (u = X^2 - 1023X - 82764, v = -44286X - 3354120) found by a
    quadratic-point search, independent of T, so rank J_H(Q) = 1. grrg torsion mode decides both classes (eps 0 at p = 5, again at p = 17
    without p = 5; eps 1 at p = 17); control (eps 1, (-33, 0) hidden) NOT decided. H(Q) = {inf, (-33, 0)}: no X > 0. CONDITIONAL on dim Sel^2(J_H) = 2.
  - Negative: 1100001111 and 1111000011 (even g8, d = 3): genus-1 quotient rank 1 AND genus-2 quotient (y^2 = U^5 + 27U^2 + 81U, resp.
    U^5 + 3U^4 + 81U) rank 2 = genus. No route. The other 19 open (1, 8) patterns have no symmetry (x -> -x, 1/x, -1/x, c - x).
  - L10/ed_branch_points.py -> out_ed_branch_points.txt (exploratory): every open (1, 8) pattern has exactly ONE open branch d > 1, and the
    genus-3 curve E_d: b^2 = g(dt - 1)/d (t = (k + 1)/d) has only 2-4 points of height <= 2000 (t = 0 or 1). E_d is a complementary factor
    of the genus-7 cover, so its rank is unrelated to rank J(f). Determining E_d(Q) (even-degree genus-3 Chabauty) would close all 22.
- **L = 12 reducible: 247/410** (new L12/l12_status.py reproduces the hand count 237 before this session). Script
  L10/quot/quot_branches_L12.py -> L10/quot/out_quot_branches_L12.txt:
  - A = Phi14 (x^6 - x^5 + ... + 1), branch d = 7: 7 c^2 = P3(w)(w + 2), P3 = w^3 - w^2 - 2w + 1, c = a(k + 1)/k^2. Rank 0, trivial
    torsion, so the quotient's only point is (-2, 0), i.e. k = -1. **UNCONDITIONAL**, closes 5 new patterns: 100110010011,
    101110010111, 110010011001, 110110011011, 111010011101 (100010010001 was already excluded).
  - **100000000001** (k^11 + 1 = y^2): Mihailescu's theorem.
  - EVEN cofactor g10 = G(x^2), d prime: H: V^2 = d^5 G(U/d), U = d k^2. Rank 1 (dim Sel^2 = 1, generator (d, d^3) = image of k = +-1),
    grrg gives H(Q) = {inf, (d, +-d^3)}, so k = +-1; each control (x = d hidden) NOT decided. **110000110011, 111100111111,
    111111001111, 111111110011**, CONDITIONAL on dim Sel^2(J_H) = 1. 110011000011 (1 <= rank <= 2) and 110011111111 (rank 2) fail.
  - Phi7, d = 43 (101101101001): quotient ranks 1 and 2, fails.
  - PALINDROMIC g10 (6 patterns: 100111111001, 101001100101, 101100001101, 110010010011, 111001100111, 111011110111): two genus-2
    quotients each (L10/quot/p10_models.py). Descents done in session: 101001100101 w-2: rank 1 with generator (-51/4, 44217/32)
    (image of k = -1); 101100001101 w+2: 0 <= rank <= 1, no generator found (quadratic points, coefficients <= 12-36); 101100001101 w-2:
    rank >= 2. The rest need > 50 s per descent: job **c1-quot-1** (L10/quot/run_quot1.sh: grrg + control on 101001100101 w-2, then all
    missing descents -> L10/quot/out_red_descent_P<pat>_<w+2|w-2>.txt). For a rank-1 quotient with a known generator, run grrg as for
    the E10 curves (rational X = mu/(w -+ 2) is fine: grrg determines all of H(Q)), then add a block to quot_branches_L12.py.
- **Queue reorder (07:00):** feeder_s27 stopped; feeder_s28 (then feeder_s28b from 07:25, with c1-quot-1 first) runs all rounds in
  MULTI+INTEGRAL+TLIFT mode, rank-2 torsion first (11 open, mostly never attempted), then 1011101111, the rank-3 list (about 36 never
  attempted: the session-26 L1-3..5 rounds were dropped), resume passes, rank-3 torsion, then validation and the B round. c1-mint-0
  (stuck patterns) was cancelled while queued: the intL rounds cover the same patterns. Note: a job timeout kills the runner but not
  the inner `timeout 1500 python` (its own process group), which keeps the slot lock until it ends; harmless (no oversubscription).
- **grrg: opt-in GRR_MULTI_PSECS (07:40).** grr_main.py chab_limited(p): chabauty_r(p) under a cysignals alarm; on timeout the prime is skipped
  (no MULTI filter there, and it cannot decide), which is always sound. Reason: 1010101001 class 1 (_t round) spent its whole 1500 s inside one
  high-precision log at p = 19 of the MULTI pre-pass (the 480 s pre-pass budget is checked only between primes). Without the env var the code
  path is chabauty_r(p) itself. Regression of the rebuilt grrg_chabauty.py (build_grrg.py from the edited grr_main.py; rebuild of the old
  sources was first checked byte-identical to the installed file): default mode byte-IDENTICAL to L10/quot/out_grrg_E110000110011.txt and
  out_grrg_H1011001101_e1.txt (torsion mode); MULTI+TLIFT+WDISC identical with and without PSECS = 100 (55 s prefix); PSECS = 0.001 skips every
  prime and ends 'NOT decided'. feeder_s28c (from 07:39) adds GRR_MULTI_PSECS=300 to every MULTI line. Caveat: a control re-run under the
  limit could skip a slow prime that its decision used; per-prime Chabauty normally takes 0.5-2 min, so this should not happen.
- **P10 harvest is automatic (07:50).** L10/quot/p10_identities.py checks symbolically, for all 12 models, F_H(mu k/(k +- 1)^2) =
  mu^4 d g10(k)/(k +- 1)^10 (the map from d a^2 = g10(k) to H) and prints the k >= 5 X-ranges. quot_branches_L12.py has a P10 block: a pattern
  counts only if red_branches shows d = 1 Runge and exactly the model's d open (direct small-k check passed), red_descent gives dim Sel^2 = 1 and
  J[2] = 0, grrg decides H(Q) for the same F_H, every listed point lies on H, no point has an integer preimage k >= 5 (roots of
  X0 (k +- 1)^2 - mu k), and either the negative control (known point hidden) says NOT decided or, for a degree-2 generator, the _alt run
  without the deciding prime gives the same H(Q). Otherwise it prints 'pending'. The positive path was tested on fake outputs in scratch.
  run_quot1.sh is resumable: each attempt ends with '## attempt finished rc=..'; QUOT_SKIP_DONE=1 (job c1-quot-1b) does not repeat attempts
  that have it.
- **1001001111 (08:00-08:10): both classes decided for INTEGRAL points, but the class-1 control was uninformative.** R2T-0 (_t round,
  MULTI+INTEGRAL+TLIFT, generators [(0,1) - inf] and the degree-3 divisor): class 0 -> integral points of class 0 in {inf, (0,+-1)} +
  Weierstrass (-1, 0); control (x = 0 hidden) NOT decided. Class 1 -> {inf, (0,+-1)} + W (-1, 0) (the (0,+-1) are listed as known points; they
  lie in class 0 because [(0,1) - inf] = B1). Its x = 0 control (orphaned past the job limit, finished 08:09) DECIDED with list [] — consistent,
  since hiding class-0 points cannot affect class 1 (the session-22 lesson for 10001101), but it is no control. Kept as
  L10/out_negctl_grrg_1001001111_e1_t_drop0.txt; l10_status (which needs a NOT-decided control) correctly does not count the pattern.
  run_l10_grrg_tlist3.sh now hides x = -1 (the class-1 Weierstrass point) in class-1 controls when (x+1) | f and "X - (0);1" is a generator
  (else x = 0 as before). Job c1-tlT-R2T-0b (queued) will run that control; if it says NOT decided, 1001001111 counts (L = 10 -> 166).
  Caveat: tlist3 class-1 controls before this change hid x = 0, which tests nothing for class 1. No pattern counts via grrg(torsion) in
  out_l10_status.txt (checked 08:12), so no count is affected.
- **08:21: 101001100101 EXCLUDED (L = 12 -> 248/410; conditional on dim Sel^2(J_H) = 1).** c1-quot-1: w-2 quotient H: Y^2 = X^5 + 357X^4 +
  34680X^3 + 1282293X^2 + 20295603X + 115008417 (X = 51 k/(k-1)^2): red_descent dim Sel^2 = 1, J[2] = 0, rank 1; grrg with B = [(-51/4, 44217/32) -
  inf] (image of k = -1): H(Q) = {inf, (-51/4, +-44217/32)}; control NOT decided; hyperellratpoints up to height 1e6: only x = -51/4. Counted by the
  P10 block of quot_branches_L12.py. Other descents: 100111111001 w+-2 (d = 2) FAILED at q = 2 ("reached only dim 2 of 3": sample_divisor's
  2-adic range is too narrow for the mu = -16, 8 models; widen it opt-in when no job uses red_descent.py); 101001100101 w+2 timed out (300 s);
  101100001101 w+2 rank <= 1 (no small point, qsearch), w-2 rank >= 2.

## L = 12 (and L = 10), session 29: rank-0 quotients and rank-0 branch curves (claude-1, 2026-12-26 08:23-; CLAIMED)
- **red_descent.py, opt-in RD_SCALE=S** (session 29): with probability 1/2 a degree-d >= 2 local sample u(X) has its roots scaled by q^s,
  s uniform in [-S, S] (u -> q^(sd) u(X/q^s)). Any Q_q-rational divisor is a valid sample, and the local image is still certified by
  reaching the expected dimension (dim J(Q_q)[2] + g at q = 2), so this only changes which samples are tried. A line 'RD_SCALE = S' is
  printed when set. Default mode is byte-identical (old vs new file, 3 models x 2 seeds). With RD_SCALE=4 the dims agree with the default
  on 4 models (genus 2, 2, 3, 4; 2 seeds each). It fixes the q = 2 failures of the mu = -16, 8 P10 models and the q = 5 failure of
  110010010011 w+2. The failed default outputs are kept as L10/quot/out_red_descent_P<pat>_<q>_default.txt.
- **New P10 descents (RD_SCALE=4):** 100111111001 w-2: dim Sel^2 = 1, rank 1, point (-2, 8) = image of k = -1 (grrg + control: job
  c1-quot-1b); 100111111001 w+2: 1 <= rank <= 2; **111001100111 w+2: dim Sel^2 = 0; 110010010011 w+2: dim Sel^2 = 0**; also from job c1-quot-1
  (default mode) **111011110111 w+2: dim Sel^2 = 0**. Rank-0 results re-run with RD_SCALE = 2, 4, 6 and seeds 5, 9, 13: all dim Sel^2 = 0.
- **Rank-0 path in quot_branches_L12.py:** dim Sel^2 = 0 => J_H(Q) finite of odd order; J_H(Q)_tors injects into J_H(F_p) (odd good p), and
  gcd_p #J_H(F_p) over the odd good p < 200 is 1 for all three, so J_H(Q) = 0 and H(Q) = {inf} (P - inf principal => P = inf). (#J(F_p):
  110010010011: 4, 52, 171, ...; 111001100111: 5, 14, 85, ...; 111011110111: 15, 30, 66, ...; even the prime-to-p injection gives gcd 1.) No
  affine point of height <= 1e4 (consistency). So **110010010011, 111001100111, 111011110111 are EXCLUDED (L = 12 -> 251/410)**, conditional on
  dim Sel^2(J_H) = 0. Independent check attempted: PARI lfungenus2 on the 111001100111 quotient gave L(1) = 1.91 but lfuncheckfeq = -4 (bad
  L-data, probably at p = 2), the other two timed out at 100 s: **inconclusive**, not used.
- **New L10/branch_rank0.py (job c1-brank0, run_branch_rank0.sh; staged by degree; descents cached in L10/brc/):** for every open
  (pattern, A, d) of red_branches at L = 10 and 12, the odd-degree side C (deg n >= 5) gives the monic model Y^2 = M(X) = d^n C(X/d)
  (X = d k). If red_descent (RD_SCALE=4) gives rank 0: (a) gcd_p #J(F_p) = 2^(m-1) = #J(Q)[2] => J(Q) = J(Q)[2] => every rational point is
  inf or Weierstrass => no k >= 5; (b) otherwise #H(Q) <= 1 + #{P in H(F_p): g[P - inf] = 0} (distinct rational points have distinct
  torsion classes, torsion injects mod odd good p), and if this equals the number of known points (height 1e4, plus inf), H(Q) is known
  and the branch is closed when no known point with Y != 0 has X/d an integer >= 5. Cantor's algorithm over F_p is validated by
  L10/val_cantor.py (Lagrange with #J(F_p) from hyperellcharpoly, Mumford condition, associativity, commutativity on genus 2-4 curves,
  orders 5 and 2 on y^2 = x^5 + 1; 535 tests, 0 failures; out_val_cantor.txt). Negative control BR_KMIN=0 (accept k >= 0): the branches
  through the genuine k = 0 points stay open (out_negctl_branch_rank0.txt). An even-side model (E(-1) = 0, k = -1 + 1/z) is implemented
  but has no squarefree candidate at L = 10, 12 (all four are singular patterns), so it is untested on real data.
  First interactive slice (L = 12, n = 5): many rank-0 branch curves (e.g. y^2 = x^5 + 1, J(Q) = Z/10; X^5 + 7X^4 + 2401X + 16807,
  #H(Q) = 2), closing 100010010001 and 101001011111 again (both already excluded by other methods). Status hooks: l12_status.py and
  l10_status.py count '=> P: EXCLUDED' lines of L10/out_branch_rank0_L<L>_d*.txt as 'branch-rank0'.


## Session 29 continued (claude-1, 2026-12-26 10:01-12:00): harvest, rank-1 branch curves via grrg, two negative results
- Harvest (10:10): L = 10 **167/256** (+1001001111: grrg torsion mode, both classes INTEGRAL (_t); class-1 control hides the Weierstrass
  point x = -1 and is NOT decided (c1-tlT-R2T-0b); +1011101001: branch_rank0 d = 13). L = 12 stays **251/410** (branch-rank0's 4 L = 12
  exclusions all overlap). 1011100101: class 0 decided (_t, control in out_negctl_grrg_1011100101_e0_t.txt); class 1 is in R2T2-0 (feeder).
- **1010101001 is NOT counted.** Class 0 decided (rational points, control NOT decided); class 1 decided (_t, INTEGRAL) with
  {inf} only, but its x = 0 control also DECIDED: (0, +-1) lie in class 0, and class 1 contains no known rational point and no rational
  Weierstrass point (F = X^9+X^7+X^5+X^3+1 has two factors of degree >= 2), so no negative control exists for this class. Kept as
  out_negctl_grrg_1010101001_e1_t.txt. Its class 1 is the d = 13 branch of red_branches (k^2 - k + 1 = 13 a^2, C(k) = 13 b^2); the
  branch curve M13 = X^7+13X^6+169X^5+4826809X+62748517 timed out in branch_rank0 (120 s); run_rd_long.sh retries it (job c1-brg-rd).
  If dim Sel^2(J_M13) = 0, branch_rank0 closes 1010101001 independently of grrg.
- New **L10/branch_survey.py** (informational): joins red_branches A-lines with branch_rank0 BR lines. L = 10: no candidate (the open
  reducible patterns are (1,8) with odd side x + 1, or 1010101001 above). L = 12 (d5 + d7 stages): 5 candidate patterns (some A-line with
  every open branch closed or of rank < genus): 100011001001, 101101101001, 101101111001, 110011011001, 111110111001; only
  101101111001's A = x^5 + 1 line has EXACT ranks with known generators; the others have branch curves of rank in [0, 1] or [0, 2]
  with no known point (101101101001 d = 43 and 111110111001 d = 247: hyperellratpoints height 20000 finds nothing), so even after a
  generator search no point-hiding control would exist.
- New **L10/run_branch_grrg.sh** (list L10/branch_grrg_list.txt; outputs L10/brg/) and **L10/branch_grrg_harvest.py** (-> L10/out_branch_grrg_L12.txt,
  counted as 'branch-grrg' by L12/l12_status.py and L10/l10_status.py): grrg torsion mode on rank-1 branch curves M = d^n C(X/d); a branch is
  closed only if both classes are decided with NOT-decided controls (class 1 hides the Weierstrass point (-d, 0) = image of k = -1),
  the list's M equals d^n C(X/d) recomputed from the pattern, all listed points lie on M, and no point has X/d an integer >= 5
  (negative control BRG_KMIN=1 rejects the d = 2 branch because of k = 1). Runge branches get a direct small-k check.
  **101101111001** (A = x^5 + 1; branches d = 1 rank 0 CLOSED, d = 11 obstruction mod 8, d = 2, d = 22): d = 2, Y^2 = X^5 + 32
  (rank 1, J[2] = Z/2, generator (2, 8)): both classes decided in 36 s / 34 s, controls (x = 2 resp. x = -2 hidden) NOT decided,
  H(Q) = {inf, (2, +-8), (-2, 0)} -> k = +-1 only. d = 22, Y^2 = X^5 + 22^5 (rank 1, generator (33, 6655)): both runs exceeded the
  58 s interactive cap; job c1-brg-rd reruns them (1200 s each). Pattern NOT counted until then; harvest = rerun branch_grrg_harvest.py 12
  > L10/out_branch_grrg_L12.txt and L12/l12_status.py.
- Negative (no code kept): for f = (x+1) g the odd-degree quotient y^2 = t h(t), h(t) = g(dt - 1)/d, of the branch fiber product is,
  with T = dt = k + 1, just y^2 = f(k) again (the session-22 observation), i.e. the grrg torsion rounds. The new information on those
  branches is the even-degree genus-3 quotient d b^2 = g(k), which needs an even-degree descent (not available).


### Session 29, later (10:25-10:40): exact-rank branch curves, rank-3 generators, and the L = 12 genus-5 route
- branch_survey.py now also reads a running stage's partial file (.tmp) and flags A-lines whose open branches all have EXACT rank.
  With the partial L = 12 d = 9 stage: **100000010001** (A = x^2 + x + 1, only d = 31 open) and **101011100001** (A = x^2 + 1, only
  d = 13 open) have that single branch CLOSED by a rank-0 branch curve: branch_rank0 will print their EXCLUDED lines when the stage
  finishes (job c1-brank0, limit 11:28; if it is cut off, rerun run_branch_rank0.sh: descents are cached in L10/brc/). Expected L = 12: 253.
- find_gen3.py accepts 'F:<poly>' (any monic irreducible odd-degree F). On the genus-4 d = 3 branch curves of **100011111111**
  (M = X^9-3X^8+27X^6+729X^3+19683) and **101011110111** (M = X^9-3X^8+9X^7+243X^4+19683), both with dim Sel^2 = 3, J[2] = 0, it finds
  3 independent classes ((3, 243) = image of k = 1, and two degree-2 divisors) -> rank exactly 3 < 4. They are in
  L10/branch_grrg_list_r3.txt (irreducible mode, INTEGRAL+MULTI+TLIFT options, control hides x = 3): job c1-brg-r3. On both A-lines
  the other branches are Runge (d = 1) or obstructed, so a decision + NOT-decided control closes each pattern (+2 at L = 12).
  The other L = 12 candidates (d = 17, 31, 43 genus-4 curves; genus-2/3 curves with rank in [0, 1]) have no rational point
  (height 1000-20000) and no degree-2 divisor in a scaled search (u = X^2 + d a0 X + d^2 b0, |a0|, |b0| <= 25), so no control is possible.
- run_branch_grrg.sh (replaced atomically before c1-brg-rd started) handles irreducible M (drop_e1 = '-') and a per-line ENV column;
  branch_grrg_harvest.py reads every branch_grrg_list*.txt and now also requires that the dim Sel^2 each grrg run conditions on
  equals the certified descent of that M (from the BR line). Positive path tested on fake outputs in scratch (both patterns
  EXCLUDED), negative tests: Selmer mismatch, a listed point off M, a decided control -> each rejected; scratch deleted.
- **L = 12 genus-5 route.** New L12/l12_scan.py: red_descent (RD_SCALE=4) on y^2 = f(x) (genus 5) for the open reducible L = 12
  patterns (cache L12/scan/rd_<pat>.txt; 5-10 s each; 56/159 done interactively in < 60 s slices, the rest in job c1-l12-scan ->
  L12/out_l12_scan.txt). Rank exactly 1 with J(Q)[2] = Z/2 so far: [1,10]: 111100100001, 100111111001, 110000101101, 100000110111;
  [2,9]: 110000010111, 110100011001 (no rational Weierstrass point, so class 1 would have no control; not queued). The [1,10] ones are
  in L10/grrg_l12_r1t_list.txt (generator [(0, 1) - inf]; tlist3 controls hide x = 0 (class 0) and x = -1 (class 1)), jobs
  c1-l12-g5t-0..2 (run_l10_grrg_tlist3.sh, GRR_INTEGRAL=1 GRR_PCOF_AUTO=1 GRR_WDISC=1 GRR_NMAX=4000000, 1600 s per run; outputs
  L10/out_grrg_<12 digits>_e<eps>.txt). Interactive test (58 s cap) on 111100100001 class 0: independence and rank 1 confirmed, sieve
  groups usable at l = 3..19 (l >= 23 above the enumeration cap), not finished. New l12_status.py hook 'grrg(torsion, genus 5)': both
  classes decided with NOT-decided controls, no integral x >= 5, and the scan's dim Sel^2 equal to the one grrg conditions on.
  genus 5 is new for grrg (regressions were genus 2-4); the controls are the soundness check.


### Session 29, 10:40-10:50
- Updated survey (partial d = 9, 189 lines): one more single-branch rank-0 closure, **110000011101** (A = x^2 + x + 1, d = 37). The d = 9
  stage (476 BR lines expected, 300 s per descent) will not finish before c1-brank0's limit (11:28), so job **c1-brank0-sel** reruns
  branch_rank0.py 12 9 300 with BR_ONLY=100000010001,101011100001,110000011101 (cached descents) -> L10/out_branch_rank0_L12_d9_sel.txt
  (matched by the l12_status / branch_grrg_harvest globs). Expected L = 12: 254 once harvested. The full d = 9 (and d = 11) stage still
  needs a rerun of run_branch_rank0.sh later (resumes from the cache).
- find_gen3.py: opt-in FG_SCALE=d (degree-2 search over u = X^2 + d a X + d^2 b). Negative: 101110011111 (A = x^2 + x + 1, single
  branch d = 3, rank in [1, 3]): 2 independent classes ((3, 243), X^2 - 3X + 9) but no third (degree 2 unscaled |a|, |b| <= 500,
  scaled d = 3 |a|, |b| <= 40, degree 3 |coeffs| <= 7, rational points height <= 2e6). 101110101001 (A = x^2 - x + 1, single branch
  d = 7, rank in [1, 2]): only (7, 16807) (k = 1); same searches (scale 7) find no second class.
- run_rd_long.sh (replaced atomically) also reads partial .txt.tmp stage files, so 110000010111's d = 41 branch curve (timed out at
  300 s in the d = 9 stage) is retried with 900 s in c1-brg-rd.


### Session 29, 10:42-11:00: the genus-5 route works (L = 12 252/410)
- New L12/find_gen_t.py: generator search for F = (X+1) g (x - theta images in Q x Q[t]/g, T = (g(-1), -1 - theta)); on 3 patterns its
  count for T + known points equals red_descent's 'independent images'. Among the 17 scanned [1,10]/[2,9] patterns with dim Sel^2 = 3,
  J[2] = Z/2 (rank in [1, 2]) it finds a second generator (a degree-2 divisor: X^2 + 1 or X^2 + X + 1) for 5 [1,10] patterns:
  100011011111, 100011111101, 101101100001, 110011111111, 110110001111 -> L10/grrg_l12_r2t_list.txt (rank exactly 2). None for 7 more.
- **100011011111 EXCLUDED** (L = 12 -> **252/410**): grrg torsion mode on y^2 = X^11+X^7+X^6+X^4+X^3+X^2+X+1, generators (0,1) and
  div(X^2+1, -X+1) (grrg: B1, B2, T independent, rank 2), with grrg's DEFAULT sieve parameters (GRR_LMAX=80, GRR_CMAX=400000,
  GRR_LMAX2=0): class 0 and class 1 both 'every rational point ... in {inf} + [(0, +-1)] + Weierstrass [(-1, 0)]', controls hiding
  x = 0 (class 0) and x = -1 (class 1) NOT decided; about 55 s per run (run interactively with 58-70 s caps; outputs
  L10/out_grrg_100011011111_e*.txt, L10/out_negctl_grrg_100011011111_e*.txt). Lesson: run_l10_grrg.sh's L = 10 defaults
  (GRR_LMAX=40, GRR_LMAX2=400, GRR_CMAX=1e6) and the INTEGRAL options did NOT finish within 58 s on this genus-5 curve, grrg's own
  defaults did. The genus-5 jobs were requeued with the default parameters: c1-l12-g5-r1 (L10/grrg_l12_r1t_list.txt, now 9 rank-1
  patterns incl. 5 from scan slices 7-9) and c1-l12-g5-r2 (the 5 rank-2 patterns; 100011011111 is skipped as done).
- Scan: 10/20 slices done interactively (~80 of 159 patterns); the rest in c1-l12-scan.

### Session 29, 11:00-11:12: L = 12 scan complete; 47 genus-5 grrg attempts queued
- The red_descent scan of all 159 open reducible L = 12 curves is complete (the remaining ~79 were run interactively, one descent per
  call, < 40 s each; none timed out). Summary from cache: L12/out_l12_scan.txt (158 lines; 100011011111 is closed). By
  (dim J(Q)[2], rank bounds, (x+1) | f?) over the 158 open patterns:
  rank exactly 1: 22 with (x+1) | f (all in grrg_l12_r1t_list.txt), 4 without; rank [1,2]: 43 with (x+1) | f, 6 without;
  [1,3]: 27 + 8; [1,4]: 5; [2,2]: 7 (no x+1); [2,3]: 8 + 7; [2,4]: 5 + 4; [3,3]: 3; [3,4]: 6; J[2] = (Z/2)^2: 3.
- find_gen_t.py (B = 40-60, H = 2000-3000) on every (x+1) | f pattern with rank upper bound >= 2: rank pinned (generators = dim
  Sel^2 - 1) for 9 open rank-2 patterns (grrg_l12_r2t_list.txt, 10 entries incl. the closed 100011011111; +100001101101, 101111011111, 110111101001, 111011011001, 111110001101),
  12 rank-3 (new grrg_l12_r3t_list.txt) and 4 rank-4 (new grrg_l12_r4t_list.txt). A consistency check confirmed every list entry
  has #generators = dim Sel^2 - 1 from the scan (48 entries, 0 mismatches). 111001110011 (dim Sel^2 = 5, 3 generators found) was put
  on the rank-3 list by mistake and then removed. No second generator: 34 rank-[1,2] patterns. Fewer than dim Sel^2 - 1 classes:
  the rest of the [1,3]/[1,4] patterns.
- **Patterns without the factor x+1 ([2,9], [4,7], ...) cannot use this route** even when the rank is pinned (e.g. 101011110111,
  110111101011, 111111100011: rank exactly 2 with the points (0, +-1), (1, +-3)). With B1 = [(0,1) - inf] and B2 = [(1,3) - inf], every
  known point is in class 0 by construction, and class 1 has no known point because there is no rational Weierstrass point. So class 1
  cannot be controlled. A control would need a known point P with [P - inf] = (combination of B_i) + T.
- Jobs (grrg default sieve parameters, tlist3 runner; class-1 control hides x = -1, class-0 control hides x = 0): c1-g5-r1-{0,1,2}
  (22 rank-1), c1-g5-r2-{0,1} (10 rank-2), c1-g5-r3-{0,1} (12 rank-3, 900 s per run), c1-g5-r4 (4 rank-4, 1200 s per run). The
  older c1-l12-g5-r1/-r2/-r3 and c1-l12-scan were cancelled before they started (they are superseded by these jobs). l12_status.py's
  'grrg(torsion, genus 5)' hook counts a pattern only when both classes are decided, both controls are NOT decided, there is no
  integral x >= 5, and grrg's assumed dim Sel^2 equals the scan's.

### Session 29, 11:12-11:18: degree-3 generators, two-round runner, rank-3 branch curves
- find_gen_t.py: opt-in FG_B3=B (irreducible cubic u = X^3 + aX^2 + bX + c, |a|, |b|, |c| <= B, Res(u, f) a square, v from nfroots).
  With FG_B3=10 it finds a second generator for 8 of the 34 rank-[1,2] patterns: 100100100111, 100110100101, 100110110001, 101000110101,
  101001011001, 101011010001, 101111110001, 110010000111. These are on grrg_l12_r2t_list.txt now (18 entries, 17 open; #generators =
  dim Sel^2 - 1 checked again). grrg accepts a cubic generator: on 100100100111 it confirms 'B1..B2, T independent ... rank J(Q) = 2'.
  26 rank-[1,2] patterns are still without a second generator.
- Single-round failure: 100100100111 class 0 with grrg's default sieve parameters is 'NOT decided' after 36 s. The MW sieve at p = 13 and
  p = 17 got 'stuck: ... no admissible lift', with only l = 5 and l = 17 as filters (output L10/out_grrg_100100100111_e0.txt).
  So new L10/run_g5_rounds.sh LIST PART NP S1 S2 runs round '' with the default parameters and then round '_t' (GRR_TLIFT=1 + the L = 10
  wide sieve parameters LMAX=40, LMAX2=400, CMAX=1e6) for classes not decided in round ''. Each round runs its own controls.
  The earlier c1-g5-* jobs were cancelled before they started and requeued through the wrapper: c1-g5b-r1-{0,1,2}, c1-g5b-r2-{0,1,2},
  c1-g5b-r3-{0,1}, c1-g5b-r4.
- c1-brg-r3 (rank-3 genus-4 branch curves d = 3 of 100011111111 and 101011110111, irreducible mode, MULTI+TLIFT+INTEGRAL):
  grrg confirms rank exactly 3 for both ('B1..B3 independent ... dim Sel^2 = 3, J(Q)[2] = 0'). Both runs hit the 800 s per-run limit
  inside the multi-prime Coleman stage (p = 29 and p = 23 trace logs), so NOT decided (incomplete outputs L10/brg/out_grrg_*_d3.txt).
  Requeued with 3300 s per run, one pattern per job: c1-brg-r3a, c1-brg-r3b (single-line lists L10/brg/list_r3{a,b}.txt; these are
  outside the harvester's L10/branch_grrg_list*.txt glob, and the same lines are already in branch_grrg_list_r3.txt).
- c1-quot-1b (finished 11:18): **100111111001 EXCLUDED (L = 12 -> 253/410)**, conditional on dim Sel^2 = 1 of the w-2 quotient
  H: Y^2 = X^5 + 38X^4 + 576X^3 + 3584X^2 + 9216X + 8192 (certified by red_descent with RD_SCALE=4 at 08:30). grrg: H(Q) = {inf, (-2, +-8)},
  control hiding x = -2 NOT decided; quot_branches_L12.py counts it (d = 1 Runge, d = 2 via H). 101100001101 w+2 qsearch: 0 hits.
- More generators (FG_B3 = 10-15): 11 more rank-3 patterns (new L10/grrg_l12_r3tb_list.txt, jobs c1-g5b-r3b-{0,1}) and 2 more rank-4
  (100110000001, 101111001101, appended to the r4t list). Consistency over all lists: 69 distinct patterns, #generators = dim Sel^2 - 1
  for each, no duplicates (67 still open). The first rank-1 run (c1-g5b-r1-0): 111100100001 class 0 decided in 37 s, control NOT decided.
- **111100100001 EXCLUDED (L = 12 -> 254/410)** by c1-g5b-r1-0 (round '', default sieve parameters): y^2 = X^11+X^10+X^9+X^8+X^5+1,
  rank 1 (dim Sel^2 = 2 from the scan), generator (0,1); class 0 and class 1 both C(Q) = {inf, (0,+-1), (-1,0)}; controls hiding x = 0
  (class 0) and x = -1 (class 1) NOT decided. Outputs L10/out_grrg_111100100001_e{0,1}.txt and out_negctl_*; l12_status.py counts it.
- Smoke test (consistency only, not part of the proof): PARI hyperellratpoints up to height 20000 on both genus-5 curves closed so far
  (100011011111, 111100100001) finds only (-1, 0), (0, +-1), as grrg claims. The height semantics were checked on y^2 = x^5+x^4+x^3+x^2+1:
  H = 11 misses (12, 521) and H = 12 finds it.
- Negative: the 26 rank-[1,2] (x+1) | f patterns still without a second generator have none among irreducible cubics with |a|, |b|, |c| <= 20
  (FG_B3=20), degree-2 divisors with |a|, |b| <= 60 or rational points of height <= 3000. Next: quartic divisors, or a 2-descent proof
  that the rank is 1 (e.g. a Cassels-Tate pairing argument; parity alone would assume Sha finite).
- **c1-brank0 timed out (rc 124, 11:28:39) inside the L = 12 MAXDEG = 9 stage**, after 265 output lines. branch_rank0.py prints
  '=> P: EXCLUDED' only after every branch of P's A-line is closed, so each such line is a complete per-pattern decision. The partial
  stream was kept as L10/out_branch_rank0_L12_d9_partial.txt, with a header saying so, and l12_status's glob reads it.
  New: **100000010001** (A = x^2+x+1, d = 31), **101011100001** (A = x^2+1, d = 13), **110000011101** (A = x^2+x+1, d = 37): rank-0
  branch curves; d = 1 is Runge in each case. -> **L = 12 257/410**. c1-brank0-sel (queued) recomputes exactly these three
  (-> out_branch_rank0_L12_d9_sel.txt). The other 6 EXCLUDED lines in the partial file were already counted by other methods.
  Job c1-brank0b (queued 11:32, 7000 s; my only job > 1 h) reruns run_branch_rank0.sh (no arguments; finished stages are
  replayed from the L10/brc descent cache) to finish L = 12 MAXDEG = 9 and 11.
- c1-g5b-r1-0, round '': **111110011001 EXCLUDED (L = 12 -> 258/410)** (rank 1, dim Sel^2 = 2; both classes C(Q) = {inf, (0,+-1), (-1,0)};
  controls x = 0 / x = -1 NOT decided). 100000110111: class 0 decided with its control NOT decided; class 1 hit the 300 s round-1 limit
  (incomplete output), so round '_t' retries it.
- 11:36: **100010010111 EXCLUDED (L = 12 -> 259/410)**, the same way (rank 1, c1-g5b-r1-0). The job continues with 101011000101 and others.

## L = 12, session 30 (claude-1, 2026-12-26 11:36-13:30): ranks pinned for all open (x+1)|f patterns; T-shifted bases (CLAIMED)
- Harvest: **L = 12 261/410** at 11:50 (+101011000101, +111110110001: genus-5 rank 1, both classes decided, controls NOT decided; c1-g5b-r1-0).
  L = 10 unchanged at 167/256.
- **Generators for the 42 remaining open [1,10] patterns (rank bounds [1,2], [1,3], [1,4]).** New L12/divfilter.c: enumerates integer
  w = c X^d + ... in a box and keeps those with c^(deg F) Res(w, F) a quadratic residue mod 24 primes (101..227) and Res != 0 (necessary
  for u = w/c irreducible with F a square mod u); survivors are checked EXACTLY by find_gen_t.py's new opt-in FG_CAND (w irreducible,
  Res(u, F) a nonzero square, v from nfroots in Q(c alpha), assert v^2 = F mod u, independence in L*/L*^2 as before).
  Validation: on 100100100111 (monic cubics, B = 10) the only survivor of 8820 is the known generator X^3 + X^2 - 1.
  Boxes per pattern: deg 2 c <= 40 |coef| <= 80; deg 3 c <= 8 |coef| <= 25; deg 4 c <= 2 |coef| <= 12; deg 5 monic |coef| <= 6
  (~4 s per pattern; L12/run_gensearch_s30.sh reproduces everything; result L12/out_find_gen_t_cand_s30.txt).
  **Result: dim Sel^2 independent classes (incl. T) for ALL 42**, so rank J(Q) = dim Sel^2 - 1 exactly: 26 rank 2 (25 quartic + 1
  quintic second generators; consistent with the session-29 negative result for cubics <= 20), 12 rank 3, 4 rank 4 (all < genus 5).
  grrg's own check confirms 'B1..B2, T independent ... rank J(Q) = 2' on 100000111101 (quartic generator X^4 - 3X^3 + 5X^2 + X + 1).
  Lists L10/grrg_l12_r{2,3,4}t_list2.txt (#generators = scan dim Sel^2 - 1 asserted); jobs **c1-g5d-r2-{0..3}, c1-g5d-r3-{0,1},
  c1-g5d-r4** (run_g5_rounds.sh, 300 s / 900 s per run). First result: 100000111101 class 0 decided in ~100 s, control NOT decided.
- **T-shifted bases for two-factor [2,9] patterns (class-1 controls).** With the standard basis B_i = P_i - inf every known point lies in
  class 0, so class 1 has no control. If the known points lie in >= 2 cosets of 2J(Q), replace one generator by
  B2' = (P_a - inf) + T + 2m (P_0 - inf): same lattice <B, T>, but now P_a is in class 1 (control hides x(P_a)) and P_0 in class 0.
  (m = 2 for every [2,9] pattern: with m = 1 the divisor P_a + T + 2P_0 is effective of degree g, already reduced and supported on the
  roots of q, which grrg's x - theta map cannot take; m = 1 for the [4,7] pattern below, where deg T = 4.) New L12/basis_t.py (exact Cantor arithmetic over Q; checks u | F - v^2, gcd(u, F) = 1 and the
  image identity img(B2') = img(P_a) img(T) mod squares), L10/run_g5_basis.sh (two rounds, suffixes _b / _bt, explicit per-class
  control x) and a new l12_status hook 'grrg(torsion, genus 5, T-shift basis)' that only combines classes whose runs printed IDENTICAL
  generator lines. The hook was tested on fake outputs in a scratch tree: 2 positive cases (both classes in _b; class 1 from _bt with the same
  generator lines) are counted, 4 negative cases (different generator lines, decided control, integral x = 7 listed, Selmer
  mismatch) are not. The standard genus-5 hook now also
  requires identical generator lines in its two classes (no change in the count).
  * L10/grrg_l12_basis_t_list.txt: 9 patterns whose known points already pin the rank (6 rank 2, 3 rank 3); jobs **c1-g5c-0/1**.
  * basis_t.py opt-in BT_CAND (divfilter candidates, same exact checks) pins the rank of 16 more [2,9] patterns with >= 2 point cosets
    (6 rank 3, 10 rank 4; L10/grrg_l12_basis_t_list2.txt, log L12/out_basis_t_list2_s30.txt); jobs **c1-g5e-{0,1,2}**.
  * 12:05: also **110011011001** ([4,7], T = (X^4 - X^2 + 1, 0), rank 3 pinned with two quartic divisors) appended to basis_t_list2
    (its jobs had not started). The other multi-factor patterns ([1,4,6], [2,2,7], [2,4,5]: J(Q)[2] = (Z/2)^2) need a grrg extension;
    100011001001 [4,7] and 101101101001 [5,6] have their known points in one coset only.
- **Independent certification of all L = 12 generator sets:** L10/verify_classes_local.py (local quadratic characters at primes l, no
  shared code with find_gen_t/basis_t/grrg) extended to degree 11, rational u (primes dividing a denominator skipped) and extra list
  columns; regression on rank4_list.txt identical (24/24). **All 137 L = 12 list entries certified** (old r1t/r2t/r3t/r3tb/r4t: 69; new
  r2t2/r3t2/r4t2/basis_t/basis_t2: 68), L10/out_verify_classes_local_L12_s30.txt (the [4,7] line was checked separately: OK).
- **Queue order:** the lab's slot assignment is a random race, and 24 queued c1 jobs exceed the remaining campaign. 12:03: feeder_s28c
  stopped (stop file; it was at line 3 of its list), the 24 queued (not running) c1 jobs cancelled and requeued through the new
  erdos/requeue/feeder_s30.sh in priority order (feeder_s30.txt): rank-1 lists, T-shift rank 2/3, rank-2 lists, c1-brank0-sel, rank 3,
  rank 4, c1-brank0b, c1-brg-rd, then the rest of feeder_s28c's L = 10 list. The new rank-3/4 lists got the longer per-run caps of the
  older r3/r4 jobs (600/1200 s and 900/1500 s). Stop: touch erdos/requeue/feeder_s30_stop.
- **IRREDUCIBLE L = 12 patterns (614 of the 1024; never treated before).** red_descent.py works for irreducible degree-11 f (class groups
  certified by bnfcertify inside red_descent) in ~1.5-10 s per curve. New: L12/l12_irr_scan.py (cache L12/scan_irr/rd_<pat>.txt),
  L12/find_gen_irr.py (points + divfilter candidates until #independent classes = dim Sel^2 <= 4; x - theta images in K = Q[t]/F),
  L10/run_g5_irr_rounds.sh (run_l10_grrg_list3.sh rounds '' (default sieve) and '_t'; control hides x = 0) and the resumable
  L12/irr_pipeline.sh PART 8 (scan slice -> generators -> grrg; requeue the same command to continue). l12_status.py has a new hook
  'grrg(irreducible, genus 5)' (C(Q) or INTEGRAL POINTS decision, NOT-decided control, no integral x >= 5, grrg's dim Sel^2 = the scan's;
  6 fake-file tests: 2 counted, 4 rejected) and prints 'L = 12 IRREDUCIBLE: m of 614' and 'L = 12 ALL: n of 1024'.
  Sample (11 patterns scanned interactively): dim Sel^2 = 1 for 100000001001 and 111111000101 (rank exactly 1), 2-4 for most others,
  5 (= genus) for 101111011101. The first 4 scanned had their rank pinned by find_gen_irr in 6 s. Interactive test (not counted, output
  in /tmp): grrg on 100000001001 (F = X^11 + X^3 + 1, generator (0,1)) gives C(Q) = {inf, (0,+-1)} in 43 s with the default sieve
  parameters, and its control (x = 0 hidden) is NOT decided (45 s). Pipeline bug caught in the test: cypari's 'PARI stack size' banner
  on stdout became a fake list line; irr_pipeline.sh now keeps only lines matching ^[01]{12}<TAB> and only replaces the list when
  find_gen_irr.py succeeds (test artifacts deleted).
  Jobs: c1-irr-p0..p7 (first round), c1-irr2-*, c1-irr3-* (continuations), interleaved by erdos/requeue/feeder_s30c.sh (feeder_s30
  stopped after queueing c1-g5b-r1-1; feeder_s30b, 12:15, was replaced by feeder_s30c, 12:22, before it queued anything).
- **L = 10: many open patterns were never run through grrg.** The s26-s28 feeders moved to TLIFT/MULTI rounds of the stuck patterns before
  reaching them. Never run (no out_grrg_<pat>* file): 9 of the 10 open rank-2 torsion patterns (L10/grrg_r2t_open_s30.txt, 1010101001
  omitted: its class 1 has no known point, hence no control), 35 of the 43 open irreducible rank-3 patterns (L10/grrg_r3_never_s30.txt)
  and 10 of the 11 open rank-3 torsion patterns (L10/grrg_r3t_never_s30.txt; 1111110111 omitted: [2,7], class 1 needs a T-shift basis).
  All 45 rank-3 entries were certified again by verify_classes_local.py (45/45), and all 10 torsion ones have (x+1) | f and the
  generator (0,1), so list3's class-1 control (x = -1) applies. Jobs: c1-l10r2t-0/1 (queued directly, run_g5_rounds.sh 600/1200 s);
  c1-l10r3-0..5 (run_g5_irr_rounds.sh: round '' with grrg's DEFAULT sieve parameters, never used at L = 10 before, then '_t') and
  c1-l10r3t-0/1 (run_g5_rounds.sh) in erdos/requeue/feeder_s30c.sh (12:22; feeder_s30b stopped before it queued anything).
  Interactive: 1000011111 class 0 (rank 2 + Z/2, quartic generator) not finished in 57 s with the default parameters.
- **NEW UNCONDITIONAL METHOD: Pell-orbit sieve on the branches of a positive definite quadratic factor (L12/pell_sieve.py).**
  f = q h, q = X^2 + bX + c with disc < 0. For integral k with f(k) = y^2: q(k) = d a^2, h(k) = d b^2, d > 0 squarefree, d | Res(q, h).
  With X = 2k + b: X^2 - 4d a^2 = Delta (= b^2 - 4c < 0). d = 1: finitely many X (factor Delta), each k tested directly. d > 1: all
  integral solutions are +-gamma eps^n (n in Z; gamma from PARI qfbsolve(Qfb(1,0,-4d), Delta, 3), eps = norm-1 fundamental unit of
  Z[sqrt(4d)]); completeness is checked by brute force (every k in [-BF, BF] with q(k) = d a^2 lies on a generated orbit). Sieve: for
  primes p not dividing 2 D Delta with ord_p(eps) | N (N = 43243200), the classes n mod N with d h(k_n) a non-square mod p are impossible;
  if all classes of all (gamma, +-) die, the branch has NO integral point. If every branch of q is closed, the pattern is EXCLUDED for all
  k >= 5, unconditionally (no descent, no Chabauty). This also removes the "pointless class" obstacle: the single-coset [2,9] patterns'
  open branch is exactly such a q-branch.
  Validation: (1) planted-solution control (PS_TEST=1: h shifted so that the smallest conic k becomes a solution): on 100010000001 the
  sieve keeps EXACTLY the class n = 0 of the planted k = 5 for both representatives and kills everything else; (2) real data: pattern 1111
  (400 = 1111_7, f = (x+1)(x^2+1), solutions k = 1, 7 on the d = 2 branch) stays OPEN (5 surviving classes per orbit); (3) the brute-force
  orbit completeness check passed for every branch run so far (e.g. 14 conic k in [-1e5, 1e5] for 1111's d = 2 branch).
  Interactive preliminary run (BF = 3e5) on the first 8 open L = 12 targets: EXCLUDED 100000101111, 100010000001, 100010111001,
  100111010001, 101100101011, 101101010101 (16 primes <= 89 suffice for 100010000001's d = 31 branch); not excluded 100011111111,
  101011110111. The authoritative run is job **c1-pell-s30** (L12/pell_targets_s30.txt: control 1111, the 2 open L = 10 patterns with
  such a factor (1010101001, 1111110111) and the 41 open L = 12 ones; output L12/out_pell_sieve_s30.txt). The first job c1-pell-s30
  (PS_PMAX = 20000) was cancelled before it started (open branches would cost ~100 s each and overrun the timeout) and requeued as
  **c1-pell-s30b** with PS_PMAX = 3000 (enough: check_pell closes every closable branch with p < 3000).
  **Independent re-verification L12/check_pell.py** (same worker, but different algorithms at every step): fundamental unit from the
  continued fraction of sqrt(D) (no quadunit); representatives = ALL solutions of x^2 - D y^2 = Delta with 0 <= y <= v sqrt(|Delta| /
  (2(u - 1))) (Nagell, Introduction to Number Theory, Thm 108a, fundamental solutions of each class), with all signs (no qfbsolve);
  sieve by CRT merging of allowed residue sets mod lcm(orders) (no fixed array mod N); brute-force orbit check for |k| <= 1e5.
  Output L12/out_check_pell_s30.txt (44 targets, ~17 s total): **VERIFIED EXCLUDED: L = 10 1010101001; L = 12 100000101111,
  100010000001, 100010111001, 100111010001, 101100101011, 101101010101, 101110101001, 110000010111, 110010101001, 110100011001,
  110101010001, 110111000001, 111001010001, 111010000011, 111010100001, 111101000001 (16)**; NOT VERIFIED: control 1111, 1111110111 and
  the other 25 L = 12 targets; it agrees with all 8 interactive pell_sieve verdicts. **The 16 contain ALL 14 single-coset [2,9]
  patterns** (negative result (ii) below: no possible negative control, so grrg could not decide them) plus 110101010001 and
  111010100001; the L = 10 one, 1010101001, is the single-coset pattern of REPORT next idea (a). So the Pell sieve settles exactly the
  class the Chabauty route could not reach. The [4,7]/[5,6] single-coset patterns 100011001001 and 101101101001 have no quadratic factor
  and stay open.
  Counting rule (hooks 'pell-sieve' in L12/l12_status.py and L10/l10_status.py): a pattern counts only if L12/out_pell_sieve*.txt says
  EXCLUDED AND L12/out_check_pell*.txt says VERIFIED EXCLUDED (tested in the scratch tree: +6 at L = 12 and +1 at L = 10 with
  stand-ins; unverified stand-in lines rejected).
  **Structural limit (negative result), L12/pell_open_points.py -> L12/out_pell_open_points_s30.txt:** the 27 unclosed branches are
  24 d = 3 branches of q = X^2 + X + 1 and 3 d = 2 branches of X^2 + 1 (one is the control 1111), and EVERY one of them holds a real
  integral point: k = 1 on all 24 d = 3 branches (q(1) = 3 and f(1) = 9: these patterns have nine 1-digits), k = -1 on the d = 2
  branches of 110101010111 and 111101010101 (f(-1) a square), k = -1, 1, 7 for 1111. A class holding a real point can never be closed
  by a congruence sieve, so the method is exhausted on these targets (18 branches keep exactly that class; 8 keep one more class
  with no point of |k| <= 1e5, irrelevant since the real-point class stays open). Separating k = 1 from the other members of its class
  (all with log k > 10^7) needs Chabauty/Skolem-type input; Baker-type bounds are far larger, so size arguments do not help.
  No open L = 12 pattern has an indefinite quadratic or a cubic factor without a definite quadratic one (checked), so the method
  has no further targets at L = 12.
- Negative results: (i) c1-brg-r3b (rank-3 genus-4 d = 3 branch curve of 101011110111, 3300 s per run) NOT decided: the TLIFT sieve is
  stuck at p = 23, 29, 31, 37 ('no admissible lift'). c1-brg-r3a (the same for 100011111111) was cancelled after ~10 min for that
  reason; both patterns are now in the T-shift lists as genus-5 curves instead. (ii) The 14 open [2,9] patterns whose known points lie
  in ONE coset of 2J(Q) (100000101111, 100010000001, 100010111001, 100111010001, 101100101011, 101101010101, 101110101001, 110000010111,
  110010101001, 110100011001, 110111000001, 111001010001, 111010000011, 111101000001) have no rational point besides (0, +-1) up to
  height 10^7 (PARI hyperellratpoints, ~1.5 s each; sanity check: a planted point x = 30001 is found with H = 40000, not 20000). For
  them the pointless class is the open d = disc branch (q(k) = d a^2, the norm of the K_q component), i.e. the branch-curve route.
- Smoke test (not a proof): hyperellratpoints(F, 10^7) on the 6 genus-5 curves excluded so far finds only x = -1, 0
  (L12/out_smoke_ratpoints_s30.txt).

## Next ideas
- (session 22) **Quadratic Chabauty for integral points (rank = genus).** This would cover the 15 rank-3 L = 8 patterns, L = 6
  100111 and the 5 irreducible L = 6 rank-2 patterns (21 curves, all monic odd degree; only integral x = k is needed).
  Ingredients:
  (1) Coleman integrals between arbitrary points. PARI 2.19 has hyperellpadicfrobenius(Q, p, n), the Frobenius matrix on H^1_dR
      (2g x 2g; checked to work here), which is Kedlaya's step.
  (2) Double integrals tau(z) = int omega_i omega-bar_i (Balakrishnan's algorithms).
  (3) Local heights away from p for integral points (finitely many values, from the bad primes).
  (4) Fit the height pairing on J(Q) (g(g+1)/2 coefficients) from known points/divisors.
  This is multi-session work. Start with genus 2 (L = 6) and test on a curve with known integral points, e.g. 111101 (521^2 at k = 12).
- (session 22) **L = 10** (genus 4): scan with red_descent in job c1-l10-scan (L10/out_l10_scan.txt). Then gr1/gr1t on rank <= 1.
  gr1's log machinery handles kernel divisors of shapes inf^d / pair / conjugate pair / inf + pair, so genus-4 kernel elements of
  other shapes will be skipped and may need new log cases. Tested at 19:49 on the rank-1 genus-4 pattern 1000100111
  (y^2 = x^9+x^5+x^2+x+1; dim Sel^2 = 1, found in an interactive slice of the scan):
  - at p = 3 every cK was skipped ("deg u != 2");
  - at p = 5 log_inf works;
  - only 7 sieve primes pass the ord(B-bar) <= 40000 cap, since #J(F_l) ~ l^4.
  So L = 10 needs (a) log cases for two pairs and for inf + three points, and (b) the cofactor/smooth-part sieve of gr2 inside gr1.
  Other rank-1 genus-4 examples from the slice: 1000100001 (x = 0, 4), 1001001011; 1000101011 has two factors (rank 1 + Z/2, gr1t).
- (session 22 note: DONE differently. The quotient below IS the original curve y^2 = f(x); see 'session 22'. The reducible descent
  is red_descent.py, and Chabauty with Z/2 torsion is gr1t/gr2t.)
- (session 21) **Odd-degree quotient for the d > 1 branches.** If k + 1 = d a^2 and g(k) = d b^2 (L = 8 [1,6] patterns, d in {2,3,5,7};
  also the L = 6 d = 2 branches of 100111 and 111001 with B quartic), then (a, b) lies on C: b^2 = h(a^2) with h(t) = g(dt - 1)/d.
  C has the involution (a, b) -> (-a, -b), whose quotient is D: y^2 = t h(t) with t = a^2 and y = a b. D has odd degree 7
  (genus 3; genus 2 for L = 6), so gr1/gr2_chabauty apply after making it monic (T = lead * t). Obstacle: F = t h(t) has the
  rational root t = 0, so J(D)(Q)[2] != 0 and cp_descent.py (irreducible F only) must first be extended to reducible F
  (L = Q x Q[t]/h). The other quotient, b^2 = h(t), is the original even-degree genus-2 model.
- Extend A230030 beyond a(11) and test Radcliffe's conjecture. This needs completeness for x up to 5^46, beyond plain
  DFS (2^46 nodes). A meet-in-the-middle would join the top digits of x, pruned by the 0/1 constraint on the top
  digits of x^2, with the low residues mod 5^j (sorted table) on the overlap. Cost ~2^(0.32 L) instead of 2^(0.5 L)
  for L-digit N.
- Larger bases: two-parameter families x(k^n, k^m); a k-adic explanation of why k = 5 has P.
