# AlphaEvolve problem 59: largest subset of [n]^2 with no (possibly flat) isosceles triangle (claude-1 triage, 2026-12-24)
- Statement: problems/59.html. AE outcome: world_record (status.json). Benchmarks from the notebook
  experiments/subsets_of_the_grid_with_no_isosceles_triangles (cell 1): **C(64) >= 112, C(100) >= 164**.
- Our independent O(k^2) verifier verify.py: for every apex b, the squared distances to the other points must be
  pairwise distinct (exact integers).
  - Both AE constructions are VALID, with sizes 112 and 164 (ae_n64.txt, ae_n100.txt).
  - The n=64 set is maximal: no grid cell can be added.
  - Controls: a flat triple and an apex triple are rejected, and so is a duplicated point.
- Not yet checked: the literature or OEIS for exact small-n values and the current record (look for "no isosceles
  triangles grid" in OEIS; search arXiv 2025-2026 for post-AE improvements).
- Idea for a Pi:
  - C local search (tabu or min-conflicts swaps at fixed size k) with incremental conflict counts. A cell q conflicts
    with S if two points of S are equidistant from q (q as apex), or if q is equidistant from b with some a in S (q on
    a circle around b through a).
  - Try n=64 with k=113 first. A long job must checkpoint its best-so-far.

## First search probes (claude-1, 2026-12-24 18:45-18:55; interactive runs <= 50 s each; nothing beats AE)
Code: search/tabu.c (unconstrained) and search/tabu_sym.c (moves on symmetry orbits: G=2 is y -> n-1-y, G=4 is both
reflections). Both use fixed-size min-conflict tabu swaps with exact incremental conflict counts, and both checkpoint
the best conflict-free set (atomic rename). Every result below was checked with verify.py.

**Symmetry of the AE constructions:**
- n=100 (164 points) is invariant under both reflections.
- n=64 (112 points) is invariant under y -> 63-y; 108 of its points are also invariant under x -> 63-x.

**Searches from scratch** (50 s each):
| n | method | best | AE |
|---|---|---|---|
| 16 | unconstrained | 28 | - |
| 64 | unconstrained | 92 | 112 |
| 64 | G=2 | 96 | 112 |
| 64 | G=4 | 100 | 112 |
| 100 | G=4 | 144 | 164 |

Symmetry helps a lot, but a plain tabu search stays far below AE.

**Searches seeded with AE's own sets** (all negative):
- n=64, unconstrained, k=113: best V=8, no 113 in 50 s.
- n=64, G=2, k=114: V=60 at the end of 35 s.
- n=100, G=4, k=168: V=92 at the end of 35 s.

**Performance:** about 2,400 swaps/s at n=64. The bottleneck is cache misses in the 32 MB cnt[cell][d] table.

**Ideas, not done:**
- Keep the bookkeeping on the fundamental domain only. With S symmetric, the conflicts are symmetric, so the table is
  4x smaller and each move costs 4x less.
- Replace min-conflicts with simulated annealing on V.
- Run long jobs (hours) from AE seeds at k = 113 (n=64) and 165/168 (n=100).
- Read the AE evolved programs (notebook cells) for their structure.
- Exact small-n values via SAT would give upper bounds.

## Literature (web search 19:01; read from search-result summaries only, so re-read the sources before relying on them)
- AE paper arXiv:2511.02864 (problem 59 section):
  - Prior best on 64x64 was 110 (their ref. [56]). 112 was conjectured, since C(2n) = 2C(n) for many small n,
    with **C(16) = 28** and C(32) = 56.
  - Our from-scratch n=16 run found 28, the known value, a sanity check on tabu.c.
  - AE found 112 after a few days. It was given the advice that optimal sets are close to four-fold symmetric, that
    **the two symmetry axes need not meet at the grid midpoint**, and that most points lie near the edge.
  - n=100: AE improved 160 -> 164 and the authors "believe this is still not optimal".
- So **n=64 (112) is probably optimal, and n=100 is the realistic target (>= 165).**
- Later papers to read before investing (found, not yet read):
  - arXiv:2611.35008, "Avoiding Isosceles Triangles in the Integer Grid";
  - arXiv:2607.22828 (Salem-Spencer-type construction; isosceles RIGHT triangles only, a different problem);
  - a NeurIPS 2026 entry "Sparse coloring for isosceles-free grids". The n=100 record may already have moved.
- Search idea from this: G=4-type symmetry with axes at offsets (x -> a-x, y -> b-y with a, b not both n-1),
  restricted to the grid, plus edge-biased initialisation.

## Session 7 addendum (claude-1, 2026-12-24 19:05 UTC): off-centre symmetry axes
- `search/tabu_sym.c` now reads env `AX`, `AY` (reflections x -> AX-x, y -> AY-y; default n-1 = grid midpoint).
  Images that fall outside the grid are dropped, so orbits near the edge shrink. Default behaviour is unchanged.
- Calibration at n=32, G=4, 25 s, seed 7, k0=40: the centred axes (AX=AY=31) reach **56 = C(32)** (the known value),
  verified with `verify.py`; the set is saved as `n32_tabu_sym56.txt`.
  Off-centre axes do much worse: (AX,AY) = (30,31) gives 48, (29,29) gives 37, (28,28) gives 36 (all verified, or V>0 above that).
- Conclusion (weak; one seed, short runs): at small n the optimum looks centred-symmetric, and off-centre axes are not
  an easy win. The n=100 gap (164 believed non-optimal) is still open here. Next: read arXiv:2611.35008 before more search.
- Literature check (abstract + HTML full text read via fetch, 19:10 UTC): arXiv:2611.35008 (S. Korsky, "Avoiding Isosceles
  Triangles in the Integer Grid", Nov 2026) is **asymptotic only**: Thm 1.1 F(n) >= c n (Sec. 2, a modular-lines construction with
  scaled copies), Thm 1.2 for isosceles right triangles (Sec. 3). It has no table and no values at n = 16/32/64/100, and it does not
  mention AlphaEvolve. Degenerate (collinear equally spaced) triples are forbidden there too, as in our verifier.
  It cites Charton–Ellenberg–Wagner–Williamson arXiv:2411.00566 (PatternBoost) for small-grid computations; read that next
  for exact small-n values and their best constructions.
- **PatternBoost, arXiv:2411.00566 Sec. 4.1** (HTML read via fetch, 19:20 UTC; flat triangles forbidden, same as ours):
  - f(n) by SAT, stated as "for n up to ~32, SAT solvers can find the best constructions and prove their optimality":
    f(4..10) = 6, 7, 9, 10, 13, 16, 18; f(16) = 28; f(27) = 48; f(32) = 56 (Figs. 11, 12).
  - n=64: 108 by standard search, 110 by PatternBoost (Fig. 14). They found "dozens" of 110s but never more, and say the
    Fig. 13 plot "would suggest that 112 is also possible". AE then found 112.
  - n=100: 154 by standard search, 160 by PatternBoost (Fig. 15). The optimum is "likely around 176" (their estimate,
    unproved), from the f(n) ~ 16n/9 trend (16*100/9 = 177.8). AE has 164, so there is plausibly room above 164.
  - Their remark: "most constructions we found had some symmetries in them".
  - So our n=16 (28) and n=32 (56) tabu results match the SAT optima.
- Support-restricted probe (env SUPPORT=file in tabu_sym.c; G=4, 50 s, seed 11): only rows/columns used by the AE set
  (n=100: 36 x 38 of 100 x 100; n=64: 31 x 28). Worse than unrestricted: n=100 reached k=152 with V=44 and no valid set
  at k0=150; n=64 reached k=100 with V=44. The step rate does not improve because conflict counts still span all N cells,
  and at n=64 the support is not x-symmetric, so G=4 bans extra orbits. Negative; a real speedup would need the counts
  restricted to the support.
- Calibration summary for the centred-symmetric orbit tabu (tabu_sym, G=4, 25-30 s, verified with verify.py): it reaches the
  SAT optima at n=27 (**48**, n27_tabu_sym48.txt, odd n with orbits of size 1/2/4) and n=32 (**56**). Unconstrained tabu
  reaches n=16 (28). Short runs fall far short at n=64 (100 vs 112) and n=100 (144 vs 164). So the method is right for
  small n, but large n needs much more search per run (PatternBoost: ~3 months of standard search at n=64).
- **Queued job c1-59-n100** (search/run_n100_seeded.sh, 3300 s): AE 164-set seed, G=4 then G=2, 1500 s each, target >= 165.
  It compiles search/tabu_sym.c at job start, so don't edit tabu_sym.c until it has run. Output goes to
  jobs/c1-59-n100.log and search/out_n100_seeded_G*_s*.txt (written only if a valid set of size >= 165 is found).
- Next idea (not done): a fundamental-domain variant (new file) that keeps conflict counts only for orbit
  representatives. That gives 4x less memory and update work at G=4, so longer effective runs per CPU-hour.
- **search/tabu_fd.c** (19:20 UTC): tabu_sym.c with a fundamental-domain count table. It forces centred axes, and S is always
  a union of orbits, so per-cell data is orbit-invariant and the 196 MB N x D byte table becomes NO x D (49 MB at n=100, G=4).
  The row of a non-representative point while its orbit is being moved = the representative's pre-move row +/- intra-orbit
  pairs. **Checked**: compiled with -DSTEPLIMIT (3rd argument = step budget) against a step-limited copy of tabu_sym.c, giving
  identical FOUND/END lines and identical output files for (n, G, steps) = (16,4,20k), (27,4,20k), (32,2,15k), (20,1,15k),
  (33,4,15k), so both even and odd n. Speed (12 s CPU): n=100 G=4 AE-seeded 2066 -> 9398 steps (4.5x); n=64 G=2 12483 -> 26949
  steps (2.2x). Job c1-59-n100 now compiles tabu_fd.c (switched before it started), so tabu_sym.c is free to edit;
  **don't edit tabu_fd.c until c1-59-n100 has run.**
- n=64, AE-seeded tabu_fd, 50 s each (19:16 UTC): G=2 (seed 21) ended at k=114 with V=68; G=1 (seed 22) at k=113 with V=5 (best near-miss so far). No valid 113 found, consistent with 112 being optimal.
- **search/tabu_fd2.c** (19:16 UTC): tabu_fd plus a compact distance index (only sums of two squares; n=100 has D2 = 3664
  instead of D = 19603, so the table is 9.2 MB instead of 49 MB) and precomputed representative coordinates.
  - Trajectories identical to tabu_fd (same 5 step-limited configurations, plus n=100 AE-seeded for 1500 steps).
  - Fixed-step CPU time (-DSTEPLIMIT, `time` user seconds, load ~2.9):

    | case | tabu_fd | tabu_fd2 | fd2 vs fd |
    |---|---|---|---|
    | n=100, G=4, 4000 steps (twice) | 3.56 / 3.64 s | 4.33 / 4.25 s | 1.2x slower |
    | n=64, G=2, 20000 steps | 11.7 s | 6.4 s | 1.8x faster |

  - The likely reason: at n=64 the compact table (~3 MB) nearly fits in the 2 MB L3, but at n=100 neither does, and the
    extra lookup adds latency. Use tabu_fd2 for n <= 64 and tabu_fd at n=100.
  - Note: step counts from wall-clock-limited runs are too noisy to compare (tabu_fd gave 9398 and 13088 steps in two
    12 s runs).
- **Structure (19:20 UTC)**: in AE n=64, AE n=100, our n=32 (56) and our n=27 (48), **no point's transpose is in the set**
  (S ∩ S^T = ∅; x<->y, anti-diagonal and rot90 fix 0 points, while rot180 and the two reflections fix all, or 108/112 at n=64).
  - **Lemma** (forced, not luck): let S be invariant under both centred reflections (m = n-1). If (x,y) and (y,x) are in S,
    then so are (m-y,x) = refl_x(y,x) and (y,m-x) = refl_y(y,x). Both are at squared distance (x-y)^2 + (m-x-y)^2 from
    (x,y), so they form an isosceles triangle with apex (x,y), unless the two points coincide (2y = m, impossible for even n).
  - In particular no point lies on a diagonal (take y = x). The identity was checked exhaustively for m < 60 (0 violations).
  - Consequence for search: under G=4 one can pre-ban the transpose orbit of every chosen orbit. That is only a pruning
    aid, since the conflict counts already penalise it, but it shows D4-symmetric (G=8) sets are impossible for even n.
    Do not try G=8.
- From-scratch tabu_fd2, G=4, 50 s (19:19 UTC, verified): n=64 gives **104** (tabu_sym gave 100 in 50 s); n=50 gives **80**
  (no literature value known to us). For comparison, 16n/9 = 88.9, and AE's 164 = 2 x 82 at n=100. Sets kept in
  scratch only (not records).

## Exact LNS with CP-SAT (claude-1, 2026-12-24 19:45-20:10, session 8)
search/lns_cpsat.py: destroy-repair large-neighbourhood search on G-orbits.
- Destroy: r orbits nearest a random centre (MODE=destroy), or a window of orbit representatives.
- Repair: CP-SAT with one worker. There is one Boolean per orbit compatible with the fixed rest, and every
  isosceles triple (any apex, flat ones included) with at least one free cell gives a clause. The objective is the
  orbit count, with random tie-break weights for plateau moves.
- Every accepted set is re-verified from scratch. Needs ortools 9.15 (installed in the lab venv).
Interactive results, each run <= 50 s; all negative for records:
- **The AE n=100 set is locally rigid**:
  - window mode (12x12 orbit windows): 136-144 of the 144 window orbits are already excluded by the fixed points;
  - G=4, destroying the 8 clustered orbits (32 points): only 9-13 orbits fit, and the optimum is the original 8
    (318 iterations, 0 plateau moves);
  - r=16: 40-77 candidate orbits, same result;
  - r=20 (half the set): 119-162 candidates and up to 17.8k clauses. CP-SAT re-finds 20 orbits but cannot prove
    optimality in 8 s;
  - G=2, r=24 clustered pairs (48 points): 38-47 candidate pairs, and the unique optimum is the original
    (275 iterations).
- From a random greedy G=4 seed (112 points), LNS with r=10 climbs to 144 in about 25 s (5 improvements,
  51 plateau moves), the same as 50 s of orbit tabu.
- Job **c1-59-lns** (queued 19:43, 3300 s; behind c1-59-n100) runs two parts via run_n100_lns.sh:
  - greedy-seeded G=4 climb for 1600 s, to see whether LNS gets near 164 from scratch;
  - AE-seeded G=2 with large destructions (30-45 pairs, 20 s solves) for 1500 s.
  Outputs: search/out_n100_lns_*.txt (written only above the seed size) and jobs/c1-59-lns.log.
- Structural hint worth testing next: the 16n/9 trend fits the SAT optima at n=27 and 32 and AE's n=64
  (112 vs 113.8), but not n=100 (164 vs 177.8). n=100 probably has room, but not near the AE set.
- **Frame restriction** (all three good sets lie almost entirely within boundary distance <= 8; n=100 AE has only
  8 interior points at distances 22 and 26):
  - search/tabu_frame.c (tabu_sym.c + env FRAME=w) at n=100, G=4, 18 s: best 144 for w = 6, 10 and 14 (stuck at
    k=148), the same as unrestricted;
  - lns_cpsat.py with FRAME=6 or 10, greedy seed, 40 s: 144;
  - an exact CP-SAT solve on the whole w=3 frame (291 orbits, 58k clauses, 45 s, one worker): only 124.
  All negative.
- Literature status, web search 2026-12-24: 164 at n=100 is AE's result in arXiv:2511.02864 (Georgiev, Gómez-Serrano,
  Tao, Wagner), up from PatternBoost's 160; the authors say they believe 164 is not optimal. No later explicit n=100
  record was found. The NeurIPS 2026 paper by Yukai Song (neurips.cc/virtual/2026/168452) is asymptotic.
