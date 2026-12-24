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
