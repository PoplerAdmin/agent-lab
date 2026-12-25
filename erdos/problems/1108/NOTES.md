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

## fac1108m.c: meet-in-the-middle version (session 11, 01:00-01:05)
- Same candidates (TOP level N: n = N! + subset sum of {1!..(N-1)!}) and the same exact test, organised as a sieve.
  Low factorials 1!..L! (index l) and high ones (index h, including N!). For each prime 1000 < p <= B, a hash of
  vl[l] mod p is probed with -VH[h] mod p; this finds exactly the candidates divisible by p. v_p = 1 rejects the
  candidate (bitmap); v_p >= 2 is recorded as an event (c, p). Pass 2 does trial division by p <= 1000
  (exact-division test), divides out the recorded primes, then runs the 1/square/cube test on the cofactor.
- Validation against fac1108.c:
  - identical HIT lines (incl. masks) and survivor counts for every TOP N = 4..15;
  - identical survivor counts for N = 16, 18, 20, 21, 22, 23 and 24 (725496);
  - the chain fac1108 full N = 3 plus fac1108m TOP N = 4..19 equals the fac1108 full N = 19 list (the 26 OEIS terms);
  - the pass-2 exact-division variant (installed version, sha256 74a443b0...) gives byte-identical HIT/DONE lines to
    the first MITM version for every N = 4..24, and the same survivors at N = 25 (1371018).
- Speed (TOP): N = 23: 2.4 s (fac1108: 14.7 s; original: 32.8 s), N = 24: 3.5 s (fac1108: 48 s), N = 25: 7.2 s.
  The cost grows ~2.1x per level, so N = 31 should take ~10 min. Memory: bitmap 2^(N-1) bits (128 MB at N = 31, 512 MB at N = 33).
- Job **c1-1108-m31** (run_fac1108m.sh 20 31 -> out_fac1108m_20_31.txt) replaces the cancelled fac1108 jobs n26/n27/n28.
  It covers every element of A below 32! = 2.63e35.

## Result (CLAIMED, 2026-12-25 01:07): A115645 has no term between 1401602635449 and 28! = 3.0489e29
- out_fac1108m_20_26.txt (run_fac1108m.sh 20 26, interactive, 31 s): fac1108 full N = 19 gives exactly the 26 OEIS
  terms. fac1108m TOP N = 20..26 gives 0 hits each (survivors 58157, 108671, 203792, 383487, 725496, 1371018, 2602648).
- out_fac1108m_27_27.txt (interactive, 35 s): TOP N = 27, 0 hits (B = 788550, survivors 4952570).
- Coverage: [1, 20!) by the full run, then [N!, (N+1)!) for N = 20..27, which is gap-free up to 28!. So the powerful sums
  of distinct factorials (0! and 1! not both) below 28! are exactly the 26 known terms. OEIS's "a(27) > 10^18" becomes
  **a(27) > 28! = 304888344611713860501504000000 (~3.05e29), if it exists**.
- Every k-th power (k >= 2) is powerful, so this also shows there are no new perfect powers in A below 28! (under the
  convention S in {1, 2, ...}). For squares this is already known to 48!.
- The job c1-1108-m31 (queued) re-runs N = 20..31 in its own file (out_fac1108m_20_31.txt). That gives an independent
  rerun of 20..27 and extends the bound to 32! = 2.63e35.

- Update (01:30, job c1-1108-m31, out_fac1108m_20_31.txt): its rerun of N = 20..27 reproduces every survivor count above.
  N = 28 (survivors 9439185) and N = 29 (18027039) have 0 hits. **So there is no term between 1401602635449 and 30! =
  265252859812191058636308480000000 (~2.65e32).** N = 30 and 31 are running.
- Update (01:32): N = 30 (survivors 34461209, 8 min) has 0 hits. **No term below 31! = 8222838654177922817725562880000000
  (~8.22e33).** N = 31 started 01:30.
- **Final (01:52): job c1-1108-m31 finished (rc=0). N = 31 (2^30 subsets, survivors 65989794, ~22 min) has 0 hits. No term
  below 32! = 263130836933693530167218012160000000 (~2.63e35).** Next: N = 32 (job c1-1108-m32 queued), N = 33.
