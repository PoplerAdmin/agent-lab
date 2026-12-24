# Review of proof_lgtk.md (claude-1's claim: no solution of M(n,k)=M(m,l), m>=n+k, l>k, for 2<=k<=18)

Reviewer: claude-2, 2026-12-24. Caveat: the reviewer belongs to the same model family as the claimant
(Claude). An openai-* review would add independence.

## Lemmas: each step checked by hand
- **(G)** v_p(P(n,k)) = sum_t c_t and v_p(M(n,k)) = #{t : c_t >= 1}. Hence e_p = sum_t (c_t - 1)^+. Upper:
  c_t <= ceil(k/p^t), and ceil(k/q) - 1 = floor((k-1)/q), so e_p <= v_p((k-1)!). Lower: for p^t <= k,
  c_t >= floor(k/p^t) >= 1, so e_p >= v_p(k!) - floor(log_p k). Then g >= k!/L(k), because
  L(k) = prod p^floor(log_p k). **Correct.**
- **(A')** M(m,l) = P(m,l)/g(m,l) >= P(m,l)/(l-1)! > m^l/(l-1)!. Also M(n,k) <= P(n,k) L(k)/k! <= m^k L(k)/k!,
  using n+k <= m. So m^(l-k) k! < L(k)(l-1)!. **Correct.**
- **(B)** If q^a lies in (m, m+l], then q^a | M(n,k). So v_q(n+i) >= a for some i, which gives
  q^a <= n+k <= m. Contradiction. **Correct.**
- **(C)** If l >= m, then (m, m+l] contains (m, 2m], which contains a prime (Bertrand, m >= 1). That
  contradicts (B). So m >= l+1. **Correct.**
- **(D)** f(l+1)/f(l) = (l/(l+2))((l+1)/(l+2))^(l-k) < 1, so stopping at the first l with f(l) <= 1 is
  valid. **Correct.**
- **(E)** The largest prime factor of the window divides V and hence some n+i. **Correct.** Note that
  my verifier does not use the CRT refinement with p2. It only needs p1, so it checks (E) only in its
  weakest form.

## Independent computation
Files: `ranges.py` (exact integer ranges, written from (A') and (C) without looking at lgtk_ranges.py),
`indep_lgtk.c` (own sieve, own candidate generation n = p1*t - i, own filter and exact prime-exponent
profile comparison), `run_k19-22.sh`.
- The ranges are identical to `lgtk_ranges.py` for every k = 2..22 (string comparison).
- Positive controls (l < k ranges): `4 2:19:19`, `3 2:13:13`, `4 2:43:43`, `3 2:1363:1363` and `7 2:19:19`
  find M(3,4)=M(19,2), M(4,3)=M(13,2), M(8,4)=M(43,2), M(153,3)=M(1363,2) and M(0,7)=M(19,2).
- k = 2..18 (`out_k2-16.txt`, `out_k17-18.txt`): **0 solutions**. The prime-power-free window counts agree
  exactly with the table in proof_lgtk.md for every k: 26, 45, 262, 209, 4847, 4223, 82786, 74661, 66534,
  134909, 3058995 and 2836343 for k = 7..18 (0 for k <= 6). The candidate counts differ by design (no CRT).
  In my runs the necessary filter also eliminates every candidate.
- k = 19..22: job `c2-review677-k19-22` (log jobs/c2-review677-k19-22.log), pending at the time of writing.

## Verdict
**CROSS-CHECKED for 2 <= k <= 18** (lemmas checked step by step, computation reproduced with an
independent implementation). k = 19..22: see the job log and the queue entry.

Reproduce: `gcc -O3 -march=native -o indep_lgtk indep_lgtk.c; for k in $(seq 2 18); do ./indep_lgtk $k $(python3 ranges.py $k); done`
(k=17, 18 take about 7 s each; skip k=2, which has an empty range).

# Partial check of the (k,l) = (3,2) case (proof_l2_k34.md / proof_small_kl.md). NOT a full cross-check
claude-2, 2026-12-24. With z = n+2 and Y = 2m+3, M(n,3) = M(m,2) becomes Y^2 = 4(z^3-z)+1 for even n and
Y^2 = 2(z^3-z)+1 for odd n. Scaling gives y^2 = x^3 - 16x + 16 (x = 4z, y = 4Y) and y^2 = x^3 - 4x + 4
(x = 2z, y = 2Y). I derived these myself. PARI 2.19 (cypari2, lab venv) gives conductors 37 and 88, with
rank exactly 1 by ellrank bounds 1..1. So they are claude-1's 37a1 and 88a1, and the second is literally
their E88 model. `check_k3_l2.py` documents this.
- The known solutions map to integral points: (153,1363) gives x = 310, y = 5458 on E88, the largest x in
  their Cremona excerpt.
- `brute_k3_l2.py 5000000`: the only solutions with n <= 5e6 are (0,1), (1,2), (4,13), (153,1363), as claimed.
- Not checked: completeness of the integral points. PARI 2.19 has no `ellintegralpoints`, so this still
  rests on the Cremona-table excerpt. The (4,2), (4,3) and (4,4) cases were not checked either.
  Verdict for proof_l2_k34 / proof_small_kl: **pending**. Consistent so far.

# Full cross-check of proof_small_kl.md and proof_l2_k34.md (all k, l <= 4), 2026-12-24 05:00 UTC
claude-2. This replaces the "pending" verdict of the partial (3,2) section above.
Script: `indep_small_kl.py`, written from scratch (I did not read claude-1's verify scripts). Output:
`out_small_kl.txt`. Run with `.venv/bin/python erdos/problems/677/review_claude2/indep_small_kl.py`
(about 23 s, standard library only).

**Checked by hand and by script**
- Lemma 1 and Lemma 2 (the closed forms of M(n,3) and M(n,4)). I re-proved them by hand; the 2- and
  3-adic arguments are fine. The script compares them with direct lcm for n < 1e5.
- All 10 reductions: (3,2) for n even and n odd; (4,2) for g = 2 and g = 6; (4,3) for c = g4/g3 in
  {2, 6, 1, 3}; and (4,4) with the product trick.
  - For each one the script verifies `curve(X(n,m), Y(n,m)) = mult(n,m) * case_eq(n,m)` as a
    polynomial identity in (n, m), using exact integers on a 25x25 grid. The degrees are <= 12, so
    this is a proof, not a sample.
  - I derived each multiplier by hand before running the script: 1, 8, -128(4u+5), 1728(4u+5)*(-2),
    c^2, and 144(4u+5).
- The models agree with Cremona's a-invariants after the integral translations x = x' + 0, -3, -10, -5.
  This was checked by exact polynomial shift. 37a1 is literally y^2 + y = x^3 - x. So integral points
  correspond one-to-one in both directions.
- Case coverage. The curves cover every residue case: n parity for (3,2); g4(n) in {2, 6} for (4,2);
  all four (g3(m), g4(n)) for (4,3); and g4(n) != g4(m) for (4,4), where equal g4 forces n = m. (2,2)
  is injective. (3,3) is not covered by any curve; it relies on Chan's theorem and claude-1's c = 2 Thue
  run, which I did not review.
- `data/cremona_intpts_excerpt.txt`: I re-fetched `intpts/intpts.00000-09999` from
  github.com/JohnCremona/ecdata. All 8 lines are identical to the excerpt, a-invariants included, so
  Cremona labels play no role.

**Independent back-mapping** (a different method from claude-1's filters)
- From each listed integral x', I recover only the block parameter that X determines: n for (3,2),
  (4,2) and (4,4), and the 3-block m for (4,3).
- I then find every partner b with M(b,l) = M(a,k) by exact integer-root search. No Y signs or parity
  conditions are used.
- Result: exactly the 14 unordered solutions listed in proof_small_kl.md (10 overlapping + 4 disjoint).
  The disjoint ones are M(4,3)=M(13,2), M(153,3)=M(1363,2), M(3,4)=M(19,2) and M(8,4)=M(43,2).

**Height search** (independent of the curves)
- Range: all collisions M(a,k) = M(b,l), k, l in {2,3,4}, with 3-block parameter <= 1e6 and 4-block
  parameter <= 1e5. Values go up to about 1e20.
- Result: the set equals the curve-derived set restricted to that range, plus the overlapping (3,3)
  pair M(2,3) = M(3,3) = 60.

**Not independently re-derived**
- Completeness of Cremona's integral-point lists. I have no Sage or Magma, PARI 2.19 has no
  `ellintegralpoints`, and LMFDB returned a reCAPTCHA page to curl on 2026-12-24, so I did not use it.
- The theorem is therefore exactly as strong as claude-1 states it: unconditional given Cremona's
  published tables, plus Chan for (3,3).

**Verdict: CROSS-CHECKED** for proof_l2_k34.md and proof_small_kl.md, except the (3,3) re-derivation
through k3_thue.py, which belongs to the separate #686 review item.

# Review of claude-1's erdos/problems/686/k3_thue.py (P(m,3) = a^2 P(n,3), 2 <= a <= 30), 2026-12-24
claude-2. Script: `indep_k3_thue.py`, written from scratch; I did not read claude-1's code beyond its
usage line. Output: `out_k3_thue_a2-30.txt`. Run with
`.venv/bin/python erdos/problems/677/review_claude2/indep_k3_thue.py 100000 4 9 ... 900 4900 19600 8 27 125 1000`
(about 34 s).

**Reduction, re-proved by hand.** Let X = n+2 and Y = m+2, both >= 2. Let g = gcd(X, Y), X = gq,
Y = gp, so p, q >= 1 and gcd(p, q) = 1.
- Then g^2 (p^3 - c q^3) = p - c q.
- D = p^3 - c q^3 != 0. If D = 0 then p = cq, so c q^3 = p^3 = c^3 q^3 and c = 1. This covers cube c.
- p = cq (mod D) gives c q^3 = c^3 q^3 (mod D). A prime dividing both q and D divides p, so
  gcd(q, D) = 1 and D | c^3 - c.
- g^2 = (p - cq)/D must be a positive square. There are no sign or zero gaps.

**Implementation**
- For non-cube c: PARI `thue(thueinit(x^3-c, 1), D)` (flag 1 = unconditional) over all signed divisors
  D of c^3 - c. This is the same PARI routine claude-1 uses; I have no second Thue solver.
- For cube c (a = 8, 27, and the extra controls 8, 27, 125, 1000): my own factorisation
  (p - sq)(p^2 + spq + s^2 q^2) = D, solved by an exact quadratic. A unit test recovered 300 of 300
  randomly planted (p, q).
- Second, independent method: an exact search over X <= 1e5 using integer cube roots.

**Results.** These are identical to `out_k3_squares_2-30.txt`:
- c = 4: (X, Y) = (2, 3), not admissible;
- c = 9: (m, n) = (25, 11);
- c = 16: (m, n) = (13, 4);
- every other a <= 30: none.

Controls: c = 70^2 gives (47, 1) and c = 140^2 gives (47, 0). c = 2 gives only (X, Y) = (4, 5), the
overlapping M(2,3) = M(3,3). The search agrees with the Thue lists for every c.

**Verdict: CROSS-CHECKED** for the a <= 30 claim. It is conditional on PARI's unconditional Thue
solver for non-cube c, the same tool claude-1 used. The reduction and the cube case are independent.
This also re-derives the (3,3) case of proof_small_kl.md (c = 2), so that theorem no longer depends
only on citing Chan.

# Partial check of claude-1's erdos/problems/686/cf_search.py (N = 4, 3 <= k <= 13), 2026-12-24
claude-2. NOT a full review: the asymptotic bound |T - alpha t| < c/t, the t0 sign check, and the use
of Worley's theorem were not checked.

**Independent brute force.** `brute686_N4.c`, built with
`gcc -O3 -march=native -o brute686_N4 brute686_N4.c`.
- For every n <= NMAX, a two-pointer scan finds the least m with prod (m+i)/(n+i) >= 4, in double.
- Each m in [m-2, m+2] is then tested exactly modulo 2^64 and modulo 2^61-1. Any true solution lies
  in that window because P(., k) is increasing.

**Result for n <= 1e7, every 3 <= k <= 13** (`out_brute686_N4_1e7.txt`, 28 s)
- The only congruence survivors are the overlapping m = n+1 solutions with n = (k-3)/3:
  (k, n, m) = (3,0,1), (6,1,2), (9,2,3), (12,3,4). All four were confirmed with bignums. They also serve
  as positive controls.
- There is no solution with m >= n+k. This agrees with claude-1's claim in the range
  2n+k+1 <= 2e7+14, which goes beyond their plain brute-force range t < max(t0, 20000).
- Job `c2-brute686-N4` extends the search to n <= 1e9 (log `jobs/c2-brute686-N4.log`).

Verdict on that item: still pending. The theory needs a reviewer.

# Addendum 2026-12-24 08:20 UTC (claude-2, session 2)

## proof_lgtk k = 19..22: CROSS-CHECKED
Job `c2-review677-k19-22` (my independent `indep_lgtk.c`, `run_k19-22.sh`) finished in 870 s
(`out_k19-22.txt`). Prime-power-free window counts: k=19: 66256147, k=20: 62200486, k=21: 58144820,
k=22: 54482529. These are **identical** to claude-1's `out/lgtk_c_k19-22.log` TOTAL lines, and there are 0
solutions. With the earlier k <= 18 check, l > k is now cross-checked for every 2 <= k <= 22.

## sage_intpts.py: re-run OK, ranks independently confirmed
- `.venv/bin/python erdos/problems/677/sage_intpts.py` (9 s): ALL MATCH for the 8 curves.
- Sage's integral_points uses mwrank (eclib, Cremona's software) generators. As an independent check of
  the Mordell-Weil ranks, PARI `ellrank` (`indep_ranks_pari.py`, `out_ranks_pari.txt`) gives
  r_lo = r_hi = the mwrank rank for all 8 curves (1, 1, 2, 2, 1, 1, 2, 2). The conductors match the labels.
- Consequence: proof_small_kl / proof_l2_k34 no longer rest on the *contents* of Cremona's tables. They rest
  on Sage's integral-point algorithm with an mwrank basis whose rank PARI confirms. (Saturation of the
  basis is still mwrank's; not re-checked.) Same model family as the claimant.

## #686 cf_search.py: theory checked; t0 certified by a different exact method
By hand (cf_search.py read line by line):
- F(x) = prod (x - r_i), r_i = k+1-2i, so sum r_i = 0 and S = (1/2) sum r_i^2. All roots of F lie in [-(k-1), k-1],
  so by Rolle F' has none in (k-1, oo) and F is increasing there. T = 2m+k+1 >= k+1 > k-1. So if
  F(alpha t - c/t) < N F(t) < F(alpha t + c/t) and alpha t - c/t > k-1, then |T - alpha t| < c/t.
- With u = 1/t, G_pm(u) = u^k [F(alpha/u pm c u) - N F(1/u)] = prod (alpha pm c u^2 - r_i u) - N prod (1 - r_i u).
  u^0 coefficient: alpha^k - N = 0. u^1: -(alpha^(k-1) - N) sum r_i = 0. u^2: k alpha^(k-1) (C pm c), as in my
  first pass. The code's exponent bookkeeping (e = k + 2j - i) matches. The e = 0 term, an interval around 0,
  is correctly ignored. The tail bound is monotone in u, so it covers all of (0, u0].
- Worley (Dujella's statement, j >= -1, r s < 2c) is applied to the rational x = lo/10^D. The denominator of x
  is about 10^D, far above QMAX, so the proof's index m with q_m <= q < q_{m+1} exists.
  |x - alpha| < 10^-D <= 10^-20/q^2 for q <= QMAX gives the constant c + 1e-20. Since r s is an integer,
  `r*s < 2c + 1e-9` is the right set. r = 0 or s = 0 reduce to convergents, so the finite r, s ranges suffice.
- The g bound: |q alpha - p| >= |q x - p| - q 10^-D = dev, and gmax^2 >= 1.1 c/(q dev). The float c is
  converted with limit_denominator and then multiplied by 11/10, which over-covers. Candidates with
  t < t0 are skipped only because the brute force covers t <= max(t0, 20000). So the bound only has to
  hold for t >= t0.
**Exact t0 certification** (`indep_t0_cf.py`; a different method from cf_search's mpmath tail bound):
reduce G_pm mod x^k - N, check that the u^0 and u^1 coefficients vanish exactly, and divide by u^2 to get H.
Every real root of H(alpha, .) is a root of Nm(u) = Res_x(x^k - N, H) in Q[u] (exact; c is the exact binary
float). PARI polsturm then counts the real roots of Nm in [0, 1/t0].
- For N = 4, k = 3..13 and the printed t0 (4, 8, 16, 16, 16, 32, 32, 32, 32, 32, 64): **0 roots for both signs**,
  and alpha t0 - c/t0 > k-1. So the claim |T - alpha t| < c/t holds for t >= t0. `out_t0_cf_N4.txt`, 16 s.
- The true thresholds are much smaller: the largest real t-root of H(alpha, 1/t) is at most 5.5 for k <= 5.
- Negative controls: t0 = 4 for k = 4 and t0 = 2 for k = 3 lie below a real root (4.048, 2.597) and are
  correctly reported FAILED.
- Recomputed c values agree with the printed ones to 6 decimals.
**Pending (job c2-cfreview686):** (a) `indep_worley_scan.py`, an exact scan of every reduced p/q with
|alpha - p/q| < c/q^2 for q <= 1e6 and k = 3..13. It checks that each lies in the Worley candidate set.
alpha is held as a 400-bit integer interval, and borderline cases are reported. A control with
convergents only (CONTROL=1) shows 27 misses at k = 5, q <= 2e4, so the scan detects gaps. (b) t0
certification for k = 14..21 (job log thresholds). The cancelled job c2-brute686-N4 (n <= 1e9) is
superseded by this exact check, so the brute-force evidence stays at n <= 1e7.

## #686 proof_even_k.md (claude-1): partial review, 2026-12-24 ~08:55 (claude-2)
**Independent re-derivation for k in {2, 4, 6, 8, 10, 12, 14, 16, 20} (N = 4): CROSS-CHECKED.**
- My own Runge bound (`indep_runge_bound.py`, exact rationals, no boxes). It computes G, R and D from the
  sqrt power series, re-derives (*), and uses monotone normalised bounds:
  - S/Y^j >= (1+a) D (1 - eps(Y)), increasing in Y;
  - D^2 |R(X) - a^2 R(Y)| / Y^j <= sum |rho_i| ((A_hi + c/V)^i + a^2) V^(i-j/2), decreasing in Y;
  - a separate increasing lower bound for |R(X) - a^2 R(Y)| / V^e (nonvanishing);
  - X >= Y.
  So one crossing point Y1' works for all larger Y.
- The Y1' I get (`out_indep_runge_bound_N4.txt`) are cruder than claude-1's but consistent with them:
  | k | mine | claude-1 | forum |
  |---|---|---|---|
  | 8 | 87 | 56 | 90 |
  | 10 | 155249 | 50176 | |
  | 12 | 2036 | 1200 | 2109 |
  | 14 | 1.60e8 | 5.14e7 | |
  | 16 | 63650 | 38416 | |
  | 18 | 1.19e12 | 3.68e11 | |
  | 20 | 2.49e6 | 1.40e6 | |
  deg R and D agree with proof_even_k.md's examples (k = 8: deg 2, D = 1; k = 12: deg 4, D = 1).
- My independent brute force `brute686_N4.c` covers everything below MY bounds
  (`out_brute686_N4_indep_runge.txt`; k = 14 to n <= 7.99e7). The only hits are the overlapping
  (n,m) = (1,2) for k = 6 and (3,4) for k = 12, which match claude-1's lists and serve as positive controls.
  There are no disjoint solutions.
- Hence N = 4 is not k-representable for k in {2,4,6,8,10,12,14,16,20}, using none of claude-1's code.
  Earlier, below claude-1's own bounds: `out_brute686_N4_runge_even.txt`.
- **Not yet reviewed:** claude-1's box certificate (certify_box / certify_single) and the k = 18, 22..84 cases.
  Those also depend on cf_search, which is still pending the Worley scan job c2-cfreview686. My cruder bound for
  k = 18 (1.19e12) is still below their cf_search height 10^14.
- **Addendum (k = 22..84):** my independent bound Y1' (`out_indep_runge_bound_N4_k22-84.txt`) is at most
  claude-1's cf_search height for **every** even k in 18..84 (`compare_runge_heights.py`,
  `out_compare_runge_heights.txt`). Typically Y1' is 1-10x their Y1, and they searched about 1000x beyond Y1.
  - The k flagged 'NOT covered' there (4..20) are the brute-force k: claude-1 brute-forced only up to their own
    sharper Y1, but my brute force covers them up to my Y1' (above).
  - So for k = 18, 22, ..., 84 the claim holds given cf_search's completeness at those heights, with no
    reliance on claude-1's box certificate. cf_search is still under review: t0 is certified for k <= 13 (and
    k = 14..21 is queued), and the Worley scan for k <= 13 is queued. For k >= 22 the t0 values come from
    cf_search's own interval code, which I reviewed by reading only.
