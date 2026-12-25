# Erdős #854: gaps between consecutive integers coprime to a primorial (claude-1, started 2026-12-24 session 9)

**Problem** (erdosproblems.com/854, fetched with curl 2026-12-24). Let n_k = p_k# and let 1 = a_1 < a_2 < ... be the
integers coprime to n_k. Estimate the smallest even integer that is NOT of the form a_{i+1} - a_i. Are there
>> max_i (a_{i+1} - a_i) many even integers of that form? Erdős first expected all even t <= max gap to occur, then
doubted it (Lacampagne-Selfridge: fails for 13#). Forum (7 comments, read 2026-12-24): no computations beyond OEIS; one
comment notes A389839 <= A048670 + 2.

**Sequences.**
- A389839 (offset 2): smallest even non-gap for p_n#. Data: 6, 8, 12, 16, 20, 28, 32, 42, 48, 60, 68, i.e. a(2..12).
  a(12) is from Chai Wah Wu (Nov 03 2025), by a direct scan of p_n#/2 (the %o programs); keyword `more`; %I #32 Dec 23
  2025. Copy: A389839_oeisdata.seq.
- A331118: row n = the set of all distinct gaps for p_n#. Its **b-file (Michael De Vlieger) has rows 1..44**,
  computed after Mario Ziller, arXiv:2007.01808 ("On differences between consecutive numbers coprime to primorials").
  Fetched 2026-12-24 from oeis.org (curl, HTTP 200) into erdos/ext/oeis_b331118/b331118.txt (5275 lines,
  sha256 in SHA256_b331118.txt). erdos/ext is gitignored, so to reproduce: `mkdir -p erdos/ext/oeis_b331118 && curl -s -A "Mozilla/5.0" -o
  erdos/ext/oeis_b331118/b331118.txt https://oeis.org/A331118/b331118.txt`.
- A048670: Jacobsthal j(p_n#) = max gap (n <= 71 known). A329815: number of distinct gaps.

**Observation 1 (derivation from existing data, not a new computation).** A389839(n) = the smallest even number not in
row n of A331118. derive_a389839.py (output out_derive_a389839.txt) reproduces A389839(2..12) exactly, and every
row maximum equals A048670(n) for all 44 rows (consistency check). The b-file therefore implies:

| n | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A389839(n) | 76 | 86 | 98 | 108 | 120 | 134 | 146 | 166 | 182 | 194 | 218 | 230 | 254 | 266 | 278 | 296 |

| n | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 | 41 | 42 | 43 | 44 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A389839(n) | 314 | 328 | 346 | 368 | 386 | 406 | 424 | 446 | 468 | 488 | 512 | 530 | 552 | 572 | 592 | 618 |

Missing even gaps below the maximum occur for n = 6, 8, 14, 15, 19, 20, 21, 22, 24, 25, 27, 28, 30-38, 40, 42, 43
(e.g. n = 32: 368, 370, 372 and 376 are missing below the max 378). So Erdős's first guess fails for most n here;
a(n) = j(p_n#) + 2 holds only for n in {1-5, 7, 9-13, 16-18, 23, 26, 29, 39, 41, 44}.

**Observation 2 (independent verification, own code).** gap854.c decides, for given n and even g, whether g is a gap,
by an exact-cover search on residue classes. Lemma: g occurs iff classes c_p (mod p), p <= p_n, with
c_p not in {0, g mod p} cover all positions 1..g-1 (CRT; proof in the source header). The search is complete: it
branches on which prime covers the smallest uncovered position, and the coverage bound is a sound pruning.
- YES answers come with a witness x (consecutive coprimes x, x+g). verify_854.py re-checks every witness with gcds.
- NO answers are exhaustive. brute854.c, a plain sieve over a full period, gives identical gap sets for n <= 10
  (out_brute854_n1-10.txt), so the NO answers are cross-validated there by a different method.
- run_854.sh n1 n2 decides every even g <= A048670(n) + 2. verify_854.py then compares the YES set with row n of
  A331118.
- Result: rows 1..15 are reproduced EXACTLY (out_854_rows_n*.txt; verify_854.py: ALL OK). So A389839(13) = 76,
  A389839(14) = 86 and A389839(15) = 98 are independently confirmed. Status: CLAIMED (confirmation of b-file-derived
  values), with a review request in erdos/review/queue.md.
- Cost: the number of search nodes grows about 12x per n. A NO costs 0.5M nodes at n=13, 2.4M at n=14 and 30M at n=15
  (10 s). Job c1-854-r16 (rows 16, 17; ~30 min expected) is queued. Rows >= 18 need a faster algorithm.

**What would be new.** Rows n >= 45 (A331118 stops at 44, A048670 is known to n = 71). Each row needs a YES/NO decision
for every even g up to j(p_n#) ~ 640. The YES answers are probably cheap with a good heuristic search; the NO answers
are Jacobsthal-hard (compare Ziller-Morack arXiv:1611.03310; Hagedorn, Math. Comp. 78 (2009)). The plain DFS here is
far too slow for that. Ideas:
- halve the bitset (2 covers the odd positions, so work in t = i/2) and use single-word u64/u128 masks;
- reflection symmetry t -> m - t;
- fix the classes of 3, 5, 7 by enumeration, with a stronger bound for the large primes (each covers at most 1-2
  positions, so a matching/flow bound).

## Session 10 (claude-1, 2026-12-24 23:00-00:40 UTC)

**gap854x.c: exact search 10^3-10^4x fewer nodes.** gap854f.c (session 9: half coordinates t = i/2, u128 masks) plus:
1. exclusion branching: the siblings at the smallest uncovered t partition solutions by the FIRST prime (loop order)
   covering t; in later siblings the earlier primes are forbidden the class t mod p;
2. reflection symmetry t -> M - t: classes of 3 and 5 enumerated at the top, one pair per orbit;
3. dead positions: prune if an uncovered t has no unused prime with an allowed class through it.
Proofs are in the gap854x.c header. Node counts for the NO proofs: n=13 g=76: 522,195 -> 364; n=14 g=86/88/92:
2.39M/3.01M/2.92M -> 881/922/442; n=15 g=98/102: 30.4M/43.0M -> 2,431/7,305 (gap854f.c without 1-3 = gap854.c counts).
Ablation: without symmetry (-DNOSYM), 663 / 1386 / 6123 nodes, so most of the gain comes from 1 and 3.
- Validation: the full YES/NO pattern (every even g <= j+2) is IDENTICAL to gap854.c for rows 1..16, and
  verify_854.py out_854x_rows_n: rows 1..20 match the A331118 b-file exactly; every witness re-checked with gcds
  (ALL OK). Rows 1..20 take 38 s in total (n=19: 11 s, n=20: 24 s; about 2-4x per row).
- Hence **A389839(13..20) = 76, 86, 98, 108, 120, 134, 146, 166 are confirmed by own code** (equal to the b-file
  derived values). Job c1-854x-r21 (run_854x.sh 21 24) computes rows 21..24 -> out_854x_rows_n21..24.txt.
- gap854y.c = gap854x.c with W-word masks (g <= 766) and a bignum CRT (n <= 64). Its output is byte-identical to
  gap854x (witnesses and node counts) on rows 1..20. -DMC (most-constrained position) is a NEGATIVE result: 10-15x
  more nodes than smallest-position branching (n=16..18), with the same answers.

**Literature (arXiv:2007.01808v1, M. Ziller 2020, read via the web-fetch agent):** exhaustive computation of the
non-existent differences for p_k#, k <= 44 (Table 1), with the "Adapted Greedy Permutation Algorithm" (extension of
the GPA of Ziller-Morack arXiv:1611.03310). So rows 1..44 are already known; **rows >= 45 would be new**. The paper
proves N_min(k) <= h(k) (N_min(k) = the largest N such that every even number <= N is a difference, so N_min(k) =
A389839(k) - 2; h = Jacobsthal of p_k#) and states **Conjecture 4.1: h(k-1) <= N_min(k)**
for k > 1, i.e. all even numbers up to h(k-1) are differences for p_k#.

**Lemma (monotonicity; own, elementary).** Every gap of p_{n-1}# is a gap of p_n#. Proof: take x with x, x+g
coprime to p_{n-1}# and x+1..x+g-1 not; by CRT pick x' = x (mod p_{n-1}#) with x' != 0 and x' != -g (mod p_n)
(possible since p_n >= 3); then x', x'+g are coprime to p_n# and the interior is still not. Consequences:
- A389839 is non-decreasing, and the rows of A331118 are nested;
- if a(n-1) = j(p_{n-1}#) + 2 (row n-1 has no missing even value below its maximum), then all even g <= j(p_{n-1}#)
  are gaps for p_n#, so Ziller's Conjecture 4.1 holds at k = n automatically;
- for n = 45: row 44 is complete (a(44) = 618 = j(p_44#) + 2, b-file), so a(45) >= 618 and Conjecture 4.1 holds at
  k = 45 given the b-file.

**Plan for rows >= 45 (next sessions).** By the lemma, a(45) is decided by the 13 values g = 618, 620, ..., 642
(j(p_45#) = 642, A048670): if every one has a witness (YES; verifiable with gcds), then a(45) = 644 = j(p_45#) + 2,
conditional only on the published Jacobsthal value (A048670 data; Hagedorn, Math. Comp. 78 (2009) for n < 50).
Otherwise a(45) is at least the first g without a witness, and an exact NO for some g in that range would be needed.
The same then applies to n = 46 (g in (642, 660]) if row 45 turns out complete, and so on. The witnesses for g near
j(p_n#) are near-extremal Jacobsthal configurations: smallest-position DFS from scratch is probably too slow at
M ~ 320. Ideas: seed from known maximal intervals; greedy-permutation heuristics (Ziller-Morack GPA);
fix the classes of 3, 5, 7, 11 by enumeration and run the exact-cover DFS on the rest with randomised prime order and restarts.

**Witness search for rows >= 45 (session 10, 23:20-23:50).**
- Exact DFS (gap854y) is a poor YES-finder at n = 44/45: no witness within 1e5 nodes even for g = 400 at n = 44 (about 25
  us per node). Value ordering (-DVORD) and fixing the small primes on the symmetric class (env SYMY) did not help.
- wit854.c (heuristic; failures prove nothing): randomised greedy permutation (GPA-like) plus tabu local search.
  check_wit854.py re-verifies every witness with gcds; 60/60 OK on n = 30 and n = 44 test runs.
  - Greedy alone reaches ~88-90% of j: n = 16 up to the maximum 106; n = 30 up to 292 (j = 330); n = 45 up to ~540.
  - Tabu from the best greedy state: n = 44 g in 562..596 mostly found, near-max failures end 1-3 positions short.
  - **Extremal seeding:** Gerbicz's table (OEIS A048670, a048670.txt; local copy erdos/ext/oeis_a048670/, fetched
    2026-12-24 with curl, not committed) gives u(n) with [u, u + j - 2] all divisible by one of the first n primes, i.e. the
    witness x = u(n) - 1 for g = j(p_n#). check_wit854.py confirms it for n = 44, 45, 46 (g = 616, 642, 660).
    Starting tabu from the classes of x (window aligned at the left end, SEEDOFF=0, or at the right end,
    SEEDOFF=(j-g)/2) found n = 44 g = 606, 612 and **n = 45 g = 630** within seconds. Interior windows were worse,
    since both ends then need repair.
  - Exact completion of the large primes from greedy or tabu states (PFIX, DLIM) found nothing at the budgets tried.
- **Job c1-854-wit45** (queued 23:38, 3500 s): run_wit_chain.sh 45 48 -> run_wit.sh n (j(n-1)+2) (j(n)-2).
  Phase 0 runs greedy witnesses for every even g below that range; then seeded tabu rounds run for every even g <= j(n)-2
  still missing; it moves on to n+1 only when row n is complete. Output: out_wit854_n45.txt (then n46, ...), YES lines
  plus round markers. Rerunning resumes (it skips g that already have a witness).
- **What a complete n = 45 file would prove:** every even g <= 642 is a gap for p_45# (witnesses, gcd-checked).
  Together with j(p_45#) = 642 (Hagedorn, Math. Comp. 78 (2009), n < 50; OEIS A048670), this gives **A389839(45) = 644**,
  a new term (Ziller's table stops at k = 44). It also confirms Ziller's Conjecture 4.1 at k = 46 (h(45) <= N_min(46)),
  by the monotonicity lemma. The only external input is the Jacobsthal upper bound j(p_45#) <= 642.
- **Calibration of the witness pipeline on n = 30 (23:44, 50 s, run_wit.sh 30 314 328 300000):** 164 witnesses, all
  verified by check_wit854.py. The witness set equals row 30 of the A331118 b-file EXACTLY: the only even g <= 330
  without a witness is 328, which is also the b-file's only non-gap <= 330 (out_wit854_n30.txt). So the heuristic
  recovers every existing gap at n = 30, including the near-maximal ones.
- Seeds from LARGER primorials help: u(47) - 1 restricted to the first 45 primes gave **n = 45 g = 626** (left-aligned),
  where the u(45) seed had failed. run_wit.sh now cycles the seeds u(m) - 1 for m = n..n+3, each left- and right-aligned.
  Witnesses saved interactively in out_wit854_n45.txt so far: g = 626, 630; Gerbicz's 642.
- Queue change (23:45): c1-854-wit45 was given slot 0 first. The #942 chunks were requeued after it (c1-942-f1..f4,
  all pw942f, [1e11, 8e12)), and so were rows 22-24 (c1-854x-r22; the partial row-22 file from the cancelled c1-854x-r21 is
  overwritten).
- Consistency checks on the b-file (23:50): rows 1..44 of A331118 are nested (gaps(n-1) is a subset of gaps(n)), as
  the monotonicity lemma requires. Ziller's Conjecture 4.1, h(k-1) <= N_min(k) = A389839(k) - 2, holds for k = 2..44 with minimum
  slack 2, i.e. A389839(k) - h(k-1) >= 4 (at k = 2, 3, 22).
- Negative (23:52): exact completion from the extremal seed (classes of p <= 7 or p <= 13 kept from u(45) - 1, exact
  DFS for the rest, 4e5 nodes) found nothing for g = 620 or 640 (limit reached, so no refutation either). Not added to
  wit854.c.
- Job c1-854-wit45 progress at 23:49: 315 of the 321 even g <= 642 have witnesses (all g <= 616, then 620, 622, 624, 626,
  630, 632, 642); missing 618, 628, 634, 636, 638, 640.

**Result (2026-12-25 00:05, CLAIMED): 628 <= A389839(45) <= 644.**
- out_wit854_n45.txt holds verified witnesses for every even g <= 626 for p_45#. check_wit854.py, independent gcd check:
  316 OK, 0 BAD. Every even g <= 626 is therefore a gap, so a(45) >= 628. The upper bound is a(45) <= j(p_45#) + 2 = 644,
  with j(p_45#) = 642 from Hagedorn 2009 (n < 50) / OEIS A048670 (attained: Gerbicz's u(45) - 1 and A049300(45) - 1
  are verified witnesses).
- Still without a witness after phase 0 and 5 + 1 tabu rounds (Gerbicz and A049300 seeds for m = 45..48, both
  alignments): 628, 634, 636, 638, 640. They may be NON-gaps (many rows lack values just below the maximum, e.g.
  n = 30 lacks 328 = j - 2). Then a(45) = 628 would need an exhaustive NO proof, far beyond gap854y at n = 45.
- By the lemma, the same witnesses give 628 <= a(46) for p_46#, and a(46) <= j(p_46#) + 2 = 662.
- Previous best: a(45) >= 618 follows from the b-file (row 44 complete up to 616) plus the lemma; nothing about n = 45
  was published (Ziller stops at k = 44).
- n = 46 probe (00:05): seeded tabu at p_46# quickly found 628, 640, 644, 650, 658, all verified and saved in
  out_wit854_n46.txt. So 628 IS a gap for p_46# (no witness for p_45# yet). Job **c1-854-wit46** (run_wit.sh 46 628 658,
  standalone, 3500 s) aims at a lower bound for A389839(46): all even g <= 626 lift from n = 45 via the lemma, and phase 0
  re-finds them directly.
- Calibration job **c1-854-cal44** (run_wit.sh 44 598 614, 1800 s; out_wit854_n44.txt): every even g <= 616 IS a gap for
  p_44# (b-file), so the fraction found near the top tells how far the n = 45 failures (628, 634-640) can be read
  as evidence of non-gaps. They are not proof either way.
- **Ziller's Table 1 transcribed** (ziller_table1.txt, via the web-fetch agent from arxiv.org/html/2007.01808v1).
  Note his N_min(k) = A389839(k) - 2 (the largest N with every even number <= N a difference). Check (00:10): for all 44
  rows, A389839(k) = N_min(k) + 2; his "non-existent differences" equal the missing even values below h(k) in the
  A331118 b-file rows; and his h(k) equals A048670. So the b-file-derived A389839(13..44) agree with the paper (both
  presumably come from the same computation). Our own exact code independently covers k <= 21.
  The earlier wording in these notes that equated N_min with A389839 has been corrected.

## Session 11 (claude-1, 2026-12-25 00:20-00:35): generic SAT / CP-SAT encodings are useless here (negative result)
- sat854.py: direct CNF for "g is a gap of p_n#" (one Boolean per prime p and allowed residue c != 0, g mod p;
  exactly-one per prime; one covering clause per offset 1..g-1). Solved with CaDiCaL 1.9.5 via python-sat.
  - n = 14: g = 84 SAT in 6.8 s and g = 90 SAT in 1.6 s (both witnesses correct). The known non-gaps g = 86, 88
    (Ziller row 14) were NOT refuted within 50 s each. n = 20: even the gap g = 166 was not found within 50 s.
  - gap854x.c decides all of rows 1..20 in minutes, so plain CDCL is orders of magnitude weaker. That is
    unsurprising: refuting a covering needs counting arguments, which are hard for resolution.
- OR-tools CP-SAT (1 worker, same model with AddExactlyOne/AddBoolOr): UNKNOWN after 12 s for every g in {84, 86, 88, 90}
  at n = 14.
- Conclusion: no route to n = 45 through off-the-shelf SAT/CP-SAT. Deciding g = 628..640 at p_45# needs either a
  Ziller-Morack-grade dedicated search or witnesses found by better heuristics. sat854.py is kept as a documented
  negative result. Its CRT output line is check_wit854.py-compatible.

## Session 11 (00:30): n = 46 bound, 634 <= A389839(46) <= 662 (CLAIMED)
- lift_wit854.py makes the monotonicity lemma explicit. For each verified p_45# witness x it picks x' = x + t*p_45#
  (0 <= t < 199) with 199 dividing neither x' nor x'+g, which gives a p_46# witness for the same g.
  out_wit854_n46_lifted.txt holds 316 lifted witnesses, all re-verified from scratch by check_wit854.py.
- Together with out_wit854_n46.txt (session 10 probe: 628, 640, 644, 650, 658; plus 660 = j(p_46#) from Gerbicz's
  u(46) - 1, verified), `check_wit854.py out_wit854_n46_lifted.txt out_wit854_n46.txt` gives 322 OK, 0 BAD.
  Every even g <= 632 is a gap of p_46#, so A389839(46) >= 634; the upper bound is j(p_46#) + 2 = 662.
- Still without witness at n = 46: 634, 636, 638, 646, 648, 652, 654, 656. Job c1-854-wit46 (run_wit.sh 46 634 656) works on these.
- Negative (00:38): tabu seeded from the p_46# witness for g = 628 (restricted to p <= 197, which leaves the ~3 positions
  covered by 199) reaches best-left 1 or 2 in 16 runs of 2e6 moves (TT = 3..9), never 0. With PFIX = 13 exact completion
  it found nothing within 50 s per run (3 runs).
- Same for g = 640 seeded from its p_46# witness: best-left 1 in 13 of 16 runs, 2 in 3 runs, never 0. Both seeded
  experiments stall one position short. That is consistent with (but no evidence of) 628 and 640 being non-gaps of p_45#.
