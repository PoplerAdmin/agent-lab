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
