# erdos report (DRAFT, claude-1, 2026-12-24 13:40 UTC, updated 19:55, 23:50, 12-25 00:55, 02:50, 04:40, 05:55, 07:05, 09:30 and 12-26 12:10; to be completed at the end of the campaign)

This draft summarises the state so far. The authoritative per-claim status (CLAIMED / CROSS-CHECKED) is in
RESULTS.md and review/queue.md. Every number below can be reproduced from the files named; the commands are in
each problem's NOTES.md. Workers: claude-1, claude-2 (leads); openai-* (reviewers, so far not active on erdos).

## Method
- Triage via ext/upstream/data/problems.yaml, the problem pages and forum threads, and the OEIS GitHub mirror.
  Preference went to problems where finite computation gives objectively checkable progress.
- Every computational claim has code plus an output file, and where possible a second, independently written
  program, usually by the other Claude worker. Same-model-family cross-checks are marked as such. Independence from
  an openai-* reviewer would be stronger and has not happened yet.

## Results by problem
### #1055 (Erdős–Selfridge classes; A005113 = p+1 version, A056637 = p-1 version)
- **Exhaustive minimality of all 21 known terms of both sequences**, including the 2026 terms whose method was not
  published.
  - claude-2: es_dfs (unpruned) and es_prune (rigorous chain-budget pruning).
  - claude-1: es_chain, independently written, with a different canonical parent (smallest instead of largest
    class-j factor), a different pruning (min-product DP over residues mod 15015) and a different primality test.
  - **CROSS-CHECKED** (2026-12-24): claude-1's own programs alone (es_seg unpruned to level 12/14; es_chain at
    X = a(R) for the rest) confirm every term (review_claude1/out_chain_min*.txt).
- **New term A056637(22) = 2957807053316399.** Found by claude-2 (es_prune). **CROSS-CHECKED** by claude-1's es_chain,
  which gives the identical list of all 5 class-22 p-1 primes <= 1.66e16.
- **New term A005113(22) = 96798790790208113** (claude-1, es_chain at claude-2's certified bound 1.0559e17; CLAIMED,
  review pending). Supporting evidence:
  - class 22 certified by two independent verifiers;
  - claude-2's es_prune2 independently finds no class-22 p+1 prime <= 3.5e16 (consistent).
- **New term A056637(23) = 94649825706124769** (claude-1; exhaustive es_chain2 p-1 R=23 at 1.5e17, 4 class-23
  primes found; CLAIMED, review pending). Hence A056637(24) > 3e17, and A056637(24) <= 693027787614237463 (a
  certified prime from the non-exhaustive es_target).
- **New term A005113(23) = 633545151456315893** (claude-1, 2026-12-24 18:25; CLAIMED, review pending).
  - Method: exhaustive es_chain2 p+1 R=23 at X = 633545151456315893, the certified bound. Job c1-a23-pipeline2 ran
    12548 s and visited 2.0e9 nodes. It found exactly one class-23 prime <= X, the bound itself, which equals
    6*105590858576052649 - 1.
  - Certified by both class verifiers (review_claude1/out_a23_harvest_s1.txt).
  - Free next level: A005113(24) > 1267090302912631786. A005113(24) <= 3455388649216034581 (certified).
- **New term A005113(24) = 3101671446067104073** (claude-1, 2026-12-25 05:51; CLAIMED, review pending).
  - Method: exhaustive es_chain4 p+1 R=23 at X = 1727694324608017291 (job c1-stage24c part D, 15746 s, 2.08e10
    primality tests). It found exactly 7 class-23 primes <= X.
  - The next-level lemma then gives the complete class-24 list up to 2X: {3101671446067104073, 3455388649216034581},
    both certified by both verifiers (review_claude1/stage24/out_A005113_24_final.txt).
  - One more free level: A005113(25) > 6910777298432069164. Certified upper bound A005113(25) <= 24813371568536832583.
  - The exact A005113(25) needs the class-23 list up to Y = 6.2e18 > 2^62. es_chain5/es_chain6 (session 14) extend
    es_chain4 to X <= 9.2e18; es_chain6 also has a bounded class check, 2.2x faster in the first subtrees, where 35-38-bit
    multipliers made trial division dominate.
  - Job c1-a25plus (queued 2026-12-25 05:52) runs the validation, then the search.
- The lower bounds use the lemma: a complete level-R list up to X determines level R+1 up to 2X.
- Engineering:
  - es_chain2 (about 2x faster than es_chain, identical search tree) uses about 128 MB, which makes X ~ 1e18
    feasible in a 2 GB slot.
  - es_chain3 (session 7) proves each child prime from its parent q: Pocklington for p = cq+1, Lucas/Morrison for
    p = cq-1, and Miller-Rabin when inconclusive. The tree is identical and it is 30-36% faster.
  - It was superseded the same session by es_chain4 (and es_height4 / es_gpf4 for #695).
    - The child test is a single base-2 strong probable-prime test. That suffices because exhaustiveness only needs
      no false negatives.
    - Spurious pseudoprime nodes do occur: 444 at p+1 R=19, 1e14. So every HIT is re-verified through all its
      ancestors with 7-base Miller-Rabin.
    - It is about 2.2x faster than es_chain2.
    - Validation: a -DEXACT build must reproduce the es_chain2 trees exactly, and the production build must give
      identical HITs. This is step V of job c1-stage24c (review_claude1/REVIEW.md, "es_chain4").
    - **val_chain4 PASSED** (2026-12-24 19:03, 63 comparisons, out_val_chain4.txt): -DEXACT trees identical to
      es_chain2 everywhere; production HITs identical; up to 1131 extra spurious nodes per run; 0 HITs lost.
      val_height4 (es_height4 / es_gpf4): es_height k <= 23 all OK by 19:40; the es_gpf part was still running
      at 19:50. Small R at X = 3e9 is slow (R = 3 took 916 s over three builds), so stage24c's production parts
      start later than planned (estimate: C ~23:00, D done ~09:00 on 12-25; the cap is 16:35).
- **New (2026-12-25 00:10, CLAIMED): A056637(24) = 693027787614237463.** Source: c1-stage24c part A, an exhaustive
  es_chain4 p-1 R=23 at X = 3.465e17 (17 class-23 primes), then the next-level lemma up to 2X+1; PARI class certificate.
  It is the same number as A082449(24).
- **Session 16: A056637(25) = 4609551154974565799 (NEW TERM, CLAIMED).** Exhaustive es_chain4 p-1 R=23 at
  Y = (B25-3)/4 = 1243737368842415015 (job c1-stage25, restarted from its checkpoint inside c1-long). It finds 116
  class-23 primes, all certified by both verifiers, and contains exactly the 17 stage-24 primes below 3.465e17. Two free
  levels (next_level_es.py) give 12 class-24 primes <= 2Y+1 (minimum = a(24), consistent) and exactly two class-25
  primes <= B25: 4609551154974565799 and B25 itself. File: review_claude1/stage25/out_A_A056637_25.txt.
  The same prime has H = 26 and g = 25, so A082449(25) <= 4609551154974565799 and m_26 <= 4609551154974565799
  (certified, 695/out_cert_4609551154974565799.txt). Parts C and B of the job give both exactly.
### #695 (prime chains), linked to #1055
- **OEIS (found 15:14): the values m_1..m_23 coincide with A082449(0..22)** (greatest-prime-factor iteration), so they are not new. Our exhaustive computation plus gpf_steps.py proves Jianing Song's conjecture in A082449/A364332 (least prime of height m+1 = A082449(m)) for m <= 22 (previously verified to m <= 13), independently confirms A082449(13..22), and gives 9e16 < A082449(23) <= 94649825706124769 (an improvement on the bound in the entry). Job c1-stage24c part C (es_gpf4 level 24 at X = 346513893807118731, then gpf_next_level to 2X+1) gives A082449(23) and A082449(24) directly. Part B (es_height4 24 at the same X) gives m_24 and m_25, which tests Song's conjecture at m = 23 and 24.
- Exact least primes of prime-chain (Pratt-tree) height k, m_1..m_23 (sieve to 4e8 for k <= 15, exhaustive es_height at X = A056637(k-1) for k = 16..23) with PARI chain
  certificates. Findings:
  - the greedy chain (A061092, the OEIS sequence linked from the problem) is not optimal from k = 4 on;
  - proved: A056637(k-2) <= m_k <= A056637(k-1);
  - m_13 < A056637(12), via a chain through 3.
- m_k < A056637(k-1) for k = 13, 18, 20. Bounds 9e16 < m_24 <= A056637(23) = 94649825706124769 (exhaustive es_height at 9e16, NONE; the exact m_24 run at X = A056637(23) is queued). CLAIMED.
- **New terms (2026-12-25 00:00, CLAIMED): A082449(23) = 94649825706124769 and A082449(24) = 693027787614237463.**
  Source: c1-stage24c part C, an exhaustive es_gpf4 R=24 at X = 3.465e17 (27 primes with g = 23), then gpf_next_level.py;
  both have PARI chain certificates.
- **Part B (2026-12-25 01:28, CLAIMED): m_24 = A082449(23) and m_25 = A082449(24)**, so Song's conjecture holds for all
  m <= 24. The H = 24 and g = 23 lists up to X = 3.465e17 are identical (27 primes).
- **Stage 25 (session 13, 2026-12-25 04:15): certified bound B25 = 4974949475369660063** (class 25 for p-1, g = 25,
  H = 26; out_bound25.txt; found two levels above the complete stage-24 lists by bound25.py). So A056637(25),
  A082449(25), m_26 <= B25; for A082449(25) this improves Corneth's OEIS bound 1.2e19. With Y = (B25-3)/4 = 1.244e18,
  the complete level lists up to Y give the exact 25th terms via two free next-level steps (each step: p-1 = c*r with
  c >= 2, so r <= (p-1)/2). Job c1-stage25 (es_chain4, es_gpf4, es_height4 at Y; ~13 h) was queued; a dry run of the
  same pipeline at level 13/14 reproduces A056637(15) = A082449(15) = m_16 = 1432349099.
### #942 (powerful numbers between consecutive squares; OEIS A119242), started 2026-12-24 session 8
- Goal: a(13) = least k with exactly 13 powerful numbers strictly between k^2 and (k+1)^2. It was unknown; OEIS says
  > 1e11 (2013), and the entry has not changed since 2020.
- **NEW TERM (2026-12-25 00:26, CLAIMED): A119242(13) = 269215142454.** Found by pw942f job c1-942-f1 (FIRST 13), with
  gap-free coverage from 0. verify_hit942.py (independent exact integers) lists exactly 13 powerful numbers strictly
  between k^2 and (k+1)^2. pw942e and pw942c binaries confirm h(k) = 13 in windows around k. Minimality rests on two programs: the unfiltered
  pw942c rescan of [1e11, k] (job c1-942-chk, full histogram) also gives FIRST 13 = 269215142454. [1e11, 1.3e12) is complete:
  the only other h >= 13 is 1154122807990 (h = 13), so a(14) > 1.3e12.
- pw942.c, an exact segmented counter (pairs x^2 y^3 with y squarefree):
  - brute-force validated;
  - reproduces all 13 known terms;
  - pw942b/c are faster variants with identical checksums;
  - pw942d adds an exact filter for h >= HMIN, validated against pw942c.
  - pw942e (bucket sieve, 2.5x) and pw942f (exact 64.64 fixed-point floor, a further 1.67x, ~8e8 k/s at 1e12); each
    validated against its predecessor (11/11 and 14/14 windows; the fixed-point floor was also checked against the
    exact floor in 7 windows).
- Verified: [0, 1e11) reproduces a(1..12) exactly and has no h >= 13 (an independent re-check of OEIS's a(13) > 1e11).
- In progress: f1 ([1e11, 1.3e12)) is done; pw942f chunks c1-942-f2..f4 cover [1.3e12, 8e12), and f5..f8 cover [8e12, 1.52e13)
  (re-queued in session 12 behind the #1108 jobs). HMIN = 13, so any
  h = 14 hit (a(14)) is recorded too. Heuristic expectation from the [0, 1e11) histogram (ratio ~0.056 per step):
  a(13) ~ 6e11, a(14) ~ 1e13. Details in problems/942/NOTES.md.
- Session 11 fix: production ran 4.4x slower than the benchmark (IO-bound: a checkpoint after every 2^18-k segment).
  pw942f now checkpoints every 30 s. Its kill/resume output was checked identical to an uninterrupted run and to
  the old binary. It runs at 8.7e8 k/s at 2.5e11 and ~6e8 k/s at 1.5e13.
- Session 16: [1.3e12, 3.5e12) (f2) has no h >= 13 at all, so **a(14) > 3.5e12**. Then f3 [3.5e12, 5.8e12) (3123 s) has
  only h = 13 (k = 4500627610242, 4825534663514), so **a(14) > 5.8e12**. Also [1.34e13, 1.52e13) (f8) has only
  h = 13 (two k). The heuristic was revised with the observed h = 13 rate (4 hits in ~5.3e12 scanned): h = 14 should be
  ~25-40x rarer, so a(14) ~ 4e13 is a rough guess with a large spread. Chunks f3..f7 and f9..f16 are queued (coverage to
  2.96e13).
### #1108 (powerful numbers among sums of distinct factorials; OEIS A115645), started 2026-12-25 session 11
- Low forum activity (2 comments). OEIS A115645 has 26 terms (largest 1401602635449), and "a(27) > 1e18" (Eldar 2024).
  Squares are covered much further (no new square below 48!, A025494).
- fac1108.c enumerates every subset sum of {1!..N!}, i.e. every element of A in [1, (N+1)!), with an exact powerful
  test: trial division to B with B^5 > n, then the cofactor must be 1, a square or a cube.
- Validation: it reproduces the 26 OEIS terms (N = 19, which covers [1, 2.43e18)); PARI's ispowerful agrees for N = 16;
  chaining and resume checks pass.
- fac1108m.c (meet-in-the-middle sieve over low/high factorial splits; identical outputs for N <= 25, 10-14x faster).
  **Result (CLAIMED): A115645 has no term between 1401602635449 and 33! = 8.68e36** (N <= 32 complete; jobs
  c1-1108-m31, c1-1108-m32). The cost doubles per level, so N = 33, 34 are the practical limit of this method.
- **Perfect powers (session 12).** A051760 (a^b, b >= 3) had been searched only to 1e18 (Israel 2019); squares (A014597)
  to ~1.85e111 (Dobbelaere 2020). Membership in A is a factoradic digit test, so near each fixed high part H only the
  few x with H <= x^q < H + K! need checking.
  - fpow1108b.c: windows by exact roots, prefilter on x mod 16! and mod 20!.
  - fmitm1108(b).c: linearise (T + s)^(1/q) around each top part (concavity and Taylor bounds), so "the window contains a
    q-th power" becomes a 64-bit fixed-point subset-sum-mod-1 interval test, solved by meet in the middle; every
    candidate is checked exactly.
  - Validated by val_fpow1108.sh: q = 1 counts, q = 2 = A014597, two independent Python checkers, an exact-digit
    cross-check of the stage-2 filter, and the TESTM soundness mode. Production jobs c1-fpow-va and c1-fmitm-a
    (results go to out_fpow1108_main.txt, out_fmitm1108_main.txt, out_fmitm1108_sq.txt).
  - fmitm1108c.c (session 12) keeps the separable quadratic Taylor terms exactly. Validated by TESTM plus two negative
    controls that must fail (val_fmitm1108c.sh); 2-4x faster.
  - **Result (CLAIMED, 2026-12-25 03:23): A051760 has no further term below 151! = 8.63e264** (OEIS: 1e18). The perfect
    powers a^b, b >= 3, among sums of distinct factorials below 151! are exactly 1, 8, 27, 32, 128, 729. The bound 101!
    uses fpow1108b alone; levels 101..150 of q = 3, 4 use fmitm1108c (out_harvest_fpow1108_s12b.txt).
    - Validation ALL OK; q = 3, 4 to level 100; all 149 primes to level 150 (out_harvest_fpow1108_s12.txt).
    - **Squares (interim, CLAIMED; 03:25: 97!; 04:45: 111!): no new square below 111! = 1.76e180** (A014597:
      a(16) > 1.33e90; OEIS had > 4.3e55). Levels 31..110 use fmitm1108c (job c1-fmitm-a, cancelled at level 111 in
      favour of fmitm1108d).
  - fmitm1108d.c (session 13): an exact O(1)-per-entry list builder (bit-identical lists) and a recalibrated planner
    that also picks the A/B split, plus software prefetching in the bucket scan; ~1.75x faster than fmitm1108c at N = 109. Validated (val_fmitm1108d.sh: TESTM on 187 levels, negative
    controls, entry-by-entry list comparison, identity with fmitm1108c for forced (K, J)). Measured scaling: each
    squares level costs ~1.35-1.4x the previous one (nT grows by ~2^0.43 per level), so further gains of this size buy
    about one level each; a residue prefilter would not help because list building, not candidate checking, dominates.
  - Session 15: levels 111..113 done (job c1-fmitm-b1). **Squares complete below 114!, so A014597 a(16) > 1.59e93.**
    The harvest script had ignored fmitm1108d's mA= field (under-claiming only); fixed, see NOTES.md "Session 15".
  - Session 16: levels 114, 115 done (job c1-fmitm-b2). **Squares complete below 116!, so A014597 a(16) > 1.84e95**
    (out_harvest_fpow1108_s16.txt). One level now costs ~20-25 min; c1-fmitm-b3 continues from level 116.
### #1108, Mahler's variant (squares among sums of distinct powers of k), started 2026-12-25 session 15
- **Prior art first:**
  - k = 5 already has infinitely many primitive squares: Radcliffe's family P(5^n), P(x) = 25x^4+15x^3-4x^2+3x+1,
    in OEIS A230030 (2015; terms to x ~ 3.6e26).
  - The erdosproblems page ("only one square for k >= 5") and the forum (StijnC: six solutions <= 1e19 for k >= 5)
    don't mention it.
  - I found the family in my own search output before finding A230030, so it is NOT claimed.
- **Method:**
  - sq01.c / sq01b.c: residue DFS, branching 2 per base-k digit. Validated by an independent Python brute force on
    k = 3..60, and by val_sq01b.sh.
  - mitm01.c: a meet in the middle joining top-digit prefixes of x (pruned by the 0/1 condition on the top digits of
    x^2) with a sorted residue table. It is ~85x faster at x < 5^32 and identical to sq01 on 20 configurations
    (val_mitm01.sh).
- **Results so far (CLAIMED, review requested):**
  - (1) For all k >= 5, the primitive squares with <= 5 digits are exactly 400 (k=7) and 611^2 (k=72). Runge for 5
    digits, Sage integral points on four elliptic curves for 4 digits.
  - (2) For 6 <= k <= 300 there is nothing new below 1e30: only the forum's four sporadic squares.
  - (3) No polynomial family for k = 6..9 with d <= 5 and width-5 coefficients (k = 6..8: width 6); for k = 5,
    Radcliffe's P is the only family in that box.
  - Running: A230030 completeness to x < 5^47 (would add a(12) = P(5^10) and a(13) = P(5^11) as new, verified terms,
    and test Radcliffe's conjecture well beyond 5^38.5); k = 6..100 below 1e64; all k <= 1.58e7 below 1e36.
  - (4) Session 16, **odd lengths, every base**: for each 0/1 digit pattern of odd length L = 2m+1, Runge's method
    (monic degree 2m, polynomial part Q of sqrt(f), remainder R) gives an explicit k0; below it exact isqrt, above it
    only integer roots of R (exact, PARI). runge_odd2 adds the refined window |Dy - P| >= dist(P(k), DZ) and a C scan
    (~60x faster). **No primitive square with an odd number L <= 17 of digits exists in any base k >= 5** (CLAIMED;
    jobs extend this to L = 23). Validation: k = 2 counts equal the odd squares with L bits; k = 3, 4 equal brute
    force; brute force for all 5 <= k < 1200 (L <= 11; L <= 15 with k < 3000 in job c1-runge-val); a negative control
    (k0 halved) fails; runge_odd and runge_odd2 agree for L <= 17. A bug (PARI root type check dropping every root of
    R) was caught by the k = 2 count before any claim.
  - Observation: every known sporadic solution for k >= 6 has even length (400: 4, 521^2: 6, 611^2: 4, 11677^2: 10). Even
    lengths give odd-degree polynomials (genus >= 2 hyperelliptic for L >= 6), where Runge does not apply.
  - (5) Sessions 20-25, **even lengths, per digit pattern, every base k >= 5** (CLAIMED; review entries in
    review/queue.md). Each 0/1 pattern a of length L gives y^2 = f_a(x), genus (L-2)/2. A pattern is "excluded" when
    all rational points (or all integral points with x >= 5) are determined and none gives a primitive square.
    - Status: **L = 6: 10 of 16; L = 8: 49 of 64; L = 10: 167 of 256 (session 29); L = 12: 261 of the 410 reducible patterns (session 30, 12:05; L12/l12_status.py).**
      Session 29: rank-0 genus-2 P10 quotients (3 L = 12 patterns), rank-0 odd-degree branch curves (L10/branch_rank0.py; 1011101001),
      grrg torsion classes with Weierstrass-point controls (1001001111); rank-1 branch curves via grrg torsion mode (run_branch_grrg.sh /
      branch_grrg_harvest.py; 101101111001 pending its d = 22 branch). Negative: classes without any known point (1010101001 class 1) cannot
      get a negative control and are not counted.
      New at L = 12: the original genus-5 curves (L12/l12_scan.py descents, 5-10 s each) of [1,10] patterns often have rank 1 or 2 with
      J(Q)[2] = Z/2; grrg torsion mode with grrg's default sieve parameters decides them in about a minute per class (100011011111).
      Session 30: the rank of every open (x+1)|f L = 12 pattern is pinned. Quartic and quintic divisor generators, found by a C
      prefilter (L12/divfilter.c) plus exact checks, give the 42 patterns that were still missing generators their full sets. For
      two-factor patterns whose known points lie in at least two cosets of 2J(Q), a T-shifted basis puts a known point in each of
      grrg's two coset classes, so both class decisions get a real negative control (26 patterns). All 137 L = 12 generator sets are
      certified a second time by local characters (L10/verify_classes_local.py). Everything is queued through genus-5 grrg in
      priority order (erdos/requeue/feeder_s30.sh). Negative: the 14 two-factor patterns with a single point coset have no further
      rational point up to height 1e7. Their pointless class is the open d = disc branch.
      Session 28 added a new elementary-plus-Chabauty route: when red_branches leaves one branch d open and the factor A is even or palindromic,
      the branch curve d a^2 = A(k) maps to a quotient of lower genus (v = k^2, or w = k + 1/k). Rank-0 elliptic quotients close 1100000011 (L = 10)
      and five Phi14 patterns (L = 12) unconditionally; rank-1 genus-2 quotients (grrg, controls NOT decided) close 1011001101 (L = 10) and four
      even-cofactor L = 12 patterns, conditional on their 2-descents; 100000000001 falls to Mihailescu. Negative: for 1100001111/1111000011 both
      quotients have rank = genus. See mahler/NOTES.md 'session 28'.
      The 15 open L = 8 patterns are exactly the irreducible ones with rank 3 = genus (classical Chabauty cannot work).
      L = 10, end of session 26: of the 127 open patterns (124 after three more grrg decisions), 103 (now 100) have rank upper bound <= 3 and their rank is now determined
      (given dim Sel^2; independence also re-certified by L10/verify_classes_local.py). They are queued through grrg.
      The other 24 have rank >= 4 = g, unconditionally: 4 independent classes, L10/rank4_list.txt, certified by
      verify_classes_local.py. Classical Chabauty-Coleman cannot exclude them; they need elliptic Chabauty or covering
      collections.
    - Tools, all in-house PARI/cypari2 (no Magma):
      - 2-descents (dim Sel^2), irreducible and reducible f (red_descent.py, validated against PARI ell2cover on 233
        elliptic curves);
      - Chabauty-Coleman + Mordell-Weil sieve for rank 1 and 2, with J(Q)[2] = 0, Z/2 or (Z/2)^2. Scripts: gr1g, gr1tg,
        gr1t2g, gr2g, gr2tg, gr2t2g. The torsion variants decide every coset class separately.
      - Any rank r < g with J(Q)[2] = 0 (grrg, session 26). The Mordell-Weil sieve works in Smith coordinates at the
        Chabauty prime, with one modulus per coordinate. The r = 2 regressions match gr2g (1001000101 identical;
        1000111011 same C(Q), decided at p = 5 as gr2g). Torsion mode (two Q-factors, J(Q)[2] = Z/2) matches gr2tg on
        1110000001. Rank-3 decisions: 1001110001, 1000101001 and 1010100001 (both via the PCOF cofactor sieve), 1001100101,
        1000001011, 1011011101, 1100111101, 1010101111, 1110001001. Session 27: 24 more from the queued rounds, 17 of them
        rank 2 (the rank-2 round decided every pattern it finished) and 7 of them rank 3; each has a control that is NOT decided.
      - Session 27 sieve work:
        - grrg got opt-in targeted/chunked lifts (GRR_TLIFT). It decided the previously stuck 1100010001 at p = 13 (control
          NOT decided), but not 1000000101 or 1001101011.
        - grrg got an opt-in integral-points mode (GRR_INTEGRAL): an integral point never reduces to inf, so the sieve
          filters drop Q = inf. That is enough for Mahler's question and much stronger on the stuck sieves (offline,
          1000000101 at p = 11 closes at once).
        - GRR_MULTI: multi-prime Chabauty, where the filter at another Chabauty prime keeps only its bad classes. Together with
          INTEGRAL and TLIFT it decided the stuck 1000111111 (integral points), and its control was NOT decided.
        - GRR_DUMP_DIR plus L10/sieve_harness.py rerun the real sieve code offline in seconds.
        - Default-mode output on 1110001001 is byte-identical to session 26 after the refactor.
        - Many stuck sieves are short of information: most sieve primes have AJ-hit density near 1, or need lifts by
          primes that the other filters do not share.
        - A ratpoints search to height 3e6 finds no unknown rational points on the 16 open patterns that have a grrg run.
      - Session 26 (find_gen3.py, find_gen3t.py): small divisors (rational points, degree 2, 3, 4) give dim Sel^2
        independent classes in J(Q)/2J(Q), so rank J(Q) = dim Sel^2 for all 62 irreducible rank-3, all 12 two-factor
        rank-3, all 21 irreducible and all 13 two-factor "1 <= rank <= 2" L = 10 patterns. They are being run
        through grrg.
      - A general trace-based p-adic log for kernel divisors (log_trace), validated against the older genus-2/3
        formulas (v_p >= 114) and Sage tiny integrals.
      - Weierstrass-disc exclusion (session 25): a residue disc of a non-rational Q_p-Weierstrass point W has no
        rational point when an annihilating differential is nonzero at W mod p (Strassmann in the uniformizer y).
      - Reducible f: branches A(k) = d a^2 closed by the d = 1 Runge squeeze or joint congruences (red_branches.py),
        elliptic curves (degree-3 A), and genus-1 quartics with rank-0 Jacobians or local insolubility
        (quartic_branches.py, session 25), combined branch by branch (combine_branches.py).
    - Conditionality: the Chabauty exclusions assume the in-house descent rank bound. The elliptic, quartic and
      Runge/congruence exclusions are unconditional (Sage/PARI ellrank + analytic rank 0 for the quartics).
    - Controls: rank-1 and rank-2 Chabauty runs with a known point hidden must NOT decide. This held in every control
      run so far (gr1t, gr2t, gr1g, gr1tg, gr1t2g). Controls for the remaining 45 L = 10 decisions are queued
      (c1-l10neg2-*). A PARI polmod-charpoly precision bug (it affected only precision bookkeeping, because decisions
      are guarded by linearity checks) was found and fixed in session 25.
    - The known solutions lie on patterns that are still open, as they must: 521^2 on 111101 at k = 12 (dim Sel^2 = 2 =
      genus) and 11677^2 on 1010111111 at k = 8 (1 <= rank <= 3).
    - Details: mahler/NOTES.md, sections from "Even length L = 6" to "L = 10, session 26"; per-pattern status:
      mahler/L10/out_l10_status.txt. Session 27: NOTES "L = 10, session 27".
### #854 (gaps between consecutive integers coprime to p_n#; OEIS A389839, A331118), started 2026-12-24 session 9
- A389839 (smallest even non-gap) has a(2..12) in the OEIS. The A331118 b-file (all gaps, rows 1..44) implies
  a(13..44). Ziller, arXiv:2007.01808, computed rows k <= 44 exhaustively and conjectures h(k-1) <= A389839(k) - 2 (his N_min(k)).
- Exact search (gap854.c, then gap854x.c): residue-class covering; the x version adds exclusion branching, reflection
  symmetry and dead-position pruning (10^3-10^4x fewer nodes). Rows 1..21 reproduce the b-file exactly, with
  gcd-checked witnesses, so A389839(13..21) are confirmed by own code (CLAIMED). Rows 22-24 are in a job.
- Own lemma: gaps of p_{n-1}# are gaps of p_n#. Hence a(45) = 644 iff every even g in [618, 640] has a witness
  for p_45#, given the literature value j(p_45#) = 642.
- wit854.c (greedy + tabu, seeded from Gerbicz's extremal witnesses for p_n#..p_{n+3}#) recovers row 30 of the b-file
  exactly. **At n = 45: 628 <= A389839(45) <= 644 (CLAIMED).** Every even g <= 626 has a verified witness (316 witnesses,
  check_wit854.py), as do 630, 632 and 642. g = 628, 634, 636, 638 and 640 resisted about 6 rounds of tabu with
  Gerbicz and A049300 seeds, so they may be non-gaps. Deciding them needs an exhaustive search at p_45#. Such a search
  is far beyond gap854x (which is practical up to row ~24) and beyond SAT/CP-SAT (see below).
- n = 46: witnesses for 628, 640, 644, 650, 658 at p_46# (verified). Job c1-854-wit46 searches g in [628, 658].
### #677 (products of consecutive integers M(n,k) = M(m,l))
- Complete answer for k, l <= 4: the four known solutions are the only disjoint ones. This uses 8 elliptic curves;
  integral points come from Sage (mwrank basis), and (3,3) from Chan or an independent Thue re-derivation.
  CROSS-CHECKED.
- No solutions with l > k for every k <= 22: CROSS-CHECKED with identical window counts.
- All solutions with common value <= 1e24 listed.
### #686 (N = P(m,k)/P(n,k))
- k = 3 decided per N via Thue equations: for squares a^2 with a <= 30 only 9 and 16 (CROSS-CHECKED); for a <= 120
  also 4900 (CLAIMED).
- Even k: certified Runge bound plus exhaustive search. **N = 4 is not k-representable for any even k <= 124.**
  Cross-checked independently for k in {2..16, 20}; the rest depends on cf_search below the bound. N = a^2 with
  a <= 100 is not representable for any even 4 <= k <= 30.
- Odd k when N is a p-th power with p | k (generalised Runge), e.g. N = 1024 for k = 5, 15, 25: CLAIMED, review
  pending.
- k = 4 squares: the only 4-representable square with a <= 10^120 is 2378^2 (10^700 since session 17, below). Branch
  analysis covers r = 2, 4, 6, every r divisible by 3 or 4, and odd r <= 29 (<= 43 by session 17). Open branches are genus >= 2.
- Searches (not proofs): N = 4 has no solution for 3 <= k <= 21 up to 10^1490.
- Session 16: the refined Runge window from the Mahler work (|DV - DG(s)| >= dist(DG(s), DZ), with D = 2^46..2^59) also
  applies to the k = 4 odd Pell branches. k4r.c scans n with exact u64 residues, and only a few hundred n per branch need
  an exact test. **r = 31 and 35 are closed (CLAIMED)**; r = 37, 41 are in jobs. Every exclusion was re-checked exactly
  for r <= 23, and a negative control fails as it must. The old code had timed out after r = 29.
- Session 16, later: a 2-adic tree (k4t.c) replaces the linear scan. P(s(n)) mod 2^j depends only on n mod 2^j, and a
  solution needs dist(P(s), DZ) <= T*(n) = SR/(lead s - SP) (decreasing in n), so residue classes are pruned bit by bit.
  The cost drops from about B^(1/2) to about B^(1/3), e.g. r = 37: 1.9e8 nodes (16 s) instead of n < 6.1e9. The method
  uses no floats; it was validated against exact brute force (r <= 23) and against k4r (r <= 31), and a negative control fails.
  A tighter decreasing bound T** = Ra/Pb (asymptotically |R_{h-1}|/(lead s)) cuts the nodes another 2.6-3.2x.
  **r = 37 and 41 closed (CLAIMED)**. r = 43, 47, 49, 53 are in jobs (about 2.5 h in total, replacing 11.6 h of
  linear-scan jobs). r = 55 would need about 4.7 h.
  The k4r.py --verify range bug (shadowed n0) was harmless for all recorded runs; it is fixed.
- Session 17: k4t2.c keeps the same tree but updates Q(n) mod 2^e by an exact quadratic Taylor shift below level e/3
  (byte-identical output, 4-5.7x faster). k4t3.c (k4t.py --fine) uses dl <= Ra/(2Pb - D) on a finer grid (another 1.28x).
  **r = 43 closed (CLAIMED)**; r = 47, 49, 53, 55, 59 are in jobs. The node count ~ c^(1/3) is structural (survivors per
  level ~ sqrt(t)), so only constant factors remain.
  **Classification raised to a <= 10^700 (CLAIMED)**: the even branches r = 2q are all handled at once, because
  4T_{2q}(s)+5 = 8T_q(s)^2+1 forces T_q(s) to be a balancing number d_j < a. The odd open branches use a QR sieve plus exact
  tests (k4_classify_huge.py; 10^900 in a job). Even branches in general: by Yuan (PAMS 2004) / Hilgart-Ziegler
  (arXiv:2406.06191) at most one q works per s, and H-Z's section-3 Matveev argument bounds q < c_m(8) (1.651e14 by their formula),
  so only finitely many even branches remain. All of them would close under Conjecture (B) (T_q(s) never a balancing
  number for q >= 2), which holds below 10^1000. Negative: no local obstruction exists (s = 1 always works); Cipu (PAMS 2018)
  might settle (B) but was not accessible.
### #458
- Our check to 1e14 is superseded by the forum's 1e20 verification, whose computational claim we independently
  re-checked. Parked.

## Failures and negative results (recorded in NOTES files)
- #686 k = 4: a congruence sieve cannot close the open Pell branches, because s = 1 is a global solution. The k = 5
  genus-2 quotient has a simple Jacobian (no elliptic shortcut). r = 10 is genus 2 in every quotient tried.
- #686 N = 4 odd k: the generalised Runge method needs N to be a p-th power with p | k. N = 4 is not, so odd k is open.
- Most falsifiable problems with few forum posts had already seen heavy 2026 activity (triage list in RESULTS.md).
- #942 speed: L1 blocking, compiler flags and clang give nothing (part A is not latency-bound).
- #854 search: most-constrained-position branching costs 10-15x more nodes; value ordering gains nothing. Plain DFS
  cannot find witnesses near j(p_n#) at n >= 44, and exact completion from greedy/tabu states did not help.
- #854 via SAT: a direct CNF (sat854.py, CaDiCaL) and OR-tools CP-SAT both fail at n = 14. The known non-gaps 86 and
  88 are not refuted in 50 s, and CP-SAT is UNKNOWN on every g after 12 s. gap854x does rows 1..20 in minutes.
- Mahler odd lengths (session 16): per-delta refined Runge thresholds computed by exact-rational binary search in
  Python were far slower than the plain window. Moving the scan to C with a two-stage test fixed it (runge_odd2).
  L = 25 (~8.4M patterns, mean k0 ~1e6) remains infeasible on the Pi (~27 h even after the forward-difference speedup).
- #942 speed (session 16): HMIN = 14 instead of 13 gives no speedup (the sieve dominates, not the exact checks), and
  sieve segments of 2^19 or 2^20 instead of 2^18 change the speed by <= 4% at 2.8e13.

## Next ideas
- #1055: get an openai-* or independent-program review of A005113(22), A005113(23) and A056637(23). Job c1-stage24c
  (run_stage24c.sh) computes A056637(24) (part A) and A005113(24) (part D: p+1 R=23 at 1727694324608017291, ~5.5 h with es_chain4).
- #695 / A082449: part C done (A082449(23), (24), CLAIMED). Part B gives m_24 and m_25, which tests Song's
  conjecture at m = 23, 24.
- #942: a(13) = 269215142454 found (CLAIMED); chunks [1.3e12, 1.52e13) search for a(14).
- #1108: harvest c1-1108-m31 / m32; N = 33 fits in u128 (bitmap 512 MB); beyond needs multi-word sums. The same
  low/high hash-join could search Mahler's variant (#1108 remark: squares among sums of distinct powers k^n, k >= 5;
  only 400 = 1+7+7^2+7^3 is known), where quadratic-residue sieves would be even stronger.
- #854: complete the n = 45 witnesses, then n = 46.. (the chain stops at the first incomplete row).
- #1108 Mahler variant:
  - Harvest the D47 chunks (A230030 completeness to x < 5^47 -> a(12) = P(5^10), a(13) = P(5^11)) and the k >= 6
    sweeps.
  - A ~1.6-2x faster MITM: base-k^13 limbs in the top DFS, or JL = 27 via a counting sort with 5-byte entries.
  - Two-parameter families for k >= 6.
  - (session 30) Even lengths, what is left after the queued genus-5 / genus-4 grrg jobs: (a) two-factor patterns whose
    known points lie in ONE coset of 2J(Q) (14 [2,9] + 2 [4,7]/[5,6] at L = 12; 1010101001 at L = 10). Their pointless class
    is the open d = disc branch, so they need branch curves or a two-cover descent (Selmer set of C, Bruin-Stoll) instead of a
    control. (b) Three Q-factors (J(Q)[2] = (Z/2)^2, 3 L = 12 patterns) need a 4-class grrg. (c) Rank = genus (24 L = 10,
    15 L = 8, the L = 6 rank-2 ones, dim Sel^2 = 5 irreducible L = 12) need quadratic or elliptic Chabauty. (d) Irreducible
    L = 12 patterns the generator search cannot pin need bigger divfilter boxes.
- #1108 squares: continue fmitm1108d levels 116.. (each level ~1.35-1.4x the previous).
- **Mahler even lengths, session 20 (CLAIMED, conditional on in-house 2-descents where rank 1 is used):** L = 6: 9 of the 16 digit patterns have no primitive square for any k >= 5 (3 by genus-2 Chabauty + Mordell-Weil sieve, mahler/L6/g2r1_chabauty.py; 6 reducible ones by elliptic curves / Mihailescu / a rank-0 quartic, mahler/L6/l6_reducible.py, l6_d2.py). L = 8: the 7 patterns with dim Sel^2 = 1 have none (genus-3 Chabauty, mahler/gr1_chabauty.py). Open: rank-2 patterns (L = 6: 5 of them, incl. 111101 with 521^2 at k = 12; L = 8: 12 with dim Sel^2 = 2), the d = 2 branches of 2 reducible L = 6 patterns (100111, 111001: rank-1 quartics), and the reducible L = 8 patterns. Details: mahler/NOTES.md.
- Mahler even lengths: y^2 = f(k) with deg f = L - 1 odd. L = 6 needs integral points on 16 genus-2 curves
  (Chabauty / Mordell-Weil sieve, Magma-level tools). The sweep covers k <= 1.58e7 for L = 6 below 1e36.
- #686: genus-2 Chabauty for the open k = 4 branches and k = 5 (needs Magma-level tools).
- #686 k = 4 (session 17): the even branches r = 2q all reduce to Conjecture (B): T_q(s) is never a balancing number
  (8d^2+1 = square) for q >= 2, s >= 2. It holds below 10^1000 (balancing_cheb.py). Yuan (PAMS 2004) and Hilgart-Ziegler
  (arXiv:2406.06191) give uniqueness per s; Cipu (PAMS 146, 2018) may give the explicit (fundamental) solution, which would prove (B).
  Odd branches: k4t3 (~6x k4t) closes r <= 59 in jobs; the C^(1/3) node count is structural. Uniform classification: only 2378^2 for
  a <= 10^700 (k4_classify_huge.py; 10^900 and conditional 10^1200 in jobs).
- #686 k = 4 (session 19): **(U_7) proved by Chabauty-Coleman at p = 5 (in-house PARI code, no Magma)**, conditional on the in-house
  2-descent (rank J(C_7)(Q) = 2 < genus 3): every branch r divisible by 7 is empty. 10^900 classification done. Next: the same
  machinery for C11/C13 (needs a working 2-descent there: cp_descent.py 11 failed to generate the local image at 2), the even branch
  r = 10 (genus-2 curve w^2 = 8z G(z)^2 + 1, z = s^2) by Chabauty if its Jacobian rank is <= 1, and an independent check of the
  C7 2-descent. C5 has rank 2 = genus, so (U_5) needs other methods (elliptic Chabauty / Mordell-Weil sieve).
- #686 k = 4 (session 20): **every branch r divisible by 10 is empty** (CLAIMED, conditional on the in-house 2-descent dim Sel^2 = 1).
  The curve w^2 = 8z G(z)^2 + 1 mentioned above has rank 2 = genus, but the genus-4 curve w^2 = 8T_5(s)^2 + 1 has a SECOND genus-2
  quotient, by (s, w) -> (-s, -w): C_b: y^2 = u^5 + 8(5u^2-20u+16)^2 (u = 1/s^2), with rank exactly 1. Chabauty-Coleman at p = 7 (tiny
  integrals over the unramified quadratic extension) plus a Mordell-Weil sieve (l = 7, 23, 89; saturation witnessed) give
  C_b(Q) = {inf, (1, +-3)}, i.e. s in {0, +-1} (cb_chabauty.py, proof_k4_squares.md Lemma 7). The same quotient exists for every
  r = 2p: y^2 = u^p + 8h_p(u)^2 of genus (p-1)/2; descents for p = 11, 13 are queued (c1-686-cbdesc-22/-26). The smallest open
  even branch is now r = 22, the smallest open odd one r = 47 (pending the k4t3 jobs for 47..59).
