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
