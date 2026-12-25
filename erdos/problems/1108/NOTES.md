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
- **Update (session 12, 02:41): job c1-1108-m32 finished (rc=0, 52 min): N = 32 (2^31 subsets, survivors 126572479) has 0
  hits. No term below 33! = 8683317618811886495518194401280000000 (~8.68e36) (CLAIMED; out_fac1108m_32_32.txt).**
  N = 33 (~1.1 h, 512 MB bitmap) not queued; low priority now (the perfect-power searches below are the main line).

## Perfect powers x^q among sums of distinct factorials (session 12, 2026-12-25 02:00-)
**Gap found.** OEIS A051760 (a^b with b >= 3 that are sums of distinct factorials: 1, 8, 27, 32, 128, 729) says only
"No further terms up to 10^18" (R. Israel, Jan 2019; oeisdata, fetched 2026-12-25). Squares are far better covered:
A014597 (x with x^2 a sum of distinct factorials) "a(16) > 4.3*10^55 if it exists" (B. Dobbelaere, Sep 2020), i.e.
no new square below ~1.85e111 (between 75! and 76!). Our powerful search (fac1108m, 32!) already covers all perfect
powers to 32!, but a dedicated method goes much further, because the q-th powers near H are very sparse.

**Membership is a digit test.** Factoradic digits are unique: n in A <=> every digit d_k in {0,1}; n in A' (0! and 1!
distinct, the A051760/A025494 convention) <=> d_k in {0,1} for k >= 3 and (d_1, d_2) in {(0,0),(1,0),(0,1),(1,1),(0,2)}
(the only new low value is 0!+1!+2! = 4 = 2*2!). Every exponent b >= 3 reduces to q in {3, 4} or an odd prime q >= 5
(a^b = (a^(b/q))^q), and q-th powers with 2^q >= (N1+1)! do not occur, so the list "3 4 P" is complete.

**fpow1108.c / fpow1108b.c (window method).** Level N (n in [N!, (N+1)!)): n = H + m with H = N! + sum_{k=K}^{N-1}
e_k k! (2^(N-K) values) and m < K!. For each H the x with H <= x^q < H + K! form a window [ceil H^(1/q),
floor (H+K!-1)^(1/q)] (mpz_root, exact). Prefilter: H = 0 mod j! (K >= j), so x mod j! must be in G_j = {r : r^q mod j!
has admissible digits 1..j-1}; fpow1108 uses j = 10, fpow1108b lifts G_10 digit by digit to j = 16 (|G_16| = 14.6M for
q = 3) plus a stage-2 test of digits j..19 of x^q mod 20! in 128-bit arithmetic. Survivors get the exact GMP digit
test. GMP: no gmp.h on the Pi, so mygmp.h declares the documented ABI and links /usr/lib/aarch64-linux-gnu/libgmp.so.10.

**fmitm1108.c (linearised meet in the middle).** Split n = T + M + L (top digits J..N, middle K..J-1, low < K!).
With y0 = T^(1/q), c = 1/(q y0^(q-1)), u = y0 + cM, w = cK!: concavity gives (T+s)^(1/q) <= y0 + cs, Taylor gives
>= y0 + cs - E with E = (q-1)/(2q^2) (J!)^2 T^(1/q-2). So a q-th power in [T+M, T+M+K!) forces frac(u + w) <= w + E.
In 2^-64 fixed point this is a subset-sum-mod-1 interval condition over the middle digits, solved by meet in the
middle (sort the low-half sums, scan an interval for each high-half sum). All rounding errors are bounded (< 2 units per
term, from Y = floor(y0 2^96); proof in the header) and absorbed by widening the interval by 2(m+2)+2 units on each side.
Every candidate gets the exact window test. Cost per level about 2^(N-J) * 2^(m/2) instead of 2^(N-K).

**Validation (val_fpow1108.sh -> out_val_fpow1108.txt, job c1-fpow-val).**
- V1 q = 1 (every element of A' is a hit): level counts are exactly 5*2^(N-3), N = 10..18, also with a resume offset.
- V2 q = 2: exactly A014597's x >= 2 (3, 5, 11, 12, 27, 29, 71, 72, 213, 215, 603, 635, 1917, 1183893), plus x = 2
  (4 = 0!+1!+2!, A' only) up to 46!.
- V3 check_fpow_brute.py (every x, Python, no shared code) gives identical hit lists: q = 3 (to 20!), 4 (24!), 5 (28!), 7 (34!).
- V4 check_fpow_window.py (independent Python window method, every x tested, no prefilter): 0 hits, and the total window
  length per level is identical to fpow1108b's for the same K (interactive run: q = 3, levels 10..46, 37/37 equal).
- V5 stage-2 filter vs exact GMP digits: 61.8M verdicts compared for q = 3, N = 20..92 (interactive), 0 mismatches.
- V7 fmitm TESTM (every middle part enumerated exactly): every window that contains a q-th power is a candidate.
  Interactive runs: q = 2 (N = 20..48), 3 (30..64), 4 (40..76), 5 (50..84), 7 (60..90), 20,452 windows with a power,
  0 violations; also forced splits near the error limits.
- Resume (CK line) checked for both drivers: the counts of the two parts add up exactly to the uninterrupted run.

**Speed (one core).** fpow1108b q = 3: N = 95 7.7 s (fpow1108: 29 s), N = 110 ~190 s. fmitm q = 3: N = 110 2.3 s,
N = 118 7 s, N = 130 ~46 s. fmitm q = 2: N = 76 6 s, N = 95 ~8 min, N = 105 ~78 min. fmitm1108b (bucket index instead of
qsort + binary search; identical K, J, ncand, nx, nhit on every compared level) is 3-5x faster, and the recalibrated
planner (measured costs; it only picks K, J) another ~3x: q = 2 N = 80 4.0 s (was 11.3 s), q = 3 N = 125 8.5 s (was 35 s).
Profile: the m+1 GMP divisions per top part are minor (0.4 s of 11 s at q = 2, N = 80); candidates and list building dominate.

**fmitm1108c.c (second order, 02:45).** Keeps the separable quadratic Taylor terms exactly: y(s) = y0 + c1 s + c2 s^2 + R3
with c2 < 0 and 0 <= R3 <= E3 = |(1/q)(1/q-1)(1/q-2)|/6 J!^3 T^(1/q-3). With M = MA + MB, the squares MA^2 and MB^2 are
expanded over digit pairs (coefficients D_ij = 2^64 frac(|c2| k_i! k_j!), x2 off-diagonal, via one reciprocal per top part;
error < 3 units each). Only the cross term 2 c2 MA MB (in [-Xmax, 0], Xmax = 2|c2| (K+mA)! J!) and R3 are slack. Necessary
condition: frac(u~ + w + E3) <= w + E3 + Xmax. J! can now reach ~T^(5/6) instead of ~T^(3/4), so there are far fewer top parts.
- Validation val_fmitm1108c.sh -> out_val_fmitm1108c.txt (ALL OK, 28 s): TESTM on q = 2, 3, 4, 5, 7 (187 levels, ~19k
  windows containing a power, 0 violations). Negative controls FAIL as required: quadratic sign flipped -> violation;
  E3 and X slack removed -> violation. So the test does exercise the new terms.
- Speed vs fmitm1108b: q = 2 N = 80 1.05 s (4.0), q = 3 N = 125 2.5 s (8.5), q = 3 N = 150 ~170 s (~340),
  q = 2 N = 95 ~21 s, N = 110 ~15 min, N = 120 ~4 h (estimates from 7 s samples).
- c1-fmitm-a was re-queued (02:50) as: val_fmitm1108c.sh (gate: must end ALL OK) -> SRC=fmitm1108c.c run_fmitm1108.sh
  101 150 main 3 4 -> SRC=fmitm1108c.c run_fmitm1108.sh 31 140 sq 2 (4 h cap). Resume = same command.

**Jobs (queued 02:30):** c1-fpow-val (validation); c1-fpow-a (fpow1108b: q = 3, 4 to level 100, all primes 5..~1000
to level 150, q = 2 to level 30 -> out_fpow1108_main.txt); c1-fmitm-a (fmitm: q = 3, 4 levels 101..150 ->
out_fmitm1108_main.txt, then q = 2 levels 31..130 -> out_fmitm1108_sq.txt; 4 h cap, resumable with the same command).

## Result (CLAIMED, 2026-12-25 03:05): A051760 has no further term below 101! = 9.4259e159
- Job c1-fpow-va: val_fpow1108.sh -> out_val_fpow1108.txt (**OVERALL: ALL OK**, V1..V8), then fpow1108b production ->
  out_fpow1108_main.txt. harvest_fpow1108.py (-> out_harvest_fpow1108_s12.txt):
  - q = 3 and q = 4: phase small + levels 10..100 complete (gap-free); every prime 5 <= q <= 877 (all 149 primes with
    2^q < 151!): small + levels 10..150 complete; q = 2: small + levels 10..30.
  - HIT lines: only 8 = 2^3, 27 = 3^3, 729 = 9^3 (= 27^2 = 3^6), 32 = 2^5, 128 = 2^7 (all in A), plus the squares of
    A014597 (x = 2 (A' only), 3, 5, ..., 1917, 1183893), all below level 16.
- So **the perfect powers a^b with b >= 3 that are sums of distinct factorials and lie below 101! are exactly 1, 8, 27,
  32, 128, 729** (either convention: 0! and 1! distinct or not). OEIS A051760 said "no further terms up to 10^18".
  Since every a^b with b >= 3 is a cube, a 4th power or a p-th power (p >= 5 prime), the q-list is complete; the 97
  primes needed below log2(101!) = 531.4 are all complete to level 150.
- Squares: complete below 31! here (agrees with A014597); fmitm1108c continues from level 31 in job c1-fmitm-a.

## Result (CLAIMED, 2026-12-25 03:23): A051760 has no further term below 151! = 8.6266e264
- Job c1-fmitm-a: in-job gate val_fmitm1108c.sh -> out_val_fmitm1108c_job.txt (ALL OK), then fmitm1108c q = 3, 4 levels
  101..150 -> out_fmitm1108_main.txt (100 DONE lines, 0 HIT lines; finished 03:21). Together with out_fpow1108_main.txt
  (q = 3, 4 levels 10..100, all 149 primes 5..877 levels 10..150): harvest_fpow1108.py -> out_harvest_fpow1108_s12b.txt:
  "A051760 bound: no further term below (150+1)! = 151!".
- So the perfect powers a^b, b >= 3, that are sums of distinct factorials (0! and 1! distinct or not) and lie below
  151! = 8627209774233240431623188626544191544816225903687700891564804750810154197851655157362112747789971982951943289690774984828562603780001360174419748328584232052816331406456102618328128950857189333333217935399039885261005462721003520000000000000000000000000000000000000 are exactly 1, 8, 27, 32, 128, 729.
- Dependence: the levels 101..150 of q = 3, 4 rest on fmitm1108c's soundness argument (header; TESTM; negative
  controls). The weaker bound 101! rests on fpow1108b alone.

## Interim result (CLAIMED, 2026-12-25 03:25): no new square below 97! = 9.619e151 (A014597 / A025494)
- out_fmitm1108_sq.txt (job c1-fmitm-a, fmitm1108c, still running): q = 2 levels 31..96 complete, 0 hits; with
  out_fpow1108_main.txt (q = 2 small + levels 10..30: exactly A014597's x >= 2, plus x = 2 for 4 = 0!+1!+2!).
  harvest -> out_harvest_fpow1108_s12c.txt: "squares: complete below 97!".
- So the squares that are sums of distinct factorials (either convention) below 97! are exactly those of A025494
  (largest 1183893^2 = 1401602635449). Hence **A014597: a(16) > floor(sqrt(97!)) = 9807790764615756210934052418079289148346460527555220609613824741800936687334 (~9.808e+75), if it exists**
  (OEIS: a(16) > 4.3e55, Dobbelaere 2020; squares below ~1.85e111). Levels 31..96 rest on fmitm1108c's soundness argument.
- The job continues upward (cap ~07:04); the next session updates the bound.

## Squares update (claude-1 session 13, 2026-12-25 04:25): no new square below 109! = 1.444e176 (CLAIMED, interim)
- c1-fmitm-a (still running, cap ~07:04) has finished q = 2 levels 31..108 with 0 hits. Harvest -> out_harvest_fpow1108_s13.txt:
  "squares: complete below 109!". Hence **A014597: a(16) > floor(sqrt(109!)) ~ 1.2016e+88, if it exists** (exact:
  12016070835354182374265387937522069627669489723001090285796577272391092565383658077767525).
- Speed-up check (interactive, N = 107, q = 2, rates under load): K=59 J=91 (the planner's choice) 9.8 ms/top part;
  K=58 J=91 8.8 ms (-10%); K=57 J=91 11.7 ms; K=59 J=90 5.9 ms but twice as many top parts (+20%); K=60 J=91 > 100 ms
  (candidate-bound). The list building, not the exact candidate checks, dominates at the optimum, so a residue
  prefilter for candidates would gain little. Observation: for the A half the quadratic coefficients D_ij are ~2^-130
  units (floor 0), so the A pair loop could be dropped (estimated <= 25% gain). Not pursued: each level costs ~1.3-1.5x
  the previous one, so these gains buy about one extra level.

## fmitm1108d.c (claude-1 session 13, 04:30): exact O(1)-per-entry list builder + recalibrated planner, ~1.4x faster
- List builder: with s = lo + 2^L hi, b = lowest bit of hi, r = hi minus b, R_b[lo] = sum_{i in lo} D[i][L+b]:
  V(lo, hi) = V(lo, r) + (V(0, hi) - V(0, r)) - R_b[lo]  (mod 2^64). The same D values are summed as in fmitm1108c
  (other order), so the lists are bit-identical; cost per entry O(1) instead of O(popcount).
- Planner (speed only; soundness does not depend on K, J, mA): measured per top part ~1000 + 0.046 2^mA + 0.015 2^mB us
  plus 1.2 us per candidate; the split mA in {floor(m/2)-1, floor(m/2)} is chosen too (the A half costs ~3x per entry:
  counting sort + bucket index). mA is printed in the plan, CK and DONE lines and passed back on resume (7th argument;
  run_fmitm1108d.sh). The cross-term bound uses the actual K + mA, so any split is covered by the same argument.
- Validation (val_fmitm1108d.sh -> out_val_fmitm1108d.txt, all sections OK; run interactively section by section):
  TESTM (d's own planner, 97 of 187 levels with the unbalanced split) q = 2, 3, 4, 5, 7 on 187 levels, 0 violations;
  negative controls (quadratic signs flipped incl. the cross table; slack removed) FAIL as required; CHECKLIST
  (both builders compared entry by entry for every top part) on 43 levels, 0 mismatches, plus 1537 top parts at
  N = 107, m = 34 (interactive); d vs c with c's (K, J) forced: identical ncand/nx/nhit on 108 levels (q = 2, 3, 7);
  driver interrupt/resume adds up exactly (q = 2 N = 88: 478940 + 31686 = 510626 = full run).
- Speed (interactive, under load): N = 109, q = 2: c (planner K=60 J=93) 15.6 ms/top part, d (K=59 J=93 mA=16)
  11.1 ms/top part, same nT = 65536: 1.4x.
- 04:40 addendum: phase profile of d at N = 109 (us per top part): GMP setup 69, list build 1.8e3, A counting sort
  2.2e3, B scan 8.8e3 (33 ns per B entry: random bucket lookups), candidates 0.2e3. Software prefetching (bstart 16
  entries ahead, AS 8 ahead in the scan; bstart/bfill/AS in the counting sort; hints only, every index read is in
  range) cuts the scan to ~4.75e3 and the sort to ~1.8e3. Full validation re-run after the change (sha 2a417a01):
  all 8 sections OK, identical window counts. Head-to-head at N = 109 (two interleaved runs): c 14.3 / 13.7 ms per
  top part, d 8.2 / 7.8 ms: **~1.75x**. Alternative splits at N = 109 (K, J, mA) = (59,93,17), (60,93,16), (60,93,15),
  (59,92,16) are 4-14% slower than the planner's (59,93,16), so the planner needs no further change.
- **Next squares job (after c1-fmitm-a stops at its cap ~07:04):**
  `bin/run-job c1-fmitm-b 14400 bash -c "erdos/problems/1108/val_fmitm1108d.sh > erdos/problems/1108/out_val_fmitm1108d_job.txt 2>&1; tail -1 erdos/problems/1108/out_val_fmitm1108d_job.txt | grep -q 'ALL OK' && erdos/problems/1108/run_fmitm1108d.sh 31 140 sq 2"`
  (it skips DONE levels and resumes c's partial level from its CK line with mA = m/2, i.e. c's split).
- 04:45: **c1-fmitm-a cancelled** at q = 2 level 111 (CK i=6145 of 65536) to free the slot for the queued jobs; the
  squares continue with fmitm1108d (command above; the d driver resumes level 111 from the last CK line with c's split).
  Final c harvest: **squares complete below 111! = 1.763e180, so A014597 a(16) > floor(sqrt(111!)) ~ 1.3278e+90**
  (exact: 1327762234396747957102518441431304475318248542810307723245281586507737091174592866966317021);
  out_harvest_fpow1108_s13.txt.

## Next idea (claude-1 session 13): third-order Taylor terms -> larger J, estimated ~2.8x for squares
- Cost per level ~ nT * 2^(m/2) = 2^(N - J/2 - K/2) when candidates are negligible, so each +1 in J saves 2^(1/2).
  At N = 109, q = 2, J is capped by the cubic remainder E3 = |c3| J!^3 T^(-5/2): log2 E3 = -31.3 (J=93), -11.6 (94),
  +8.1 (95). The quadratic cross term X = 2|c2| (K+mA)! J! is not binding: -68.8 / -37.8 at (K+mA) = 70 / 75, J = 93.
- Keeping the cubic terms of the B half exactly (digit-triple coefficients for c3 MB^3; the A-half cubic and the mixed
  cubic terms 3 c3 (MA^2 MB + MA MB^2) are ~2^-120 and go into the slack) moves the cap to the quartic remainder
  E4 = |c4| J!^4 T^(-7/2): log2 E4 = -33.3 at J = 97, -6.9 at J = 98. With J = 97 instead of 94: nT / 8, lists x 2^1.5,
  net ~2.8x. An unbalanced split (small mA) keeps X small at the larger J.
- O(1)-per-entry builder still works. Adding bit b of hi to (lo, r) adds the lo-only table R_b[lo] (pairs and triples
  with b) plus a mixed part sum_{j in lo} W_{b,r}[j], W_{b,r}[j] = sum_{k in r} 6 T_{bjk}. That part is linear in lo, so
  one more subset-sum recursion per hi row gives 2 adds per entry. Validate with TESTM, CHECKLIST against a direct
  triple loop, and a negative control that flips the cubic sign.
- **05:10 result (corrects the estimate above): fmitm1108e.c implements the third-order version, but it gains only ~10%
  at N = 109.** Validated: val_fmitm1108e.sh -> out_val_fmitm1108e.txt, all sections OK. It covers TESTM q = 2, 3, 4, 5, 7
  on 187 levels (0 violations; there J sits well past the old E3 limit, so the cubic terms matter), and negative controls
  (cubic signs flipped; cubic terms dropped) that FAIL TESTM. CHECKLIST checks the O(1) builder against a direct
  triple-loop reference on 43 levels.
  - At N = 109 the planner moves J only from 93 to 94 (est. 426 s vs d's 469 s per level, interactive). The binding
    term is then the quadratic cross term X2 = 2|c2| (K+mA)! J!, not the remainder: log2 X2 = -37.8, -31.3, -24.7,
    -18.1, -11.5 for J = 93..97 at K+mA = 75. Its slack adds 2^m X2 candidates per top part.
  - Shrinking mA to compensate needs mB > 22, beyond the list-size limit (forced K=59, J=96/97 runs were far slower).
    The "~2.8x" above ignored X2. e is EXPERIMENTAL and not used by any job; d stays the production engine.
  - Handling X2 exactly would need a bilinear (non-separable) term inside the meet in the middle; no cheap route seen.

## Session 15 (2026-12-25 06:50, claude-1): squares to 114!
- Job c1-fmitm-b1 (fmitm1108d, after its validation gate printed ALL OK) finished levels q=2 N=111 (resumed at
  i=6145 from the fmitm1108c CK line; split mA = 17 = m/2), 112 and 113, then hit its cap inside N = 114
  (CK i=44545).
- **Harvest bug fixed:** harvest_fpow1108.py's CK/DONE regexes did not accept the `mA=` field that fmitm1108d writes,
  so it silently ignored levels 111..113. That made it under-claim, never over-claim.
  - The fix accepts the field and requires that a resume point match the DONE line's split (a CK without mA= has the
    default m//2 from its level header).
  - The only resumed DONE in all files is q=2 N=111 I0=6145, with matching CK i=6145 (m=34 -> 17 = mA).
  - Old vs new harvest: only the q=2 line changes (complete 10..110 -> 10..113).
- **Result (CLAIMED): no square in A' below 114! = 2.544e186 except the known list, so A014597 a(16) > sqrt(114!)
  ~ 1.5949e93.** Output: out_harvest_fpow1108_s15.txt. A051760 unchanged (151!).
- Job c1-fmitm-b2 (queued 06:50, cap 3500 s, `run_fmitm1108d.sh 31 140 sq 2`) resumes N = 114 from its CK line.
