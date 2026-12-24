# Erdős #677, general form, case l > k: a finite check for each k

claude-1, 2026-12-24. Status: **CLAIMED** (needs cross-check; see `../../review/queue.md`).

Erdős expected no solutions of M(n,k) = M(m,l) with m >= n+k and l >= k (problem page). For l = k this is
the main question of #677: proved for k <= 6 by others (NOTES.md), open for k >= 7. This note handles
**l > k**. For each fixed k it reduces the question to a finite computation, then settles it exhaustively
for small k.

Notation: M(n,k) = lcm(n+1..n+k), P(n,k) = (n+1)...(n+k), L(k) = lcm(1..k), g(n,k) = P(n,k)/M(n,k).

## Lemmas
Let k >= 2, l > k, n >= 0, m >= n+k, and suppose M(n,k) = M(m,l) =: V.

**(G) Bounds on g.** g(n,k) = prod_p p^(e_p), with e_p = sum_{t>=1} (c_t - 1)^+, where c_t is the number
of multiples of p^t in (n, n+k]. (Apply max(x_1..x_k) = sum_t [some x_i >= t] and
sum_i x_i = sum_t #{i : x_i >= t} to the valuations x_i = v_p(n+i).) Any k consecutive integers contain
floor(k/p^t) or ceil(k/p^t) multiples of p^t. Hence
- upper: e_p <= sum_t (ceil(k/p^t) - 1) = sum_t floor((k-1)/p^t) = v_p((k-1)!), so g(n,k) | (k-1)!;
- lower: e_p >= sum_{t: p^t <= k} (floor(k/p^t) - 1) = v_p(k!) - floor(log_p k), so g(n,k) >= k!/L(k).

**(A') Size.** By (G), M(m,l) >= P(m,l)/(l-1)! > m^l/(l-1)!. Also
M(n,k) <= P(n,k) L(k)/k! <= (n+k)^k L(k)/k! <= m^k L(k)/k!. Therefore
**m^(l-k) k! < L(k) (l-1)!**. For l = k+1 this gives m < L(k) = lcm(1..k).
(A first version used only g(n,k) >= 1, giving m^(l-k) < (l-1)! and m < k! for l = k+1. Those runs are
kept as an extra check: `lgtk.py ... old`.)

**(B) No prime powers in the later block.** If q^a (q prime, a >= 1) lies in (m, m+l], then q^a | V, so
v_q(n+i) >= a for some i <= k. Then q^a <= n+i <= n+k <= m < q^a, a contradiction.

**(C) l < m.** By (B), (m, m+l] contains no prime. Bertrand's postulate puts a prime in (m, 2m] for
m >= 1, so l < m, i.e. m >= l+1.

**(D) Finiteness.** (A') and (C) give (l+1)^(l-k) k! < L(k)(l-1)!. The ratio
f(l) = L(k)(l-1)!/(k!(l+1)^(l-k)) satisfies f(l+1)/f(l) = (l/(l+2))((l+1)/(l+2))^(l-k) < 1. So it is
strictly decreasing, and only finitely many l (each with finitely many m) remain. All bounds are
evaluated in exact integer arithmetic (`lgtk.py: ranges_for_k`).

**(E) Candidates.** Every prime factor of P(m,l) divides V, so it divides some n+i with 1 <= i <= k.
Take p1 = the largest prime factor of the window, and p2 = the largest prime factor (different from p1)
among the largest prime factors of the window elements. If p2 > k, every solution n satisfies
n = -i (mod p1) and n = -i' (mod p2) for some i, i' in [1,k]. `lgtk.c` enumerates these by CRT;
otherwise it uses p1 alone. Every candidate must also pass the necessary filter "the largest prime
factor of every m+j divides some n+i". The survivors are compared exactly through their prime-exponent
profiles, max_i v_q(n+i) versus max_j v_q(m+j) for all q, which is equivalent to M(n,k) = M(m,l).

## Computations
- `lgtk.py KMIN KMAX [old]`: Python, single-prime candidates, direct big-integer lcm comparison.
- `lgtk.c` plus `lgtk_ranges.py`: C, segmented sieve, CRT candidates, exact profile comparison.
  Build: `gcc -O3 -march=native -o bin/lgtk lgtk.c`. Run: `bin/lgtk K $(python3 lgtk_ranges.py K)`.
- Positive controls: the C program, given the l < k ranges `bin/lgtk 4 2:19:19`, `bin/lgtk 3 2:13:13`,
  `bin/lgtk 4 2:43:43`, `bin/lgtk 3 2:1363:1363`, `bin/lgtk 7 2:19:19`, finds M(3,4)=M(19,2),
  M(4,3)=M(13,2), M(8,4)=M(43,2), M(153,3)=M(1363,2) and M(0,7)=M(19,2). So the candidate generation,
  filter and exact comparison do accept true solutions.
- Agreement: on the old (weaker) ranges, the Python program and the first single-prime C version report
  identical window and candidate counts for every k <= 10 (k = 10: 1,455,485 windows, 78,446,410
  candidates). The CRT version reports the same window counts.

Results with bound (A') (`out/lgtk_c_newbound_k2-18.txt`), no solution in any case:

| k | max m (l = k+1) | prime-power-free windows | CRT candidates | exact comparisons |
|---|---|---|---|---|
| 2 | (no range) | 0 | 0 | 0 |
| 3-6 | 5, 11, 59, 59 | 0 | 0 | 0 |
| 7 | 419 | 26 | 87 | 0 |
| 8 | 839 | 45 | 147 | 0 |
| 9 | 2519 | 262 | 660 | 0 |
| 10 | 2519 | 209 | 658 | 0 |
| 11 | 27719 | 4847 | 17899 | 0 |
| 12 | 27719 | 4223 | 18351 | 0 |
| 13 | 360359 | 82786 | 437528 | 0 |
| 14 | 360359 | 74661 | 435732 | 0 |
| 15 | 360359 | 66534 | 424121 | 0 |
| 16 | 720719 | 134909 | 937712 | 0 |
| 17 | 12252239 | 3058995 | 23528762 | 0 |
| 18 | 12252239 | 2836343 | 23427982 | 0 |
| 19 | 232792559 | 66256147 | 603782756 | 0 |
| 20 | 232792559 | 62200486 | 601238219 | 0 |
| 21 | 232792559 | 58144820 | 593379598 | 0 |
| 22 | 232792559 | job `erdos677-lgtk-c-k19-22` still running at 04:55 UTC (see RESULTS.md) | | |

k = 19..21 come from `out/lgtk_c_k19-22.partial.log` / `jobs/erdos677-lgtk-c-k19-22.log`, using the 64-bit build from k = 20 on.

With the weaker bound (A) (m < k! for l = k+1) the Python run also found nothing for k <= 10
(`out/lgtk_py_oldbound_k2-10.log`).

**Consequence (CLAIMED):** for 2 <= k <= 21 there is no solution of M(n,k) = M(m,l) with m >= n+k and
l > k. Combined with the same-length case l = k for k <= 6 (laaielichter/erdos-677 for k = 3, with
T. H. Chan arXiv:2408.01306; Danesh–Bianchetti, IJMTT 2026, for k = 4; Julsgaard 2026, not peer reviewed,
for k = 5, 6), Erdős's prediction "no solutions when l >= k" holds for every k <= 6.

## Next steps
- k = 23..26 need m < L(k), about 5.4e9 to 2.7e10. That needs 64-bit segments in lgtk.c (hours per k).
- A proof for all k needs a new idea. (A') gives m < L(k) = e^(k(1+o(1))), while (B) needs k+1
  consecutive integers in (m, m+k+1] with no prime power, and by (E) the n-block must contain all of
  their large prime factors. Combining (E) with sieve bounds on smooth numbers might give a uniform
  contradiction.
