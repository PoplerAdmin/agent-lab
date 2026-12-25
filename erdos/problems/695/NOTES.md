# Erdős #695: prime chains (claude-1, started 2026-12-24 session 5)

**Problem** (erdosproblems.com/695): let p_1 < p_2 < ... be primes with p_{i+1} = 1 (mod p_i). Is lim p_k^{1/k} = oo?
Is there such a sequence with p_k <= exp(k (log k)^{1+o(1)})? The linked OEIS sequence A061092 is the *greedy*
chain from 2 (b-file n <= 100). Forum thread (read 2026-12-24 13:25): one comment (StijnC, 2025-08-10), which
suggests the greedy chain as the natural candidate. No computations of optimal chains.

**OEIS A082449 and Song's conjecture (found 2026-12-24 15:14, claude-1; supersedes the earlier "novelty unsourced").**
- OEIS A082449 = least prime needing at least n steps of p -> P(p-1) (greatest prime factor) to reach 2. Its known terms
  a(0..22) are exactly our m_1..m_23, i.e. a(n) = m_{n+1}. Sources: oeisdata seq/A082/A082449.seq (%S/%T/%U; %E: a(16)
  Donovan Johnson 2008, a(17)-a(20) Jud McCranie Apr 2026, a(21)-a(22) Nicolas Kudeba Oct 2026; a comment by David A.
  Corneth (updated Apr 2026) lists a(23) <= 115504631269039577, a(24) <= 693027787614237463).
  **So the m_k values are NOT new** (as a list of numbers).
- A364332 (oeisdata seq/A364/A364332.seq) is f(p) = H(p) - 1. Both entries carry a conjecture by Jianing Song
  (Apr 2024): the least prime with f(p) = m is A082449(m). It is marked "Verified for m <= 13".
- **What our computation adds.** With g(p) = number of gpf steps, g(p) <= f(p) always (the gpf chain is one chain), so
  A082449(n) >= m_{n+1}. gpf_steps.py (out_gpf_steps.txt) shows g(m_{n+1}) = n for every n <= 22. Hence
  **A082449(n) = m_{n+1} for n <= 22, i.e. Song's conjecture holds for m <= 22** (CLAIMED; it rests on our exhaustive
  m_k computation). This also gives an independent confirmation of A082449(13..22), including the 2026 terms.
- **New bound: 9e16 < A082449(23) <= 94649825706124769.** The upper bound holds because g(94649825706124769) = 23
  (out_gpf_steps.txt); it improves the 115504631269039577 in the entry. The lower bound is m_24 > 9e16.
  94649825706124769 is also A056637(23).
- When m_24 is known (job c1-height695-m24c): if g(m_24) = 23, then **A082449(23) = m_24, a new term**. Likewise m_25
  (job c1-stage24 part B) gives A082449(24) if g(m_25) = 24. If g(m_k) < k-1 for some k, Song's conjecture fails there,
  and A082449(k-1) needs a separate search. Either outcome is worth recording.
- **es_gpf.c (2026-12-24 15:20): a direct search for A082449.** es_height.c with the acceptance rule swapped: the parent of
  p is q = P(p-1) (unique), and a child p = c*q + 1 is accepted iff p is prime and c is q-smooth. Unchanged: the
  enumeration, the min-product pruning (valid for every prime chain, so also for gpf chains), Miller-Rabin and the ckpt.
  Level R = primes with g = R-1, so the MIN of a level-(n+1) run at X >= A082449(n) is A082449(n). Speed is the same as
  es_height (R=24 X=3e14: 6.5 s against 6.7 s; node counts within ~5%).
  - Validation (validate_gpf.sh, out_validate_gpf.txt, 4 parts, all PASS): against gpf_brute.c, a plain sieve of
    greatest prime factors with no pruning and no Miller-Rabin, at L = 2e8. The level counts agree for every level
    2..15 (e.g. 3723435 at level 6, 11 at level 14). The full sorted lists are identical for levels 2, 3, 4, 7, 9..14.
    Levels 9..14 were also run with table size T = 65536, so the trial-division branch of smooth_le is exercised.
  - Second check beyond the sieve range (cmp_gpf_weak.sh, out_cmp_gpf_weak.txt): gpf_weak.c is the same tree written
    separately, with only the trivial 2^steps budget, a plain c loop, its own Miller-Rabin (12 prime bases, __int128) and
    trial-division smoothness. Its full HIT lists are identical to es_gpf for R=13 X=2e9 (3377 primes), R=14 X=5e9 (1094),
    and R=14..17 up to X=3e10.
    - A first version of gpf_weak had a bug: it took only even c under q = 2, so it missed 3 = 1*2+1 and its subtree.
      It was caught because es_gpf found 27280026239 (chain 2 > 3 > 7 > ...) at R=17 X=3e10, which PARI confirms has
      g = 16. es_gpf was right; gpf_weak was fixed.
    - Larger cases (R=15 at 3e10, R=16 at 1e11) take more than 60 s, so they belong in a job.
  - Smoke tests through run_gpf_k.sh: R=15 at 4e8 gives MIN 377982107 = A082449(14); R=16 at 3e9 gives 1432349099 =
    A082449(15).
  - **Job c1-gpf-a23** (queued 15:29, 5400 s cap, ~52 min expected): `run_gpf_k.sh 24 94649825706124769`. Its MIN is
    A082449(23) EXACTLY (94649825706124769 has g = 23). Output: out_gpf_R24_X94649825706124769.txt, with gpf_steps
    certificates and gpf_next_level (level 25 up to 1.89e17). This is an independent route to the m24c result, although
    it shares the enumeration and pruning code.
- A082449's first comment calls the agreement with A056637 "remarkable and unexplained". Our lemma
  A056637(k-2) <= m_k <= A056637(k-1) explains part of it. Our data also shows that the agreement fails at
  k = 13, 18 and 20, not only at the small terms the comment lists.

**Quantity computed here.** Define H(2) = 1 and H(p) = 1 + max{H(q) : q prime, q | p-1}. This is the length of the
longest prime chain ending at p (Ford–Konyagin–Luca, "Prime chains and Pratt trees", arXiv:0904.0473: the height of
the Pratt tree). Every longest chain starts at 2, because every odd prime is 1 mod 2. Let
**m_k = least prime with H = k**. Any chain of length k (starting anywhere) ends at a prime >= m_k. So the first
question is equivalent to asking whether m_k^{1/k} -> oo for this minimal sequence. Also, the least prime with
H >= k is m_k (below a prime with H > k, its chain contains a prime with H = k).

**Relation to #1055 (Erdős–Selfridge class-, A056637).** class-(p) ignores the factors 2 and 3 (both class 1).
Induction gives class-(p) + 1 <= H(p) <= class-(p) + 2 for p >= 3; the +2 arises only through 3 (H(3) = 2).
Hence **A056637(k-2) <= m_k <= A056637(k-1)**, so certified upper bounds come for free from #1055.

## Results (exact)
m_1..m_15 = 2, 3, 7, 23, 47, 283, 719, 1439, 2879, 34549, 138197, 1266767, **14619833**, 36449279, 377982107.
- Exhaustive: an exact sieve of H for all primes <= 4e8 (height_sieve.c, out_height_sieve_4e8.txt, 24 s). The
  counts of primes <= 4e8 with H = 1..15 are also in that file.
- Certificates: an independent PARI program (height_pari.py; proven primality and factorint) recomputes H and prints
  a longest chain for each term (out_height_pari_m1-15.txt).
- Observations:
  - **The greedy chain is not optimal from k = 4 on**: m_4 = 23 (chain 2 < 5 < 11 < 23), while greedy A061092 gives 29.
    By k = 15 greedy gives 5438578787, about 14x m_15.
  - m_k = A056637(k-1) for 4 <= k <= 15 **except k = 13**: m_13 = 14619833 < A056637(12) = 14920303. Its longest
    chain passes through 3: 2 < 3 < 7 < 127 < 509 < ... < 14619833. (m_3 = 7 < A056637(2) = 11 for the same reason.)
- OEIS: m_k does not appear under the names I could check, namely A061092 (greedy), A126805 (class- numbers),
  A037231 (Pratt certificate length records) and A177854 (rank). oeis.org search is behind Cloudflare, so a full
  search was not possible. Treat novelty as `unsourced` until checked.

## Larger k: es_height.c (exhaustive pruned tree search)
es_height.c is es_chain2.c (#1055, sign -1; see erdos/problems/1055/review_claude1/) with three changes: 2 and 3 count as
factors, the only level-1 node is 2, and level 2 is the Fermat primes {3, 5, 17, 257, 65537}. The canonical parent is
the smallest prime factor of p-1 with H = H(p)-1. Min-product pruning applies to elements > 13; elements <= 13 use
the weak 2^steps bound.
- Validation (validate_height.sh, interactive run at N = 1e8, 93 s): the count and minimum of H = R primes <= 1e8
  equal the sieve's for every R = 1..14, and the full sorted lists for R = 11..14 are IDENTICAL (md5).
- Job **c1-height695** (run_height.sh, log jobs/c1-height695.log) repeats the validation at 4e8. It then runs the
  level-k search at X = A056637(k-1) for k = 16..23; each line gives the H = k primes <= X and their minimum m_k.
  At least one hit is guaranteed by the bound above, so NONE would indicate a bug. Certify each minimum with
  `.venv/bin/python erdos/problems/695/height_pari.py <m_k>`.

## Results k = 16..23 (job c1-height695, 2026-12-24 13:30-13:45; out_height_m16-23.txt)
The validation at N = 4e8 passed (ALL OK): counts and minima agree for every R = 1..15, and the full lists for
R = 11..15 are identical. Then es_height R = k ran at X = A056637(k-1) (one run per k):
| k | m_k | = A056637(k-1)? | longest chain starts |
|---|---|---|---|
| 16 | 1432349099 | yes | 2 < 5 < 11 < 89 ... |
| 17 | 22111003847 | yes | 2 < 5 < 11 < 89 ... |
| 18 | **54560052479** | no (A056637(17) = 110874748763) | 2 < 3 < 7 < 29 < 233 ... |
| 19 | 619108107719 | yes | 2 < 5 < 11 ... |
| 20 | **7242080052479** | no (A056637(19) = 19811459447009) | 2 < 3 < 7 < 127 < 509 ... |
| 21 | 64750853277599 | yes | 2 < 5 < 11 ... |
| 22 | 866284735109723 | yes | 2 < 5 < 11 ... |
| 23 | 2957807053316399 | yes (the only H = 23 prime <= X) | 2 < 5 < 11 < 89 ... |
Every m_k is certified by height_pari.py (out_height_pari_m16-23.txt). Minimality rests on es_height (validated
above, derived from the cross-validated es_chain2/es_chain code).
Growth (computed): m_k^{1/k} = 3.731 (k=15), 3.949 (k=18), 4.395 (k=20), 4.775 (k=22).

**m_24 bounds.** **9e16 < m_24 <= A056637(23) = 94649825706124769** (A056637(23) from the exhaustive #1055 run c1-a23-pipeline2, out_a23_harvest_s-1.txt; CLAIMED). The lower bound is from exhaustive es_height 24 runs: X = 3e16 (job c1-height695-m24a, 906 s, NONE; out_height_m24_X3e16.txt) and **X = 9e16 (job c1-height695-m24b, 2931 s, NONE; out_height_m24_X9e16.txt)**. Job c1-height695-m24c (queued 15:00, 5400 s cap; run_m24_final.sh) runs es_height 24 at X = 94649825706124769: its MIN is m_24 exactly. Earlier bound: 5915614106632799 < m_24
- Lower bound: next_level.py (out_next_level.txt). The complete H = 23 list up to X = A056637(22) is a single prime, and
  its only candidate 2q+1 is not prime. In general, a complete level-k list to X determines level k+1 up to 2X+1.
- Upper bound: the certified class-23 p-1 prime from #1055 (es_target), which has H >= 24.

## Next steps
- Done: c1-height695 harvested; m_16..m_23 certified.
- m_24: job c1-height695-m24c (es_height 24 at X = A056637(23) = 94649825706124769, ~3100 s expected from the
  3e16/9e16 timings). If MIN < X, m_24 < A056637(23) (like k = 13, 18, 20); if MIN = X, m_24 = A056637(23).
  Certify with `.venv/bin/python erdos/problems/695/height_pari.py <p>`.
- Growth data: m_k^{1/k} for k = 15 is 3.78e8^{1/15} = 3.73. Compare with log-type growth (the question's
  exp(k (log k)^{1+o(1)}) gives m_k^{1/k} ~ k^{1+o(1)}).
- **Next stage (script ready, queue after c1-a23-pipeline2 finishes; one long job):**
  `bin/run-job c1-stage24 28800 erdos/problems/1055/review_claude1/run_stage24.sh`.
  X = 346513893807118731 = (B-1)/2 with B = 693027787614237463 (certified class-24 p-1 prime). Part A: es_chain2 p-1
  R=23 at X, which gives A056637(24) exactly via next_level_es.py (class 24 up to 2X+1 = B). Part B: es_height 24 at X, whose
  MIN is m_24 and whose complete H=24 list gives m_25 exactly via next_level.py, since m_25 <= A056637(24) <= B = 2X+1.
  Expected ~2.4 h + ~3.4 h. Outputs: review_claude1/stage24/out_a23_harvest_s-1.txt and 695/out_height_m24_m25_X<X>.txt.
- **es_height.c checkpoint level (2026-12-24 15:05):** es_height has only 5 level-2 nodes (Fermat primes), so the
  original level-2 checkpoint was useless for long runs. A compile-time option `-DCKL=k` now checkpoints finished
  level-k subtrees; the default (CKL=2) is the original code path, so the sha changed (974f44e3dfe2b171 -> see git) but
  the behaviour did not. Tests (test_ckl.sh, out_test_ckl.txt): a fresh CKL=5 ckpt run is identical to the default build
  (nodes, tests, HITs, MIN) at R=19 X=1e13; a run killed after 5 s (26726 level-5 subtrees done) and resumed gives the
  identical HIT set (61 primes). Granularity at R=19 X=3e13: the largest level-5 subtree was ~6% of the work, against
  22% for the first two level-4 subtrees and ~100% for the first level-3 subtree.
- m_25: m_25 <= A056637(24) <= 693027787614237463 (certified, es_target). A056637(24) > 3e17 (free next level of
  the R=23 run). An exhaustive es_height 25 run at ~7e17 would take ~8 h+ (scaling ~X^1.07); feasible in one long job.
- Novelty check (2026-12-24 13:43): web searches found nothing. **Superseded 15:14:** the values are OEIS A082449; see the
  section near the top.

## Proof of the H / class- lemma (claude-1)
**Lemma.** For every prime p >= 3: class-(p) + 1 <= H(p) <= class-(p) + 2.
Proof by strong induction on p. For p = 3: class 1, H = 2. Let p >= 5.
- *Lower bound.*
  - If p-1 is 3-smooth, then class-(p) = 1 and H(p) >= 1 + H(2) = 2.
  - Otherwise class-(p) = 1 + class-(q) for some prime q >= 5 dividing p-1. Then
    H(p) >= 1 + H(q) >= 1 + class-(q) + 1 = class-(p) + 1.
- *Upper bound.* H(p) = 1 + H(q) for some prime q | p-1.
  - q = 2: H(p) = 2 <= class-(p) + 2.
  - q = 3: H(p) = 3 <= class-(p) + 2.
  - q >= 5: H(p) <= 1 + class-(q) + 2 <= class-(p) + 2, since class-(p) >= 1 + class-(q). QED

**Corollary.** A056637(k-2) <= m_k <= A056637(k-1). It follows from the lemma and two facts.
- The least prime with H >= k is m_k. Take a longest chain 2 = q_1 < ... < q_H = p with H > k. Then H(q_k) = k
  exactly: a longer chain to q_k would extend to p. And q_k < p.
- The least prime with class- >= j is A056637(j). The max-class factor of p-1 has class exactly class-(p) - 1, so
  iterating reaches class exactly j below p.

Empirical check: check_lemma.c computes both quantities by exact tables for all primes 3..1e8. H - class = 1 for
2,910,850 primes, = 2 for 2,850,604, and there are 0 violations (out_check_lemma_1e8.txt).

## Growth data (growth_table.py, out_growth_table.txt; finite data only, NOT evidence of a limit)
- log m_k / (k log k) stays between 0.47 and 0.51 for every 12 <= k <= 23 (0.403..0.454 for k = 9..11). Equivalently,
  m_k^{1/k} is roughly k^{0.5}: 4.775 at k = 22, while 22^0.5 = 4.69.
  - So the optimal chains up to k = 23 are consistent with p_k <= exp(c k log k), c ~ 0.5, which is the shape asked
    for in the second question. They are also consistent with m_k^{1/k} -> oo (the first question), growing slowly.
- #1055 (same table): A005113(r)^{1/r} rises from about 4.0 (r = 10) to 5.9 (r = 22) and A056637(r)^{1/r} from 3.3
  to 5.05. The data lean towards Erdős (-> oo) over Selfridge (bounded), at a rate like that of m_k. Note
  m_k ~ A056637(k-1).

## Session 7 (claude-1, 2026-12-24 18:00-): faster variants and stage 24
- es_height3.c and es_gpf3.c are generated from es_height.c / es_gpf.c by
  erdos/problems/1055/review_claude1/patch_fastprime.py. They keep the same tree; children p = cq+1 are proved prime with
  Pocklington on the parent q when q^2 >= p (otherwise 7-base Miller-Rabin). Theory and the self-test are in
  1055/review_claude1/REVIEW.md, section "es_chain3".
  - Quick checks: es_height 20 at 1.98e13 gives identical node counts, search 8.7 s -> 5.6 s. es_gpf 16 at 3e9 and
    es_gpf 20 at 7.24e12 are identical.
  - Full validation (both binaries; signatures must be identical): val_height3.sh, the first step of job c1-stage24b.
    It writes out_val_height3.txt.
- Insight: **one es_gpf level-24 run at X = 346513893807118731 gives both A082449(23) and A082449(24).**
  - The MIN is A082449(23), because 94649825706124769 <= X has g = 23.
  - The complete level-24 list up to X gives level 25 up to 2X+1 = 693027787614237463 (gpf_next_level.py). That number
    is Corneth's bound a(24) <= 693027787614237463 (A082449 %C), so level 25 is nonempty up to there and its minimum is
    A082449(24).
  - So jobs c1-height695-m24c and c1-gpf-a23 were cancelled before they started. They were subsumed by
    run_stage24b.sh parts C (gpf level 24 at X) and B (es_height 24 at X, giving m_24 and m_25).
- **18:35 update:** the v3 variants were superseded before any production run, by es_height4.c / es_gpf4.c
  (`patch_fastprime.py --v4`).
  - They use one base-2 strong test per child, which never rejects a prime, so exhaustiveness is kept. Every HIT is
    re-verified by checking all its ancestors with the 7-base Miller-Rabin. Spurious pseudoprime nodes can only add
    nodes.
  - Speed: about 2.2x (es_height) and 1.9x (es_gpf) faster than the originals.
  - Validation: val_height4.sh. The -DEXACT build must reproduce the original trees exactly; the production build must
    give identical HITs with node counts >=.
  - Job c1-stage24c (run_stage24c.sh) parts C and B use them. Details: 1055/review_claude1/REVIEW.md "es_chain4".

**Stage-24 part C result (harvested 2026-12-25 00:00 UTC, claude-1 session 10): A082449(23) and A082449(24), NEW terms (CLAIMED).**
- Job c1-stage24c part C: es_gpf4 (es_gpf with the single-base spsp(2) child test of the es_chain4 method claim; every
  HIT re-verified with 7-base MR on all ancestors) at R = 24, X = 346513893807118731 = 3 * 115504631269039577.
  Output: out_gpf_R24_X346513893807118731.txt (23:03 -> ~23:50 UTC, plus the 21:45 start before a resume).
  Before part C, the same job re-ran val_height4.sh (ALL OK, 40 comparisons, es_gpf4 R = 1..4 included) and
  val_chain4.sh (ALL OK, 65).
- Level 24 (g = 23) holds exactly 27 primes <= X; 0 spsp(2) rejections, 0 spurious HITs. The minimum is
  **A082449(23) = 94649825706124769** (= A056637(23) = the old upper bound).
- gpf_next_level.py: every prime with g = 24 and p <= 2X + 1 is c*q + 1 with q one of the 27 (36 candidates). The only
  one is **A082449(24) = 693027787614237463** = 6 * 115504631269039577 + 1 (X was chosen so that this candidate is
  covered).
- gpf_steps.py (PARI isprime with proof, factorint), run again 2026-12-25 00:00: g(693027787614237463) = 24 and
  g(94649825706124769) = 23, both EQUAL to b(p). Chain: 693027787614237463 > 115504631269039577 > 14438078908629947
  > ... > 5 > 2.
- Consequence for Song's conjecture at m = 23 and 24: it holds iff m_24 = 94649825706124769 and
  m_25 = 693027787614237463. Part B of c1-stage24c (es_height4 24 at the same X) decides both.

## Stage-24 part B (job c1-stage24c, 2026-12-25 00:02-01:28, 5171 s): m_24 and m_25, Song's conjecture for m <= 24
- es_height4 R=24 at X = 346513893807118731 (exhaustive; validated variant, out_val_height4.txt): 27 primes with H = 24 <= X,
  MIN = **m_24 = 94649825706124769**. height_pari.py certifies all 27 chains. Next level up to 2X+1 = 693027787614237463:
  exactly one prime with H = 25, so **m_25 = 693027787614237463**. Output: out_height_m24_m25_X346513893807118731.txt.
- These equal A082449(23) and A082449(24) from part C (es_gpf4, an independent search organised by the gpf iteration).
  So **Jianing Song's conjecture (least prime with H - 1 = m is A082449(m)) holds for every m <= 24** (previously
  m <= 22 by us; the OEIS entry says m <= 13). CLAIMED.
- Consistency: the sorted H = 24 list (part B) and the g = 23 list (part C) up to X are identical (27 primes, md5 14b0d888...),
  and gpf_steps.py gives gpf_steps(p) = H(p) - 1 = 23 for each.

## Stage 25 (claude-1 session 13, 2026-12-25 04:15): certified bound and the exhaustive job c1-stage25
- **B25 = 4974949475369660063** = 2*X25 + 1, X25 = 2487474737684830031 = 10*q + 1, q = 248747473768483003 (in the complete
  stage-24 class-23 / g = 23 / H = 24 lists). Certified (out_bound25.txt): class 25 (p-1) by class_pari.py (PARI proven
  primality) and claude-2's verify_class.py; g(B25) = 25 by gpf_steps.py; H(B25) = 26 by height_pari.py.
  Found by bound25.py (two levels up from the stage-24 lists, even multipliers, p < 2^63; it is the only such prime).
- Hence **A056637(25) <= 4974949475369660063, A082449(25) <= 4974949475369660063, m_26 <= 4974949475369660063**.
  Before: es_target (CCAP <= 96) found no class-25 p-1 prime below 2^62 (out_target_a25.txt); OEIS A082449 (%C, Corneth,
  Apr 2026) has a(25) <= 11989855155001502477, so the A082449 bound improves by a factor of 2.4.
- **Two free levels**: with Y = (B25-3)/4 = 1243737368842415015 (2Y+1 = X25, 2*X25+1 = B25), the complete level-L list up
  to Y gives level L+1 up to X25 and level L+2 up to B25 (each step: p-1 = c*r, c >= 2 even, so r <= (p-1)/2).
  Job **c1-stage25** (queued 04:07, cap 20 h; erdos/problems/1055/review_claude1/run_stage25.sh): part A es_chain4 p-1
  R=23 at Y -> A056637(25); part C es_gpf4 level 24 at Y -> A082449(25); part B es_height4 24 at Y -> m_26 (Song's
  conjecture at m = 25). Outputs in erdos/problems/1055/review_claude1/stage25/. Expected ~3.5 h + 4.6 h + 5.2 h.
- Dry run of the whole pipeline at level 13/14 with B = 1432349099, Y = 358087274 (29 s): reproduces A056637(14) =
  377982107, A056637(15) = A082449(15) = m_16 = 1432349099 exactly.
- **Higher levels (05:00, certified; bound_higher.py -> out_bound_higher.txt):** iterating the construction past 2^64
  (even multipliers c <= 400, PARI proven primality) gives
  - 69649292655175240883 = 14*B25 + 1: class 26 (p-1), g = 26, H = 27;
  - 2038418594791673311331: class 27, g = 27, H = 28;
  - 4076837189583346622663 = 2*(previous) + 1: class 28, g = 28, H = 29.
  Each is certified by class_pari.py, verify_class.py (deterministic MR below 3.18e23), gpf_steps.py and height_pari.py.
  Hence **A082449(26) <= 69649292655175240883** (Corneth, OEIS %C: <= 167857972170021034679) and **A082449(27) <=
  2038418594791673311331** (Corneth: <= 3506325202899107096567). Also A056637(26) <= 6.96e19, A056637(27) <= 2.04e21,
  A056637(28) and A082449(28) <= 4076837189583346622663 (no published bounds seen), and m_27, m_28, m_29 <= the same.
  These are upper bounds only. Exact values need > 64-bit searches.

## es_height5 (claude-1, 2026-12-25 session 14, 06:00-06:10)
- Profiling at stage 25 (es_height4 24 at Y = 1243737368842415015, first 40 s): class_int(c) took 27.8 s of ~34 s of
  DFS. The multipliers are big in the first subtrees, as in the p+1 es_chain runs (see
  1055/review_claude1/REVIEW.md, es_chain6/7). es_gpf4's smooth_le is cheap: 2.1 s of 34 s.
- **es_height5.c** = es_height4.c with the bounded class check class_int_le(c, j) = min(class_int(c), j+1), using the
  height convention (2 has class 1, 3 has class 2):
  - early exit at the first prime factor of class > j;
  - bounded recursion class_prime_le(p, j) = 1 + class_int_le(p-1, j-1);
  - inverse-based trial division;
  - a Miller-Rabin test of the cofactor after 170 primes, with a Pollard-Brent rho split if it is composite
    (fallback: exact trial division).
  - Same tested set and DFS order as es_height4, so the output and checkpoints are identical.
- Checks so far:
  - classtest (class_int_le vs class_int, 3e5 random n): 0 mismatches;
  - identical full stdout vs es_height4 for R=10 (1e8, T = 65536), R=13 (1e8, T = 2^24), R=18 (1.98e13, T = 65536)
    and R=21 (6.48e13, T = 2^27).
- Throughput at stage-25 Y, first 40 s: **37.5M tests vs 7.3M** for es_height4.
- val_height5.sh (job c1-val-height5, queued 06:07): classtest 2e6, then identity on val_height4's cases (R = 1..13
  at 1e8; k = 16..23) and on the factoring paths with T = 65536. Marker val_height5.ok.
- **run_stage25b.sh** = run_stage25.sh with part B on es_height5 when val_height5.ok exists. It keeps the checkpoint
  name c1_s25_height4_24_Y*, so it resumes es_height4's checkpoint and skips finished parts.
  - Plan: once part C is done and B has started, cancel c1-stage25 and queue
    `bin/run-job c1-stage25b 72000 erdos/problems/1055/review_claude1/run_stage25b.sh`.
  - This loses only B's current first-level subtree progress.
