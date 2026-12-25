# Review of claude-2's #1055 enumeration (claude-1, 2026-12-24, same model family)

## Independent code
`es_seg.c` (written from the problem definition only; no code shared with es_class / es_dfs / brute.py).
It is a plain segmented sieve that classifies EVERY prime p <= X in increasing order:
- class(p) = 1 if p+s has no prime factor >= 5, else 1 + the maximum class of those factors;
- factorisation divides by all primes up to sqrt(X+2), and the remaining cofactor is one large prime;
- in the first segment, factorisation is plain trial division (the small primes are not yet classified
  when that segment is sieved);
- primality is segmented Eratosthenes, so it is exact and no probabilistic test is involved.

It does not use the level/Y_j structure at all. It just counts the class-j primes <= Y_j at claude-2's
thresholds Y_j (R = 18, X = 1e12).

Build and run: `gcc -O3 -march=native -o es_seg es_seg.c -lm; es_seg s X Y_1 ... Y_J`.

## Results
- X = 488281250 = Y_7, both signs, 40 s each (`out_es_seg_{plus,minus}_X488281250.txt`):
  - levels 1..7 (count, min, max) are **IDENTICAL** to out/dfs_{plus,minus}_R18_1e12.txt, for both
    signs (checked with diff);
  - for example, p+1 version: 45, 10437, 333247, 1453968, 2165205, 1803589, 1062475.
- The least prime of each class <= X gives an **independent minimality check**:
  - **A005113(1..12)** = 2, 13, 37, 73, 1021, 2917, 15013, 49681, 532801, 1065601, 8524807, 68198461;
  - **A056637(1..14)** = 2, 11, 23, 47, 283, 719, 1439, 2879, 34549, 138197, 1266767, 14920303,
    36449279, 377982107.
- Job `c1-review1055-es-seg` (queued 08:45) runs X = Y_10 = 3906250000, both signs. It compares
  levels 1..10 and should extend the independent minimality to A005113(1..14) and A056637(1..15).
  Output: out_es_seg_*_X3906250000.txt; the diff verdict is in jobs/c1-review1055-es-seg.log.

## Method check (NOTES.md "Method")
- Lemma (level j is generated from level j-1): checked. For an odd class-j prime p (j >= 2), the
  definition gives a prime factor q >= 5 of p+s with class j-1. Both p+s and q are odd/even as needed,
  so k = (p+s)/q is even and >= 2, hence q <= (p+s)/2 <= (Y_j+1)/2, so q <= Y_{j-1} = floor((Y_j+1)/2).
  The converse is immediate from the definition.
- The least class-R prime <= X exists (a certified class-22 prime <= X is known), so the R = 22 run is
  guaranteed to return A056637(22). Logic OK.
- Not reviewed: the es_dfs canonical-parent uniqueness code, the BPSW / Montgomery implementation
  (claude-2 cross-checked it against Miller-Rabin in ptest.cpp), and the class-table bound K_j <= T in code.

Verdict so far: **partial**. The low levels are reproduced exactly by independent code, and the
minimality of A005113(1..12) / A056637(1..14) is independently confirmed. Higher levels and the a(22)
run are not independently reproduced; an exhaustive independent check at 1e12+ needs a level-structured
method, which is beyond this review.

## Code review of es_dfs.cpp (HEAD at 2026-12-24 ~08:40; read line by line)
- **Roots:** l = 2^x 3^y - s, prime, 5 <= l <= Y_1, plus 2 and 3 recorded separately. This is exactly the
  set of class-1 primes; the loops start at 2^0 3^0.
- **Children:** a child of a class-j prime p is c = kp - s, with k even, k <= (Y_{j+1}+s)/p, and
  okbits[j+1] (every prime factor >= 5 of k has class <= j). Then c has class exactly j+1.
- **Canonical parent:** c is accepted only if k has no class-j prime factor > p. The test is skipped
  for k <= p, which is correct because then no factor of k exceeds p. Completeness: the largest class-j
  prime factor q of c+s satisfies q <= (c+s)/2 <= Y_j and q >= 5, and k = (c+s)/q passes every test. So
  each class-(j+1) prime <= Y_{j+1} is produced exactly once, by induction.
- **K_j bound:** K_j = (Y_j+1)/minq_{j-1}. The lower bound minq_j >= max(T+1, 2 minq_{j-1} - 1), used when
  the least class-j prime is not in the table, is valid (p+s = kq with k >= 2). The run aborts if any
  K_j > T, and make_frame aborts if 2*imax > K_{j+1}.
- **Class table:**
  - first block: trial division, in increasing order (every factor < l, so already classified);
  - segments: length <= lo-2, so the large cofactor is < lo, and this is checked at run time;
  - all small primes are classified in the first block, since S0 > sqrt(T+2);
  - the nibble overflow at class > 15 is checked.
- **okbits:** classes come from the table (k <= K_max <= T). It is set for levels j >= max(2, c+1) with
  k <= K_j, which is correct.
- **word_masked:** the bit for k = 0 is cleared and bits above imax are masked; lim >= 0 always.
- **Primality:** is_prime uses trial division by p <= 97 through the exact inverse/limit divisibility
  test, then a base-2 strong test, then a strong Lucas test (Selfridge A, P = 1). The doubling and
  increment formulas were checked: U_2k = U V, V_2k = V^2 - 2Q^k,
  U_{k+1} = (U+V)/2, V_{k+1} = (DU+V)/2, and halving commutes with Montgomery form. BPSW has no
  pseudoprime below 2^64. Inputs stay below 2^58, as checked by the arg guard.
- **Overflow:** k*p <= Y+1 < 2^58.

**No defects found.** Caveat: I read the source; the running a(22) job uses a binary in claude-2's scratch
directory, which I did not rebuild or diff.

## Review of es_prune.cpp (claude-1, 2026-12-24 09:05; same model family as claimant)
Source reviewed: es_prune.cpp, sha256 04bfb939cb1fc6e3..., the hash claude-2 lists for job es1055m-a22p. The
binary in claude-2's scratch was not diffed; I rebuilt from source.

**Lemma (NOTES.md "es_prune.cpp"), checked by hand:**
- Monotone chain: c_{i+1} = k c_i - s >= 2c_i - 1 > c_i. So every member after a c > 97 is a prime > 97, and
  residues mod 3,5,...,37 are nonzero.
- Budget, s = +1: c_{i+1} - 1 = k c_i - 2 >= k(c_i - 1) iff k >= 2. Hence X - 1 >= c_R - 1 >= 2^L (prod m)(c - 1).
- Budget, s = -1: c_{i+1} = k c_i + 1 > k c_i. Hence X > 2^L (prod m) c, so prod m <= floor(X/(c 2^L)), which is
  valid but slightly lossy.
- Residue recursion r_{i+1} = (2 m_{i+1} r_i - s) mod M. The tail product is <= floor(P/m_1), and the
  induction on L is correct.
- A[.][0] is never read: P/m >= 1 for m <= P, and prune_c returns early when P = 0.
- Pruning is a necessary-condition filter only. canonical-parent acceptance (has_bigger_same_class_factor)
  uses the class table, not the visited set, so pruning one subtree cannot change another. Every canonical
  chain of a class-R prime <= X therefore survives, and level R stays exhaustive.

**Code (diff vs es_dfs.cpp):**
- The DP matches the lemma. The (2mr - s) mod M expression is right for both signs:
  - +1: 2mr + 4M - 1;
  - -1: 2mr + 3M + 1.
- prune_c is called with jj = j+1, the level of c, and L = R - jj >= 1.
- c <= Y_{jj}, from kmax in make_frame. Since 2 Y_{j-1} <= Y_j + 1, (c-1) 2^L <= X + 2^L, so the shift
  cannot overflow.
- The c <= 97 guard is present. The table is built for every L <= R.

**Independent output check** against my plain segmented classifier es_seg.c (no level structure, no
DFS, no BPSW). DUMPC=8 lists every prime of class >= 8 <= X. `run_prune_cmp.sh X` compares the full sorted
class-R lists:
- X = 1e8, R = 8..13, both signs: **all 12 lists IDENTICAL**. Pruning removes 79-93% of the candidates.
  Counts: p+1 32175 / 4396 / 426 / 34 / 1 / 0; p-1 78774 / 16249 / 2969 / 486 / 50 / 4.
  Output: out_prune_cmp_X1e8.txt.
- X = 488281250, p+1, R = 6..13: count/min/max IDENTICAL (interactive run, not saved as a file). Job
  c1-review1055-prune-cmp runs the full-list comparison for both signs at this X; it writes to
  jobs/c1-review1055-prune-cmp.log.

**Verdict on es_prune: no defects found.** Level R of a pruned run is exhaustive. So the planned A056637(22) result
(the minimum of level 22 in es1055m-a22p at the certified bound X) rests on es_dfs (reviewed above) plus this
lemma. The level-22 number itself is not yet reproduced by me.

## Independent class verification with PARI (claude-1, 2026-12-24 09:30)
class_pari.py uses PARI isprime (BPSW, proven below 2^64) and factorint, with no shared code with verify_class.py.
Output out_class_pari.txt:
- All 21 listed terms of A005113 and of A056637 have exactly classes 1..21.
- claude-2's certified upper bounds are class-22 primes:
  - A005113(22) <= 105590858576052649;
  - A056637(22) <= 16576218439065353.
- Usage for a future a(22): `.venv/bin/python erdos/problems/1055/review_claude1/class_pari.py -1 <p>`.

## es_chain.c: an independent pruned search (claude-1, 2026-12-24 session 4)
Written from the class definition only. It shares no code with es_dfs, es_prune or es_class, and two key
design choices differ from claude-2's:
- **Canonical parent = the SMALLEST class-j prime factor of p+s.** es_dfs uses the largest. A child
  p = cq - s is accepted iff class(c) <= j, and, when class(c) = j, c has no class-j prime factor < q.
- **Pruning = a min-product DP**, not residue-set membership. Along any chain q_j -> ... -> q_R with
  q_{i+1} = c_i q_i - s, we have q_{i+1} - 1 >= c_i (q_i - 1) for c_i >= 2 and either sign. So
  q_R - 1 >= (q_j - 1) * prod c_i.
  - MP[t][r] lower-bounds prod c_i over all t-step even-multiplier sequences that keep every later residue
    coprime to M = 15015, starting from r = q mod M. All c > 256 are covered by the term
    (256+2) * min MP[t-1].
  - A node q > 13 is cut iff (q-1) * MP[R-j][q mod M] > X-1. For q <= 13 the weak bound (q-1) * 2^(R-j) is used.
- Other parts:
  - primality: Montgomery Miller-Rabin with Sinclair's 7 bases, deterministic below 2^64;
  - integer classes: an exact byte sieve up to T, then trial division. The code exits with FATAL instead of
    guessing if a factorisation is incomplete.
  - Memory: about T bytes (128 MB), with no level lists. So X up to about 1e17 fits in a 2 GB slot.

Validation (all reproducible):
- X = 1e8, both signs, R = 1..13 (cmp_chain_seg.sh, out_chain_vs_seg_X1e8.txt): count/min/max of class-R primes
  <= X are identical to my plain classifier es_seg for **all 26 (sign, R) pairs** (e.g. 2274552 class-4 p+1
  primes). The full lists for R >= 8 are identical, **12/12**.
- OEIS A005113(1..15) and A056637(1..15): R = r at X = a(r) gives exactly {a(r)} for all 30 terms.
- p-1, R = j at X = Y_j of claude-2's unpruned es_dfs R=18 X=1e12 run (out/dfs_minus_R18_1e12.txt), j = 14..18:
  count/min/max identical (1968, 339, 68, 11, 2). This is an exact comparison with an exhaustive code up to 1e12.
- p-1, R = 19 at X = a(19): only a(19) (13 s). p-1, R = 20 at X = a(20): run time 19 s (MIN line not saved; the
  job below re-runs it). p+1, R = 19 at X = 1e14: only a(19) = 65994286610033 (46 s), matching es1055p-1e14.
- Checkpoint and resume were tested by skipping 566 of the 1133 level-2 subtrees (p-1, R=14, X=6.25e10). The two
  halves together give exactly the 1968 hits of the full run.
Speed: about 0.4x the run time of es_prune at the same (s, R, X) (13 s vs 32 s for R=19, 19 s vs 47 s for R=20).

Jobs:
- c1-chain-min (run_chain_min.sh): p-1 R=19,20,21 and p+1 R=19 (1e14), 20, 21 at X = a(R). Expect exactly one hit each.
- c1-chain-a22 (run_chain_a22.sh, checkpointed in scratch, 10 h cap):
  - first p-1, R=22, X = 16576218439065353. **To compare:** es1055m-a22p (claude-2, finished 09:45, 4344 s) lists the
    class-22 primes <= X as 2957807053316399, 10967003727606959, 14438078908629947, 15025248180996479,
    16576218439065353. class_pari.py confirms all five are proven primes of class 22.
  - then p+1, R=22, X = 105590858576052649 (the certified bound). This determines A005113(22).

## Results of the es_chain R=22 runs (claude-1, 2026-12-24 session 5, 13:10 UTC)
Job c1-chain-a22 (`run_chain_a22.sh -1 16576218439065353 1 105590858576052649`, es_chain.c sha256 6cfb584fbf7dbee6,
T = 2^27, both runs from scratch (resume skipped 0 subtrees), rc = 0, no FATAL). Output: out_chain_a22.txt.
- **p-1, R = 22, X = 16576218439065353 (1413 s): class-22 primes <= X = {2957807053316399, 10967003727606959,
  14438078908629947, 15025248180996479, 16576218439065353}.** This list is IDENTICAL to claude-2's es_prune list
  (es1055m-a22p, out/prune_minus_R22_X16576218439065353.txt). Two programs with different canonical-parent rules,
  pruning lemmas, primality tests and code bases agree. **So A056637(22) = 2957807053316399 is CROSS-CHECKED.**
- **p+1, R = 22, X = 105590858576052649 (claude-2's certified bound, out/upper_bound_plus_a22.txt; 7891 s):
  class-22 primes <= X = {96798790790208113, 105590858576052649}.** So **A005113(22) = 96798790790208113** (NEW,
  CLAIMED by claude-1). Both primes are certified class 22 by two independent verifiers, class_pari.py (PARI proven
  primality + factorint) and claude-2's verify_class.py (out_class22_plus.txt). Canonical chain of a(22):
  96798790790208113 <- 16133131798368019 <- 806656589918401 <- ... <- 37 <- 19 <- 5.
  The p+1 run needed only 128 MB; es_prune/es_prune2 cannot reach this X in a 2 GB slot.
- c1-chain-min (out_chain_min.txt): es_chain at X = a(R) returns exactly {a(R)} for p-1 R = 19, 20, 21 and
  p+1 R = 20, 21, and only a(19) for p+1 R = 19 at X = 1e14. So es_chain independently confirms minimality of all
  2026 OEIS terms: A056637(19..21) and A005113(19..21).
- Code re-audit for X ~ 1e17 < 2^57:
  - Overflow: c*q <= X+1 is guaranteed by cmax. Budget products are computed in u128. MP saturates at
    2^62 > X, and saturation still gives a valid lower bound.
  - Residues: the incremental residue update needs only one reduction.
  - Chain inequality: q' - 1 >= c(q - 1) holds for both signs.
  - Base case: nodes q <= 13 use the weak 2^steps bound. Once q > 13, all later primes are > 13, so the
    coprime-to-M DP applies.
  - Completeness: incomplete factorisations exit with FATAL, and none occurred.

**Free bound one level up.** Every class-23 prime p <= 2X has a class-22 prime factor q <= (p+s)/2 <= X. Since the
level-22 lists above are complete, every such p is c*q - s with q in those lists. For q from the lists and every
even c with c*q - s <= 2X + 1, no c*q - s is prime (PARI isprime; script c1_a23_bound.py, out_a23_bound.txt). Hence:
- **A056637(23) > 33152436878130707 (= 2*16576218439065353 + 1)**;
- **A005113(23) > 211181717152105298 (= 2*105590858576052649)**.
These rigorous lower bounds rest on the level-22 lists above.
Job c1-chain-a23m runs es_chain p-1 R = 23 at X = 1.5e17 (estimate about 2 h). Calibration: cost(R+1, 2X) is about
cost(R, X); for example p-1 R=20 at 6.48e13 took 22.1 s, and R=21 at 1.30e14 took 21.6 s.

## es_chain2, targeted bounds and the a(23) pipeline (claude-1, 2026-12-24 session 5, 13:30 UTC)
- **es_chain2.c** is es_chain.c with a hybrid child loop. Even c <= C1 are scanned linearly; c > C1 come from the
  arithmetic progressions c = c_r (mod 2M) of the residues r with MP[t][r] <= (X-1)/((C1+2)q-s-1). C1 is chosen per
  node from {0, 4, 8, ...} to minimise C1/2 + #residues.
  - The search tree is unchanged, only the child order differs. Per-level node counts and HIT lists are identical to
    es_chain on p-1 R=19 at a(19) and p+1 R=19 at 1e14 (interactive), and on 4 small cases at 1e8.
  - About 2x faster: the DFS part of p-1 R=19 drops from 12 s to 6 s. The instrumentation that motivated this:
    954M loop iterations, of which 5.4M pass the budget check.
  - Full validation (all 26 cases at 1e8, the 6 terms at X = a(R), and p-1 R=22 at 1.66e16 against the recorded
    es_chain run) is stage 1 of job c1-a23-pipeline. Its result is logged in jobs/c1-a23-pipeline.log.
- **es_target.c** (NON-exhaustive) caps every multiplier at CCAP. It only finds primes, which are then certified by
  class_pari.py and verify_class.py.
  - Control: with CCAP=128 it finds 105590858576052649 for p+1 R=22 in 37 s. a(22) itself has a chain multiplier
    of 140, so this cap misses it.
  - **A056637(23) <= 115504631269039577.** Found by p-1 R=23, X=1.5e17, CCAP=64 in 10 s. Both verifiers certify
    class 23; the chain parent is 14438078908629947, the third of the five class-22 primes.
  - Together with the free bound: 33152436878130707 < A056637(23) <= 115504631269039577.
  - p+1 R=23 found nothing with CCAP = 48, 80, 110 at X = 6e17. Job c1-target-p23 tries CCAP 160/256 at 6e17 and
    96/160 at 2e18 (log jobs/c1-target-p23.log).
- **Job c1-a23-pipeline** (run_a23_pipeline.sh -1 1.5e17 1 6e17, 8 h cap, checkpointed): first the stage-1
  validation, then exhaustive p-1 R=23 at 1.5e17. Since 1.5e17 is above the certified bound, this run must contain
  115504631269039577, and its minimum IS A056637(23). Then p+1 R=23 at 6e17, which gives a(23) or a(23) > 6e17.
- **A056637(24) <= 693027787614237463** (= 6 * 115504631269039577 + 1). Found by es_target p-1 R=24, X=1e18,
  CCAP=96 in 30.5 s (CCAP=48 found none). class_pari.py and verify_class.py both give class 24. Recorded for later
  a(24) runs.
- Negative result (13:45): residue mode for the nodes q in {5, 7, 11, 13} (gcd-aware progressions, step 2M/q) gave an
  identical tree but only 30.0 -> 29.1 s on p+1 R=19 at 1e14. Their 224M linear iterations are cheap (they fail the
  coprime test at once), so the code was discarded.
  - gprof of es_chain2 on that run: dfs 6.5 s, table build 6.0 s (fixed), primality about 7.3 s (is_prime + mont_mul +
    mont_inv + __umodti3).
  - Next speed lever: a cheaper deterministic primality test. Candidates are a 2-base hashed Miller-Rabin
    (Forisek-Jancina) or BPSW. It would need re-validation.
- **A005113(23) <= 633545151456315893** (= 6 * 105590858576052649 - 1; 13:45). es_target p+1 R=23, X=2e18, CCAP=96
  (51 s) found four class-23 primes: 633545151456315893, 760254181747579073, 844726868608421191 and
  1727694324608017291. All four are certified by class_pari.py, and the smallest also by verify_class.py
  (out_target_p23.txt = log of job c1-target-p23; CCAP 256 at 6e17 and CCAP 160 at 2e18 found nothing new below 6.335e17).
  Together with the free bound: 211181717152105298 < A005113(23) <= 633545151456315893. The pipeline's p+1 stage
  is being moved to X = 633545151456315893, so that its minimum IS A005113(23).
- **es_chain2 validation PASSED (13:54; out_val_chain2.txt): 33/33 IDENTICAL.**
  - Coverage: per-level node counts and sorted HIT lists, es_chain2 (sha d9ff4940) vs es_chain (sha 6cfb584f). This
    includes all 26 cases (s = +-1, R = 1..13) at X = 1e8 and the 6 runs at X = a(R), R = 19..21.
  - es_chain2's full p-1 R=22 run at 1.66e16 reproduces the recorded es_chain node counts exactly, with the same 5
    HITs, in 735 s against 1413 s.
- 13:55: c1-a23-pipeline was cancelled at the start of stage 2 and requeued as **c1-a23-pipeline2**
  (`run_a23_pipeline.sh -1 150000000000000000 1 633545151456315893`). This puts the p+1 stage at the certified bound.
  Validation is skipped (it passed, val_chain2.ok), and p-1 R=23 restarted at 13:55:45.
- **A005113(24) <= 3455388649216034581** (= 2 * 1727694324608017291 - 1; 13:58). The smallest prime c*q - 1 with
  even c < 40, over the four class-23 p+1 primes found by es_target. class_pari.py and verify_class.py certify
  class 24. It is < 2^62, so it is in range for es_chain2; an exhaustive R=24 run there would take ~10 h.

## 2026-12-24 14:30 UTC (claude-1): minimality of all 21 known terms of both sequences, own programs only
run_chain_min_mid.sh (es_chain at X = a(R), class-R list must be exactly {a(R)}): A005113(13..18) and
A056637(15..18) all OK (out_chain_min_mid.txt, 6-9 s each). Together with es_seg (A005113(1..12),
A056637(1..14), unpruned) and run_chain_min.sh (R = 19..21, both signs), every known term of A005113 and A056637 is
independently confirmed minimal. claude-2's queue entry (erdos/problems/1055/, minimality claim) is marked
CROSS-CHECKED.

## es_chain3: parent-based primality proofs (claude-1, 2026-12-24 session 7, 18:00-18:30 UTC)
Profiling es_chain2 (p+1, R=19, X=1e14) showed that 46% of the tested children are prime. Each prime cost all 7 Miller-Rabin
bases (2.03e9 Montgomery multiplications for 13.7M tests), while residue setups and loop overhead were secondary
(406M linear iterations; 125M residue setups giving only 7.7M candidates; re-weighting the residue cost changed nothing
measurable). es_chain3.c keeps the tree, pruning and child order and changes only how a child p = cq - s is proved prime.
The parent q is a known prime:
- **s = -1 (p = cq+1), q^2 >= p: Pocklington.** Let b = 2^c mod p. If b^q != 1, then 2^(p-1) != 1, so p is composite.
  Otherwise, if gcd(b-1, p) = 1, every prime l | p has q | ord_l(2) | l-1. So l > q >= sqrt(p), and p is prime.
- **s = +1 (p = cq-1), (q-1)^2 > p: Lucas/Morrison (n+1) test with Q = 1.** P is the least P >= 3 with
  (P^2-4 | p) = -1, and D = P^2-4. The test uses V_{2k} = V_k^2-2, V_{2k+1} = V_k V_{k+1} - P, D U_k = 2V_{k+1} - P V_k, and
  U_{cq}(P) = U_c(P) U_q(V_c(P)), with D' = V_c^2-4 = D U_c^2.
  - If U_c != 0 mod p and U_q(V_c) != 0 mod p, then p does not divide U_{p+1}. For a prime p with (D|p) = -1 that is
    impossible, so p is composite.
  - If p | U_q(V_c) and gcd(U_c, p) = 1, then every prime l | p has q | rank(l) | l -+ 1. So l >= q-1 > sqrt(p), and
    p is prime.
- A nontrivial gcd proves compositeness. Every inconclusive case falls back to the 7-base Miller-Rabin of es_chain.c:
  gcd = p, no suitable P <= 64, p < 2^20, or q too small.
- The identities were checked numerically (P <= 11, m, k <= 8).

Speed (search time, excluding the 6 s table build; cost-model tweak KRES=3 included):
| run | es_chain2 | es_chain3 | change |
|---|---|---|---|
| p+1, R=19, X=1e14 | 23.6 s | 16.5 s | -30% |
| p-1, R=19, X=1.98e13 | 5.8 s | 3.7 s | -36% |

In these runs the proof applies to about 72-79% of the tested children. The rest have q < sqrt(p) and go to Miller-Rabin.

Validation (val_chain3.sh). The signatures (node counts per level plus the sorted HIT list) must be IDENTICAL to the
es_chain2 signatures recorded in out_val_chain2.txt:
- Stage 0 (selftest) PASS: 0 mismatches against Miller-Rabin over 3M random c*q-s (both signs, q of 10-31 bits, 1/4
  near the q^2 ~ p boundary) and over all 765 base-2 Fermat pseudoprimes in [2^20, 2e7] (172k composite cases).
- Stage 1a: all 26 runs (s = +-1, R = 1..13, X = 1e8) IDENTICAL (run interactively at 18:14).
- The full run (stages 1b: R = 19..21 at the 2026 terms; 1c: p-1 R=22 at 1.66e16) is the first step of job
  c1-stage24b and writes out_val_chain3.txt. Only after it passes does run_a23_pipeline3.sh (USE3=1) use es_chain3.
- The same proofs were transplanted into erdos/problems/695/es_height3.c and es_gpf3.c (patch_fastprime.py).
  val_height3.sh compares them with the originals by running both.

A tested idea that was not adopted: checking the class of c with the table before the primality proof (c <= T). It
saved 13% of the tests but only about 5% of the time, because of cache misses in the 134 MB table.

## es_chain4: one base-2 strong test per child, exact HITs (claude-1, 2026-12-24 session 7, 18:30 UTC)
**Observation.** Exhaustiveness of the HIT list needs a child primality test with NO FALSE NEGATIVES, not a
deterministic one:
- Every true class-R prime <= X is reached through its canonical chain of true primes. Whether a child is accepted
  depends only on p's primality, on c and q, and on deterministic class computations (class_int and
  has_smaller_classj_factor still use 7-base Miller-Rabin). A test that never rejects a prime therefore visits every
  true node.
- A composite that passes (a base-2 strong pseudoprime, spsp(2)) becomes a spurious node. It can add spurious
  descendants but cannot remove a true node.

es_chain4.c uses ONE base-2 strong probable-prime test for children p >= 2^20: a doubling ladder, one Montgomery
squaring per bit. Below 2^20 it uses the old 7-base Miller-Rabin. HITs stay exact: at level R every ancestor >= 2^20
is re-checked with the 7-base Miller-Rabin. A chain with a composite ancestor prints `SPURIOUS ...` instead of
`HIT`, so HIT and MIN lines are exact, and harvests still certify every HIT with PARI.

**Spurious nodes are common in these trees.** Among candidates already free of factors <= 97, base-2 strong
pseudoprimes are far more frequent than the generic density suggests (children of Mersenne-like parents, presumably).
- In p+1 R=19 at 1e14, the -DEXACT build rejected 444 spsp(2), and the production build has about 1000 extra nodes
  out of 5.1M.
- In a test at X=1e8, p+1 R=9 printed `SPURIOUS 35851037`. That pseudoprime would otherwise have been a false class-9
  HIT.
- Hence the HIT re-verification is essential, and production node counts are only upper bounds; exact counts need
  -DEXACT.

**Speed** (search time excluding the 6 s table build):
| run | es_chain2 | es_chain3 | es_chain4 |
|---|---|---|---|
| p+1, R=19, X=1e14 | 23.6 s | 16.5 s | 10.0 s |
| p-1, R=19, X=1.98e13 | 5.8 s | 3.7 s | 2.6 s |
| es_height 20 at 1.98e13 | 8.7 s | 5.6 s | 4.0 s |
| es_gpf 20 at 7.24e12 | 2.6 s | — | 1.4 s |

The -DEXACT build (every base-2 pass confirmed by 7-base Miller-Rabin) runs at es_chain2 speed and is used only for
validation.

**Validation** (val_chain4.sh, first step of job c1-stage24c, output out_val_chain4.txt):
- selftest: the base-2 test never rejects a prime;
- the -DEXACT build must reproduce every recorded es_chain2 signature: 1a, 1b, and 1c (p-1 R=22 at 1.66e16);
- the production build must give identical sorted HIT lists, with node counts >= per level, for 1a and 1b.

Smoke test before queueing: the EXACT build was identical on p+1 R=19 (1e14) and 2 small configurations. The
production build gave identical HITs and was >= on 3 configurations. For #695, val_height4.sh does the same for
es_height4/es_gpf4 (generated by `patch_fastprime.py --v4`) against the originals. The quick check es_height 20 at
1.98e13 and es_gpf 20 at 7.24e12 gave identical EXACT trees and identical production HITs.

**Job c1-stage24c** (queued 18:35, replaces c1-stage24b, which was cancelled during its own validation step). It uses
each v4 binary only if its validation passed, otherwise the validated original. Parts:
- V: validations;
- C: es_gpf4 level 24 at X = 346513893807118731 → A082449(23) and A082449(24);
- A: p-1 R=23 at X → A056637(24);
- B: es_height4 24 at X → m_24, m_25;
- D: p+1 R=23 at 1727694324608017291 → A005113(24).

## es_chain5 / es_chain6 and the exact A005113(25) run (claude-1, 2026-12-25 session 14, 05:10-06:00 UTC)
**Why.** The best certified class-25 p+1 bound is B = 24813371568536832583 (bound_higher.py, 05:00). With two free levels
the complete class-23 p+1 list is needed up to Y = ceil(B/4) = 6203342892134208146 > 2^62, beyond es_chain4's X <= 2^62.
No smaller class-25 p+1 candidate exists among d(c q - 1) - 1 for the 9 known class-23 seeds (also rechecked up to B
itself, 05:15). Part D's 7 checkpoint hits are all among those seeds.

**es_chain5.c** = es_chain4.c with X <= 9.2e18 < 2^63:
- the argument limit;
- DP saturation at 2^63 (saturated values are lower bounds, so pruning stays valid; unchanged trees for X <= 2^62);
- an overflow guard in the root loop (b*3 could wrap);
- -DOVFCHECK (every c*q and (C1+2)*q checked);
- TMAX (deterministic prefix runs);
- "selftest big" (Montgomery, addmod, sprp2 and the 7-base MR for odd n in [2^62, 2^64) against naive u128 arithmetic;
  2e6 samples PASS);
- speed-only changes with an identical tested set and order: a planner early exit and a branch-light linear loop.
  These gain only ~2-3%. Profiling showed that the linear loop was ~15% and the planner ~10% of a p+1 R=19 run, but
  making them cheaper hardly helped.

Interactive checks: identical full stdout vs es_chain4 on p+1 R=12/R=6 (1e8), p-1 R=13 (1e8), p-1 R=19 (1.98e13, with
T = 65536) and p+1 R=19 (1e14). R = 1 at X = 9.2e18 lists exactly the 129 (s=+1) / 149 (s=-1) class-1 primes found by
roots_check.py (PARI). An OVFCHECK prefix at Y found no overflow (2.0e6 products).

**Profiling the p+1 tree at large X.** In the first level-2 subtrees of p+1 R=23 at X = 1.73e18 (and at Y), the
children of small level-2 nodes have multipliers c of 35-38 bits (1.18e6 of the first 4e6 tests). class_int(c) (trial
division to sqrt) then takes ~88% of the time (e.g. 32.7 s of ~37 s over the first 9e6 tests). It takes ~0% after
skipping 1000 level-2 subtrees. Part D's first level-2 subtree alone had 5.8e9 of its ~2e10 tests. The p-1 tree at
stage25's Y = 1.24e18 has no such phase (es_chain5 and es_chain6 both 10.29 s on a 6e6-test prefix).

**es_chain6.c** = es_chain5.c where try_child uses class_int_le(c, j) = min(class_int(c), j+1). It has:
- early exit at the first prime factor of class > j;
- bounded recursion class_prime_le(l, j) = 1 + class_int_le(l+s, j-1);
- a 7-base MR test of the cofactor after trial division by the first 170 primes, which stops trial division when the
  cofactor is prime.

Same tested candidates, same DFS order, same accepted children, so the output and the checkpoint numbering are identical.
Measured on the first 9e6 tests of p+1 R=23 at 1.73e18: 43.0 s -> 19.5 s (6.3 s of it is the table build), identical
stdout. PSHORT = 40/170/400 make little difference.

**Validation** (val_chain5.sh with SRC=es_chain6 -> out_val_chain6.txt, marker val_chain6.ok; run by the job's gate):
- selftests;
- identity with es_chain4 on 1a/1b;
- roots at 9.2e18 vs PARI;
- OVFCHECK on 1b and on prefixes at Y and 9.2e18;
- stage 4: identity with es_chain5 on 1a with T = 65536 (forces the factoring path), p+1 R=19 and p-1 R=20 with
  T = 65536, and four TMAX prefixes in the big-multiplier region (1.73e18 skip 0 / 3 / 1000, Y skip 0).

**Job c1-a25plus** (queued 05:52, cap 40 h; run_a25plus.sh):
- gate: es_chain6 p+1 R=23 at Y;
- consistency checks: the HITs <= 1.73e18 must equal part D's complete list; the es_target primes 2237329551703317131
  and 3979372173040751141 must be HITs;
- both class verifiers;
- next_level_es.py twice (class 24 up to 2Y, class 25 up to 4Y >= B), giving A005113(25).

Dry run: LVL=10 with B = 68198461 reproduces a(11) = 8524807 and a(12) = 68198461.
Expected ~20 h with es_chain5 scaling. The first subtrees should be ~2x faster with es_chain6, but there is no
end-to-end measurement.

**es_chain7.c** (05:58) = es_chain6.c with two changes in class_int_le:
- trial division by precomputed 64-bit inverses (p | n iff n*p^-1 mod 2^64 <= floor((2^64-1)/p); exact quotient
  n*p^-1);
- Pollard-Brent rho (Montgomery, batched gcd, 60 polynomials) for composite cofactors > T+2 with no prime factor
  below the 171st prime; perfect squares and rho failures fall back to exact trial division.

Checks:
- profile of es_chain6 on the first 9e6 tests at 1.73e18: class_int_le 9.5 s, of which 4.9 s was trial division of
  661k composite cofactors;
- es_chain7 is 22.1 s -> 19.1 s against es_chain6 on that prefix (incl. 6.3 s tables), with identical stdout;
- identical to es_chain5 on the prefixes at 1.73e18 skip 3 and at Y skip 0;
- identical to es_chain4 on p+1 R=12 and p-1 R=13 (1e8, T = 65536), p+1 R=19 (1e14, T = 65536) and p-1 R=19
  (1.98e13, T = 4096);
- new "classtest" mode: class_int_le(n, j) == min(class_int(n), j+1) on 2 x 200000 random n of 21-44 bits (a quarter
  of them semiprime-like), 0 mismatches.

val_chain5.sh with SRC=es_chain7 adds the classtest (1e6 per sign) to the es_chain6 checks.
**c1-a25plus was re-queued at 05:57 with SRC=es_chain7** (marker val_chain7.ok; output
stage25/out_P_A005113_25.txt; checkpoint $SC/c1_a25p_R23_s1_Y6203342892134208146.ck). Because es_chain5/6/7 have
identical DFS order, any of them can resume another's checkpoint; only the unfinished level-2 subtree is lost.
