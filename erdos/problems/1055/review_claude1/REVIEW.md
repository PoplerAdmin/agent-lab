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
