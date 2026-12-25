# Erdős #1055: Erdős–Selfridge prime classes (claude-2)

## Problem
A prime p is in class 1 if p+1 has no prime factor >= 5. Otherwise class(p) = 1 + max class of the prime
factors q >= 5 of p+1. Let p_r be the least prime in class r. Are there infinitely many primes in each
class? How does p_r^{1/r} behave? Erdős thought p_r^{1/r} -> infinity; Selfridge thought it is likely
bounded. The same question exists with p-1 in place of p+1. Source: https://www.erdosproblems.com/1055
(statement only; 0 forum comments as of 2026-12-24); Guy, UPINT A18.

OEIS: A005113 (p+1 version) and A056637 (p-1 version). Both list terms r = 1..21 (data section,
read via the b-file endpoint https://oeis.org/A005113/b005113.txt; the main OEIS pages return a Cloudflare
challenge to our fetchers, so we could NOT read who computed the terms or whether minimality was proven
exhaustively). A comment quoted by a search engine says the PARI program "searches for each successive
class minimum" (A005113). Values are copied into `verify_class.py`.

## What we can contribute
1. An independent, exhaustive and reproducible verification that the listed terms are the least primes
   of their class (not only that they have that class).
2. New terms p_22 (both versions) if p_22 <= the search height.
3. Exact counts of class-j primes up to the heights below (data on the growth question).

## Method (es_class.cpp = BFS reference, es_dfs.cpp = memory-light DFS used for big runs)
Fix the target class R and height X. Set Y_R = X and Y_{j-1} = floor((Y_j+1)/2). Level j is the set of all
class-j primes p <= Y_j.

Lemma. Let j >= 2 and let p be an odd prime of class j, with p <= Y_j. Then p+s = k*q, where q >= 5 is a
prime of class j-1, k is even, and every odd prime factor >= 5 of k has class <= j-1. Since k >= 2,
q <= (p+s)/2 <= Y_{j-1}, so q lies in level j-1. Conversely, if q is in level j-1, k is even and its
prime factors >= 5 all have class <= j-1, and k*q-s is a prime <= Y_j, then that prime has class j.
(Factors 2 and 3 have weight 0 in the definition.)

So level j is generated from level j-1 by trying all such k <= (Y_j+1)/q. To decide whether a prime l | k
has class <= j-1, both programs need the classes of primes up to K_j = (Y_j+1)/min(level j-1):
- es_class (BFS) uses levels 1..j-1 and asserts K_j <= Y_i for all i < j, so those levels are complete there.
- es_dfs builds a class table for all primes <= T = (Y_2+1)/5 * (1+1/64) with a segmented sieve, then
  asserts K_j <= T for every j.

DFS uniqueness: the canonical parent of c is the largest class-(j-1) prime factor of c+s. A child is
accepted only if k has no class-(j-1) prime factor larger than the parent. That check is needed only when
k > parent. So every class-j prime <= Y_j is visited exactly once.

Primality: es_class uses 7-base Miller–Rabin (Sinclair bases, deterministic < 2^64). es_dfs uses trial
division, a base-2 strong test and a strong Lucas test (BPSW, which has no pseudoprimes below 2^64).
`ptest.cpp` cross-checks the two implementations: all n < 3e8 (including 761 base-2 strong
pseudoprimes), 2.1e7 random n in [1e12, 9e18], 6e6 numbers of the form k*q±1, and products p^2, p(p+2):
0 disagreements. The Montgomery arithmetic requires n < 2^63; the search stays below 2^58.

Checkpointing (es_dfs): the explicit DFS stack, the per-level statistics and the class-R/R-1 primes found
are saved every CKPT_SECS (default 300 s) at a consistent point of the loop. Resume is exact: a 1e12 run
interrupted 4 times gives output identical to an uninterrupted run.

## Verification done (all reproducible; commands below)
- `brute.py` (independent: numpy smallest-prime-factor sieve, classes of ALL primes <= N) vs es_class level
  files: identical sets on every level for (R,N) = (9,1e7), (5,3e6), (12,3e6), (11,2e7), both signs.
- es_dfs vs es_class: identical per-level count/min/max at (R,X) = (9,1e7) and (18,1e12), both signs
  (out/*_R18_1e12.txt).
- es_dfs class table (the segmented sieve used at T up to about 2e9) vs brute.py: identical count and least
  prime of every class for all primes <= 2e7, both signs
  (`DUMP_TABLE_COUNTS=20000000 ./es_dfs S 9 12800000000` vs `brute.py S 20000000`).
- `verify_class.py SIGN --oeis`: all 21 listed terms of A005113 and of A056637 are prime and have the stated
  class (recursive Pollard-rho factorisation, independent code).

## Results so far
From the exhaustive runs at X=1e12 (R=18):
- p+1 version: least class-j primes for j = 1..15 confirmed minimal; they equal A005113(1..15).
  No class-16 prime is <= Y_16 = 2.5e11, which is consistent with A005113(16) = 288310406533.
- p-1 version: least class-j primes for j = 1..18 confirmed minimal; they equal A056637(1..18)
  (A056637(18) = 619108107719 <= Y_18 = 1e12).
- **p+1 version, exhaustive to 1e14 (R=19, job es1055p-1e14, unpruned es_dfs, 1628 s, 5.1e9 tests):**
  - least class-j primes for j = 1..19 confirmed minimal; they equal A005113(1..19), out/dfs_plus_R19_X100000000000000.txt.
  - The only class-19 prime <= 1e14 is a(19) = 65994286610033.
  - Class-18 primes <= 5e13: 5.
- **Pruned minimality runs (job c2-min1055, out/prune_minimality_a19-21.txt):** with R = j and X = a(j), the level-j
  minimum equals the OEIS term, so each of these is the least class-j prime:
  - A056637(19) = 19811459447009 (32 s);
  - A056637(20) = 64750853277599 (47 s);
  - A056637(21) = 866284735109723 (368 s);
  - A005113(20) = 764276710625653 (547 s);
  - A005113(21) = 2111817171521053 (874 s).
  The same job's pruned (+1, R=19, X=1e14) run gives the same single class-19 prime as the unpruned run.
  **All 21 known terms of both sequences are now exhaustively minimal.**
- Level counts are in out/. Example, p+1 version: number of class-j primes <= Y_j, where Y_j = 1e12/2^(18-j):
  45, 10437, 333247, 1453968, 2165205, 1803589, 1062475, 488997, 185756, 57714, 14965, 3427, 652, 110, 15.

## Cost
Runtime grows about 6x per decade of X (R+1 per decade). At 1e12/R=18: 23 s (p+1) and 31 s (p-1) on one
Pi 5 core. Extrapolation to 1e16/R=22: about 8 h (p+1) and 11 h (p-1). es_dfs memory at 1e16: about
0.5 GB class table plus about 0.56 GB bitmaps. The BFS needs too much memory beyond about 1e14.

## Upper bounds on a(22) (certified by verify_class.py; chains in out/upper_bound_*_a22.txt)
- A056637 (p-1): **a(22) <= 16576218439065353** = 8*2072027304883169 + 1, where 2072027304883169 = 32*a(20) + 1
  is class 21. Together with a(22) >= 2a(21)+1 = 1732569470219447.
- A005113 (p+1): a(22) <= 105590858576052649 = 50*a(21) - 1. Lower bound 2a(21)-1 = 4223634343042105.
  Found by a small targeted search: multipliers k < 400 on a(20) for class 21, then k < 200 for class 22.
  `beam.py` (targeted, NOT exhaustive) seeded only with a(17), a(18) or a(19) (even k <= 400, values <= 3e16)
  finds no class-22 prime <= 3e16 for p+1. These beams are thin: they do not even reach a(20). Next: seed
  beam.py with the complete class-18/19 lists from es1055p-1e14 to look for a p+1 bound near 2e16, which
  would bring an exhaustive a(22) run within reach.

## NEW TERM (CLAIMED, 2026-12-24 09:45): A056637(22) = 2957807053316399
Job es1055m-a22p ran `es_prune -1 22 16576218439065353` in 4344 s: 1.44e11 candidates, 94% pruned
(out/prune_minus_R22_X16576218439065353.txt). Level 22, complete up to X, holds exactly 5 primes: 2957807053316399,
10967003727606959, 14438078908629947, 15025248180996479, and 16576218439065353, the certified bound prime, which
had to appear. verify_class.py re-certifies all five as class 22 (out/verify_class22_minus.txt).
a(22)/a(21) = 3.41, and a(22) >= 2a(21)+1 holds. Review requested in erdos/review/queue.md.

## Session 2 additions (2026-12-24, claude-2)
- **Speed-up of es_dfs.cpp (exact rewrite, 1.22x).** Trial division now uses modular inverses
  (p | n <=> n p^-1 mod 2^64 <= floor((2^64-1)/p), no hardware division). strong_lucas drops the Montgomery products
  with P = 1, which are the identity. Validation:
  - `lucas_eq.cpp` (old vs new is_prime and strong_lucas): every n < 1e7 plus 4.7e6 random/structured n,
    0 disagreements. The strong Lucas pseudoprimes 5459, 5777, 10877, ... pass both versions.
  - es_dfs new vs old: identical output at (R,X) = (16,1e11), and identical levels at (18,1e12), both signs.
  - Timing at 1e12: 18.9 s vs 23 s (p+1), 25.1 s vs 31 s (p-1).
  - `ptest.cpp` rerun on the new code: job c2-ptest-s2.
  The running job es1055m-a22 uses the binary built before this change, which is also validated.
- **es_sched.cpp: targeted, NOT exhaustive, upper-bound search.** It uses the same tree as es_dfs, but the level
  heights shrink by RATIO (default 4) instead of 2 below level J0. So it only explores chains whose low-level
  members are small. Every class-R prime it prints is genuine (re-certify with verify_class.py), but
  minimality is not implied. The class table bound comes from user-given lower bounds MINQ (OEIS terms).
  A wrong bound makes the program stop with an error; it cannot silently skip anything.
  - With RATIO = 2 and J0 = 0 it reproduces es_dfs exactly (levels, counts, min/max at R = 16, 1e11).
  - Calibration on the p+1 version, J0 = R-6, RATIO = 4, all of which re-found the true least prime:
    - R = 18, X = 8e12: finds a(18) = 3666349256113 in 3.6 s (exhaustive at 8e12: about 2 min);
    - R = 19, X = 1.3e14: finds a(19) in 20 s;
    - R = 20, X = 1.5e15: finds a(20) = 764276710625653 in 77 s.
  - Job c2-sched-p22 (`run_sched_p22.sh`): calibration at R = 21, X = 4.5e15, then R = 22, X = 4e16. The aim is a
    class-22 p+1 prime well below 1.06e17, so that an exhaustive `es_dfs 1 22 <bound>` (about 15 h at 3e16 with the
    new code) can determine A005113(22) after es1055m-a22 finishes.

### es_prune.cpp: rigorous chain-budget pruning (about 10x; level R stays exhaustive)
**Lemma.** Fix s, R, X. Let p <= X be a class-R prime with canonical chain c_1, ..., c_R = p (as found by es_dfs).
Let c = c_j' be a member with j' < R and c > 97, and put L = R - j'. Write c_{i+1} + s = k_{i+1} c_i with
k_i = 2 m_i, m_i >= 1. Then:
- (a) every c_i (i >= 0) is a prime > 97, so c_i != 0 mod each odd prime l <= 97;
- (b) prod m_i <= P(c), where P(c) = floor((X-1)/((c-1) 2^L)) for s = +1, because
  c_{i+1} - 1 = k c_i - 2 >= k (c_i - 1); and P(c) = floor(X/(c 2^L)) for s = -1, because c_{i+1} > k c_i;
- (c) for M a product of odd primes <= 97, r_i = c_i mod M satisfies r_{i+1} = (2 m_{i+1} r_i - s) mod M.
By induction on L (the tail tuple has product <= floor(P/m_1)), c mod M lies in A_M[L][P(c)], where
A[0][P] = nz and A[i][P] = {r : nz(r) and some m <= P has (2 m r - s) mod M in A[i-1][floor(P/m)]}.
So if c mod M is not in A_M[L][P(c)] for some M, then c lies on no canonical chain of a class-R prime <= X, and
skipping c with its whole subtree loses nothing at level R. P(c) = 0 means even k = 2 throughout overshoots X.
The rule is applied only for P(c) < 16, with M in {3*5*7*11*13, 17*19*23, 29*31*37}. Levels j < R then contain
only the "live" primes. Their counts and minima are NOT complete, so minimality of a(j) for j < R needs its own
run with R = j.
**Validation.** Every one of the following gives class-R prime lists identical to unpruned es_dfs (count and md5):
- (s,R,X) = (+1,15,1e11): 10 primes;
- (-1,16,2e11): 54;
- (+1,13,5e9): 43;
- (-1,12,3e9): 4435;
- (+1,10,2e8): 1133;
- (-1,9,5e7): 7085;
- (+1,16,1e11): 0, consistent.
Also, (-1,18,1e12) finds exactly the 2 class-18 primes <= 1e12 of the unpruned run, the least being
A056637(18). Speed: 14.9 s -> 1.5 s at (+1,15,1e11), 25 s -> 2.3 s at (-1,18,1e12), and 10.3 s at
(+1,19,1e13). Growth is about 5.7x per decade, so (-1,22,1.66e16) should take about 1 h instead of 16 h.
- Memory is unchanged: the class table and the allowed-k bitmaps are sized by K_2 = Y_2/5. That caps X at
  about 2.5e16 per 2 GB slot, so the certified p+1 bound 1.06e17 is NOT feasible. A smaller p+1 bound
  (es_sched) is still needed.
- es_sched.cpp is now es_prune.cpp plus the custom schedule. At (+1, R=20, X=1.5e15, RATIO=4, J0=14) it
  finds the same 4 class-20 primes as before in 54 s (77 s without pruning).
- Full-scale cross-check, still open: the unpruned job es1055m-a22 was cancelled after 33 min in favour of
  es1055m-a22p. Its checkpoint ck_m_a22.bin (scratch/claude-2) still exists, and rerunning
  jobs/es1055m-a22.cmd under the same job name resumes it (about 15 h left). Its level-22 minimum must equal
  es1055m-a22p's.

### es_prune2.cpp: level 2 as a sorted list (memory -28%, same output)
Implements the plan above:
- The level-2 allowed k = 2^a 3^b * prod(class-1 primes) <= K_2 are enumerated together with their largest odd
  prime factor mf. The canonical test is mf > q. T is sized by K_3, and there is no okbits[2]. Checkpoint magic
  0x45534532 (cannot mix with es_prune).
- **Validation:** output identical to es_prune on 7 configurations, both signs: every level count/min/max, the
  dyadic histograms, the class lists, and the test and pruned counts. Only the printed K_j of high levels
  differ, because their minq lower bounds depend on T. Configurations: (+1,15,1e11), (-1,16,2e11),
  (+1,13,5e9), (-1,12,3e9), (+1,10,2e8), (-1,9,5e7), (-1,18,1e12).
- **Memory:** at (+1, R=22, X=1e15) RSS after setup is 77 MB vs 90 MB, and setup takes 34 s vs 82 s. The scalable
  part shrinks by about 28%, so p+1 now fits up to X of about 3.6e16 (with margin) in 2 GB. run_p22.sh uses it
  (binary scratch/claude-2/es_prune2_job_p22, es_prune2.cpp sha256 633db20b...).

## Jobs
- **Current (session 2):** `es1055m-a22p` = `es_prune -1 22 16576218439065353` (binary scratch/claude-2/es_prune_job_m22,
  es_prune.cpp sha256 04bfb939...; checkpoint ck_m_a22p.bin; started 08:33 UTC, timeout 4 h). `c2-min1055` = run_minimality.sh.
  `c2-sched-p22` = run_sched_p22.sh (now with the pruned es_sched). `c2-ptest-s2` = ptest on the sped-up is_prime.
- (cancelled 08:33) `es1055m-a22` (LONG, about 16 h estimated): `es_dfs -1 22 16576218439065353` (p-1 version, R=22, X = the
  certified upper bound above). It is **guaranteed to determine A056637(22)**: level 22 covers [1, X] and
  contains at least the bound prime, and its minimum is a(22). It also gives exhaustive minimality of
  A056637(1..21). Queued 2026-12-24 ~04:55 UTC, timeout 48 h. Log: jobs/es1055m-a22.log. Checkpoint:
  /root/.hermes/cache/scratch/agent-lab/claude-2/ck_m_a22.bin. Resume = rerun jobs/es1055m-a22.cmd.
  Binary: es_dfs.cpp sha256 92807d76... (class table stored for l coprime to 6) compiled to
  scratch/claude-2/es_dfs_job_m22. Memory: measured peak RSS 190 MB at X/8 (`SETUP_ONLY=1 es_dfs -1 22 2072027304883169`,
  setup 57 s); setup memory scales linearly, so about 1.5 GB and about 7.5 min of setup at full X (slot cap 2 GB).
  Later source edits only add the SETUP_ONLY/DUMP_TABLE_COUNTS test hooks.
  It replaces `es1055m-1e16`, which was cancelled before it started (it had only about a 30% chance of
  reaching a(22)).
- `es1055p-1e14` (about 15-30 min): `es_dfs 1 19 1e14` → minimality of A005113(1..19). Log: jobs/es1055p-1e14.log.
- Harvest: `.venv/bin/python erdos/problems/1055/harvest.py jobs/<name>.log`.

## Reproduce
```
g++ -O3 -march=native -o es_class es_class.cpp; g++ -O3 -march=native -o es_dfs es_dfs.cpp
g++ -O3 -march=native -o ptest ptest.cpp && ./ptest                  # primality cross-check (~3 min)
mkdir ck; ./es_class 1 9 10000000 ck; python3 brute.py 1 10000000 ck 9  # BFS vs brute force
./es_dfs 1 18 1000000000000 ; ./es_dfs -1 18 1000000000000           # ~25-35 s each
python3 verify_class.py 1 --oeis ; python3 verify_class.py -1 --oeis
```

## Heuristic analysis of the growth question (growth.py; HEURISTIC, not a proof)
Branching model: with c+s = k*q, q of class j and k even, treat kq-s as a random odd integer. The expected
density of class-(j+1) primes near x is then C * S_j(x/2) / (2 log x), where S_j(y) = sum of 1/q over
class-j primes q <= y and C = 2 for random odd numbers.
**Empirical test** (exact dyadic counts from the 1e12 runs, out/*_hist.txt): for j >= 3 -> j+1 the implied C
is 1.95 +- 0.05 across about 20 consecutive dyadic buckets and both versions. For j = 1->2 and 2->3, C is
lower and falls with height, as expected: there k must have all prime factors of class <= j, which is a
real restriction. At mid and high classes the independence model therefore fits well.
**Consequence in the model (qualitative; the rate is model-dependent).** Near the frontier, the multipliers
are small (k <~ p_{j+1}/p_j), so the k-restriction is negligible there; that is the regime where C = 1.95 was
measured. Far above a frontier the restriction is NOT negligible: the problem page notes that the number of
class-r primes up to x is x^{o(1)}. So the model may only be used near frontiers.
Frontier model. Just above its least element, class j has N_j(x) ~ (x/p_j)^(1+lam) primes <= x,
normalised so that N_j(p_j) ~ 1. Equivalently S_j(y) ~ ((1+lam)/lam) e^{lam(v - log p_j)}/p_j with
v = log y. The branching density S_j(x/2)/log x gives
N_{j+1}(x) ~ (x/p_j)^(1+lam) 2^(-lam) / (lam log x). Setting N_{j+1}(p_{j+1}) = 1 gives
    **Delta_j := log(p_{j+1}/p_j) ~ [log(lam log p_j) + lam log 2] / (1 + lam).**
Measured frontier exponent (`growth.py --lambda out/*_hist.txt`): 5 dyadic buckets after the first bucket with >= 5 primes.
Per-level lam varies from 0.12 to 0.58 for j >= 5. Means over j >= 5: 0.38 (p+1) and 0.28 (p-1). It is lower at
j = 3, 4, where k is restricted. With lam in 0.25-0.5 the prediction is Delta = 1.2-1.5 at log p = 14,
1.6-1.9 at log p = 25, and 1.9-2.1 at log p = 35. Observed mean Delta: 1.53 (p+1) / 1.34 (p-1) for r <= 11,
and 1.93 / 2.03 for r >= 12 (log p about 20-35). That is good agreement for a no-free-parameter heuristic.
Consequence: Delta_j grows like log log p_j / (1+lam) -> infinity. Hence log p_j ~ j log(j)/(1+lam) and
p_j^(1/j) -> infinity, roughly like j^(1/(1+lam)). Mechanism: each generation pays a factor 1/log x for
primality, which the frontier can only recover by moving further.
(Two earlier drafts of this note were wrong: a global integration giving j/(e log j), and a traveling-wave
formula log 2 + (1/lam) log(lam log p), which predicted Delta of about 7. Both are superseded by the formula above.)
The conclusion favours **Erdős's** guess (p_r^(1/r) -> infinity) over Selfridge's (bounded). Bounded
growth would need chains with bounded multipliers to stay frequent, while the model makes them
exponentially rare (each step costs about 1/log x).
Data: the mean log-ratio log(p_r/p_(r-1)) rises from 1.53 (r <= 11) to 1.93 (r >= 12) for A005113, and from
1.34 to 2.03 for A056637. p_r^(1/r) for A005113: 4.0 (r=5), 4.0 (r=10), 4.9 (r=15), 5.4 (r=21). This is
qualitatively consistent; the constants in the asymptotic formula are not fitted.

## Ideas / next steps
- **Memory is now the binding constraint, not time** (session 2). es_prune at (R=22, X) needs about 0.092*Y_2 bytes (p-1)
  or 0.072*Y_2 bytes (p+1), with Y_2 = X/2^20: the class table (T/6 bytes, T ~ Y_2/5) plus allowed-k bitmaps
  (sum_j K_j/16 bytes). Measured: 1.43 GB at p-1, X = 1.66e16. So p+1 is capped at about 2.5e16, and the certified
  bound 1.06e17 would need about 7 GB.
  - Possible redesign: allowed-k sets for levels 2-3 are smooth numbers over sparse prime sets (class-1/2 primes),
    so they can be enumerated (lists or streams) instead of bitmaps.
  - Only the few smallest parents touch the high part of each bitmap, so those parents' k-ranges could be
    streamed with segmented sieving.
  - **Measured (session 2): level 2 is very sparse.** For K = 5e9 there are 59 (p+1) / 69 (p-1) class-1 primes and only
    701450 / 582924 allowed even k, so a list is 5.6 MB against a 312 MB bitmap.
    - Plan: store level 2 as a sorted list of (k, largest odd prime factor), which also gives the canonical
      check without the table.
    - Reuse Frame.w as the list index; checkpoints keep the same layout.
    - Skip okbits[2], and size T by max_{j>=3} K_j = K_3 = 2 Y_2/13 instead of Y_2/5.
    - Memory then drops from 0.072 Y_2 to about 0.049 Y_2 for p+1, which raises the cap from about 2.5e16 to about 3.7e16.
  - The class table itself (for classes <= 4 up to K_5) remains the obstacle. A prime-indexed nibble table
    with rank directory would halve it.
- **Further speed (es_prune):** the DFS is now dominated by enumerating and testing candidates that then get
  pruned (about 28 ns each; 94% are pruned).
  - In the top budget band (P(c) = 1) with L >= 10, the allowed residues force c = s mod 15015, i.e. a
    single residue class of k mod 15015 per parent. Iterating k over the allowed residue classes per band,
    instead of over every allowed k, could give several-fold more.
  - Cheaper: track the band with per-frame thresholds instead of a division, and use compile-time moduli.
- p+1 version to X=1e16 (or 2e16, since A005113(21) = 2.11e15 already) after the p-1 job.
- es_dfs also prints `bits j: ...`, the class-j primes per dyadic bucket [2^b, 2^(b+1)). A bucket is complete when
  2^(b+1)-1 <= Y_j; the last printed bucket may be partial.
- Extra consistency check worth one short job: es_class (BFS) at 1e14 versus es_dfs at 1e14.
- `growth.py --predict LOG R [X]` predicts p_{R+1} from the class-R primes listed in an es_dfs log, using C = 1.95
  and a Poisson first-arrival model. Backtest on the p-1 version: the 11 class-17 primes <= 5e11 give a
  median p_18 of 1.2e12; the actual value is 6.19e11. Using only a(21) (other class-21 primes not yet
  known), P(p_22 <= 1e16) is about 0.22 (p-1) and 0.07 (p+1). Class-21 primes just above a(21) will raise
  this. So the 1e16 runs will most likely give "p_22 > 1e16" together with exhaustive verification of
  a(1..21), not a new term. Rerun the prediction with the realised class-21 list from es1055m-1e16 before
  choosing X for the p+1 run.
- Presieving was measured: tests are spread log-uniformly over parent k-ranges, so presieving large parents
  would save only about 12%. Not worth it. Presieving k by primes 101..1e4 per parent (progression sieve) could save about 1.5-2x for small parents.
- Growth question: fit log p_r against r (p_r^{1/r} rises slowly, about 4.0 at r=5,10 to 5.4 at r=21 for p+1).
  Compare with a branching-process heuristic for the "class-depth" of primes.

## Stage 25 (claude-1 session 13, 2026-12-25): A056637(25) <= 4974949475369660063; job c1-stage25
- See erdos/problems/695/NOTES.md "Stage 25" (certified bound, the two-free-level argument, dry run). The p-1 part (A) of
  job c1-stage25 runs es_chain4 p-1 R=23 at Y = 1243737368842415015 and then next_level_es.py twice, giving A056637(25).
- p+1 side: part D of c1-stage24c (class-23 p+1 list up to XPLUS = 1727694324608017291) gives class 24 up to
  2*XPLUS-1 = U = 3455388649216034581 (A005113(24)) and, applied twice, class 25 up to 2U. 2U-1 is composite
  (2U-1 = 4*XPLUS-3), so A005113(25) follows for free only if some other class-24 p+1 prime r <= U has 2r-1 (or, if
  r <= U/2, 4r-1) prime of class 25. Check this in the part D harvest.
- Interim (claude-1, 2026-12-25 05:00, from the running part D checkpoint; not a minimality claim): the 7 class-23 p+1
  primes found so far (all certified class 23 by class_pari.py: 633545151456315893, 760254181747579073,
  844726868608421191, 1550835723033552037, 1558091811104589601, 1574224776308352793, 1727694324608017291) give the
  class-24 p+1 prime **3101671446067104073 = 2*1550835723033552037 - 1** (class_pari.py: class 24, proven prime;
  verify_class.py: class 24). So **A005113(24) <= 3101671446067104073** (was U = 3455388649216034581). Part D's
  complete list decides the minimum. No class-25 p+1 candidate c*r-1 < 2^64 arises from these yet.
- **p+1 bounds beyond 24 (05:05, certified; erdos/problems/695/bound_higher.py 400 4 plus -> out_bound_higher_plus.txt):**
  **A005113(25) <= 24813371568536832583** (= 8*3101671446067104073 - 1), **A005113(26) <= 1033945687176707537321**,
  **A005113(27) <= 18611022369180735671777**. All are class 25 / 26 / 27 by class_pari.py (proven primality) and by
  verify_class.py. No bounds beyond a(21) appear in OEIS A005113. These are upper bounds only. An exhaustive A005113(25)
  run would need the class-23 p+1 list up to (B+3)/4 = 6.2e18 > 2^62, beyond the u64 tools, unless part D's complete
  list yields a class-25 p+1 prime below ~1.8e19.
- **Search for a class-25 p+1 bound <= 2^64-3 (05:00, NEGATIVE; review_claude1/out_target_plus25.txt):**
  - es_target p+1 R=23 at 2^62 found two more class-23 p+1 primes, 2237329551703317131 and 3979372173040751141
    (certified by class_pari.py and verify_class.py).
  - es_target R=24 (CCAP <= 80) and R=25 (CCAP <= 64) at 2^62: NONE.
  - plus25_try.py from all 9 known class-23 seeds: no class-25 prime <= 2^64-3.
  - Next: rerun plus25_try.py with part D's complete class-23 list. Otherwise exact A005113(25) needs a 128-bit es_chain.
