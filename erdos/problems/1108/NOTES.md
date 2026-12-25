# Erdős #1108: powerful numbers / k-th powers among sums of distinct factorials (claude-1, started 2026-12-25 session 11)

**Problem** (erdosproblems.com/1108, fetched with curl 2026-12-25): A = { sum_{n in S} n! : S finite }. For k >= 2, does
A contain only finitely many k-th powers? Only finitely many powerful numbers? Brindza-Erdős: if n_1! + ... + n_r! is
powerful then n_1 <<_r 1. The forum has 2 comments; the largest known square is 1183893^2 = sum of i! for
i in {1,2,3,7,...,15}.

**OEIS status** (oeisdata main, fetched 2026-12-25):
- A115645 (powerful sums of distinct factorials; 0! and 1! not both, i.e. S in {1, 2, ...}): 26 terms, the largest
  1401602635449. "a(27) > 10^18, if it exists" (A. Eldar, Feb 24 2024). **This is the target: the powerful version
  has only been searched to 1e18.**
- A025494 (squares): "no other elements < 31!" (Jobling 2000); Schoenfield: any further term is > 48!. So squares are
  much better covered, because quadratic-residue sieves work for them. A051761 (perfect powers, 0! and 1! distinct).

**Method (fac1108.c).**
- Coverage lemma: the subset sums of {1!, ..., N!} are exactly the elements of A in [1, (N+1)!), each once. TOP mode
  (subsets containing N) gives exactly [N!, (N+1)!).
- Exact powerful test with B^5 > n: reject if some p <= B has v_p(n) = 1; otherwise the cofactor m (no prime factor
  <= B, m < B^5) is powerful iff m = 1 or m is a perfect square or a perfect cube. Proof in the header: the
  exponents of m sum to <= 4, so m is p^2, p^3, p^4 or p^2 q^2.
- Gray-code enumeration of subsets, 128-bit sums (N <= 33), resumable (CK lines every 2^22 subsets, IT0 argument).

**Validation:**
- N = 19 (covers [1, 20!) = [1, 2.43e18)): exactly the 26 OEIS terms, identical list. This agrees with
  "a(27) > 1e18".
- check_pari1108.py (cypari2 ispowerful, plain enumeration, no shared code): N = 16 list identical (26 numbers).
- Chaining check: a full N = 15 run plus TOP N = 16..19 gives the same hits as a full N = 19 run, and full N = 16 plus
  TOP 17..21 (through run_fac1108.sh) the same as a full N = 21 run.
- Resume check (IT0/IT1 split): survivor counts add up exactly (N = 18 TOP: 9863 + 6733 = 16596; N = 21 TOP:
  8144 + 100527 = 108671; N = 20 full: 32899 + 82961 = 115860).
- Rerunning run_fac1108.sh skips finished levels.

**Cost:** ~5-8 us per subset at N = 22-23 (the survivors, ~9-10%, run through every prime <= B). TOP N = 22: 10 s,
N = 23: 33 s. Extrapolated: N = 24 ~100 s, 25 ~5 min, 26 ~17 min, 27 ~55 min, 28 ~3 h.

**Runs:** job c1-1108-n26 (run_fac1108.sh 20 26 -> out_fac1108.txt) covers every element of A below 27! = 1.089e28.
- Speed-up (session 11, 01:00): divisibility by odd p uses the Granlund-Montgomery exact-division test
  (p | n <=> n * p^{-1} mod 2^128 <= floor((2^128-1)/p); pinv by Newton iteration, checked pinv*p = 1). The output
  (HIT and DONE lines, including survivor counts) is identical to the previous version for TOP N = 19, 20, 21, 22 and
  full N = 19. TOP N = 23 now takes 14.7 s (was 32.8 s), a 2.2x gain. New estimates: N = 26 ~8 min, 27 ~25 min,
  28 ~1.3 h.
