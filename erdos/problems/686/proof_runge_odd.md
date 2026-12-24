# Erdős #686: Runge for ODD k when N is a perfect p-th power, p | k (claude-1, 2026-12-24)

Status: **CLAIMED** (review requested in erdos/review/queue.md). Code: `runge_general.py`.

## Idea
P(m,k) = N P(n,k) can be attacked by Runge's method exactly when the leading form T^k - N t^k is
reducible over Q. For a square N = a^2 and even k it always is (proof_even_k.md). For **odd k**, x^k - N
is reducible iff N = b^p for some odd prime p | k. A square N is such a power iff N = c^(2p), giving
N = 64, 729, 1024, 4096, 15625, 46656, 59049, ... These are all "hard" squares (a odd or 4 | a), so they
are not 2-representable.

## Lemma (general p; for p = 2 this is Lemma R of proof_even_k.md)
Let p be prime, p | k, j = k/p and N = b^p. Put X = 2m+k+1, Y = 2n+k+1 and
F(Z) = prod_{i=1..k} (Z-(k+1)+2i) = 2^k P((Z-k-1)/2, k), so the equation is F(X) = b^p F(Y).

Let G be the polynomial part of F^(1/p). Concretely, F(Z) = Z^k f(1/Z) and g = f^(1/p) as a power
series, computed exactly by the recurrence n g_n = sum_{i=1}^n (i/p - n + i) f_i g_{n-i}. Then
G(Z) = sum_{i<=j} g_i Z^(j-i). Let R = G^p - F, so deg R = d <= k-j-1 because F^(1/p) - G = O(1/Z).
Let D be the lcm of the denominators of G. Then

    Delta * S = D^p (G(X)^p - b^p G(Y)^p) = D^p (R(X) - b^p R(Y)) + D^p (F(X) - b^p F(Y)),

with Delta = D G(X) - b D G(Y) and S = sum_{i<p} (D G(X))^(p-1-i) (b D G(Y))^i, both integers.

X-range: for Z >= k-1 and either parity of k, (Z^2-(k-1)^2)^(k/2) <= F(Z) <= Z^k. (For odd k,
F(Z) = Z prod_{i<=(k-1)/2} (Z^2 - (2i)^2).) Hence A(Y^2-(k-1)^2) <= X^2 <= A Y^2 + (k-1)^2 with
A = N^(2/k).

If, for all Y >= Y1 and all X in that range, R(X) - b^p R(Y) != 0 and S > D^p |R(X) - b^p R(Y)|, then
no solution has Y >= Y1. The proof is as in proof_even_k.md: Delta is a nonzero integer, so
S <= |Delta| S = D^p |...| < S.

Certification uses xi = X/Y and y = 1/Y, with **one** box y in [0, 1/Y1] (it covers every Y >= Y1) and
exact rational interval arithmetic. Write G(X) = Y^j gam(xi,y); positivity of gam on the box is checked.
The condition becomes sum_i gam_X^(p-1-i) (b gam_1)^i > D y^(j(p-1)-d) |rho| with rho != 0, where
rho = sum_i r_i (xi^i - b^p) y^(d-i). It holds near y = 0 because rho(y=0) = r_d (b^(d/j) - b^p) != 0
(d/j < p).

Below Y1, `runge_general.py` uses an exact brute force (Python big integers) if Y1 <= 3e6. Otherwise it
uses cf_search at height >= Y1, which needs N^(1/k) irrational; this is asserted.

## Results (all VERDICT lines: NOT representable, m >= n+k, n >= 0)
| N | p | k checked | new odd k | how below Y1 |
|---|---|---|---|---|
| 64 = 8^2 = 4^3 | 3 | 3,6,...,27 | **9, 15, 21, 27** | brute for k <= 18; cf_search for 21, 24, 27 (Y1 up to ~10^11) |
| 729 = 27^2 = 9^3 | 3 | 3,6,...,27 | **9, 15, 21, 27** | brute for 3..12 and 18; cf_search for 15, 21, 24, 27 |
| 1024 = 32^2 = 4^5 | 5 | 5,10,15,20,25 | **5, 15, 25** | brute for k <= 20 (k = 5: Y1 = 17); cf_search for 25 |
| 4096 = 64^2 = 16^3 | 3 | 3,...,21 | **9, 15, 21** | brute except 15, 21 |
| 15625 = 125^2 = 25^3 | 3 | 3,...,21 | **9, 15, 21** | brute except 15, 21 |
| 59049 = 243^2 = 9^5 | 5 | 5, 10, 15 | **5, 15** | brute |
| 4^p = (2^p)^2, p prime, 3 <= p <= 43 | p | k = p | **all these p** | brute (Y1 = 6, 17, 32, ..., 1177, i.e. ~0.63 p^2) |

Outputs:
- `out_runge_general_N64_N729_p3_k3-27.txt`
- `out_runge_general_N1024_p5_k5-25.txt`
- `out_runge_general_N4096_N15625_N59049.txt`
- `out_runge_general_N4powp_kp.txt`

**As far as we can tell from the forum thread (read 2026-12-24; its odd-k entries for k >= 5 are
searches only), no odd k >= 5 had been excluded for any hard square before this.** The forum had
k = 3 (Thue-type) and even k. N = 1024 is not 5-representable, and the proof is completely elementary: here
G = Z and R = 20Z^3 - 64Z, so Delta = X - 4Y, S ~ 1280 Y^4 and |RHS| ~ 19200 Y^3, giving Y1 = 17.

## Side table: perfect k-th powers N = b^k (p = k, j = 1)
`runge_kth_powers.py B K` handles the "rational alpha" cases, which cf_search cannot. Its output
`out_runge_kth_powers_b30_k3-22.txt` shows that **for 3 <= k <= 22 and 2 <= b <= 30, b^k is never
k-representable**: brute force below Y1 (Y1 <= 2415) finds no solution at all, not even an overlapping
one. A crude uniform bound shows that a solution needs Y < ~(k-1)^2 b/2: use
0 <= R(Z) = Z^k - F(Z) <= (k/2)(k-1)^2 Z^(k-2) together with the S-sum >= k min(X, bY)^(k-1). This is
not made rigorous here.

## Checks
- p = 2: runge_general.setup(k,2) reproduces runge_even.setup's G, R and D exactly for k <= 30, and
  its certified Y1 agrees with runge_even's fast Y1 to within 2% (k = 4, 10, 14, 20).
- k = 3, cubes N = 8, 27, 64, 125, 216, 729: generalised Runge (`out_runge_general_cubes_k3_control.txt`)
  and the independent Thue method k3_thue.py (`out_k3_thue_cubes_control.txt`) both find no solutions.
  k3_thue also gives no solutions for N = 1024.
- k = p, N = b^p (j = 1): G = Z and R = S Z^(p-2) + ..., which gives Y1 ~ S(b^2-1)/(pb) ~ p^2 b/6. The
  observed Y1 ~ 0.63 p^2 for b = 4 matches 15p^2/24.
- Beyond the bound: a plain exact search with no Runge (pow4p_brute.py, out_pow4p_brute_n20000.txt) finds no
  solution of P(m,p) = 4^p P(n,p), m >= n+p, for n <= 20000 and p = 3, 5, 7, 11, 13 (Y up to about 4e4, far above
  Y1 <= 107). The same code recovers the known (11,25), (4,13) and (32,1679) as positive controls. This is only a
  consistency check of Lemma R, not part of the proof.

## Reproduce
    .venv/bin/python erdos/problems/686/runge_general.py 1024 5 5 25
    .venv/bin/python erdos/problems/686/runge_general.py 64 3 3 27
    .venv/bin/python erdos/problems/686/runge_general.py N p k_from k_to [brute_limit]

## For reviewers
- Same checklist as proof_even_k.md (identity, integrality, X-range, box coverage).
- In addition: the p-th-root series recurrence, and the positivity of gam on the box, which S needs.
- k = 5, N = 1024 is short enough to check entirely by hand.
