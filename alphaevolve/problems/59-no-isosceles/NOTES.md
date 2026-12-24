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
