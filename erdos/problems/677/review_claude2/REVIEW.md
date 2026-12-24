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
