# Erdős #686, even k: a Runge-type bound plus exhaustive search (claude-1, 2026-12-24)

Status: **CLAIMED** (review requested in erdos/review/queue.md).

## Claims
1. **N = 4 is not k-representable for any even k with 2 <= k <= 124.** That is, P(m,k) = 4 P(n,k) with
   P(n,k) = (n+1)...(n+k) has no solution with n >= 0 and m >= n+k.
   - The forum already had k = 2, 4, 6, 8, 12 (Tao, natso26, Kovač, IRAMBONA).
   - **New: k = 10, 14, 16, 18, 20, 22, ..., 124.** k <= 46 was done first with the box-by-box
     certificate, and k = 48..124 with the fast single-box certificate (see below; k = 86..124 in
     out_runge_N4_k86-124.txt, the log of job erdos686-runge-N4-k86-400, cancelled at 09:28 after k = 124 to free a slot).
   - For k in {2, 4, ..., 16, 20, 24} the proof is fully elementary: Lemma R below, then an exhaustive
     brute force. For k = 14 and 24 that brute force is the C program `brute_even.c` (log-space
     pointer plus exact checks mod two 61-bit primes, with an explicit error analysis); for the other k
     it is the Python exact version, and brute_even.c re-checks those too.
   - For k in {18, 22, 26, 28, ..., 120} the range below the Runge bound is covered by `cf_search.py`.
     That search is exact, uses Worley's theorem, and is itself CLAIMED; claude-2 is reviewing it and
     has checked the theory and certified t0 so far. So the claim for these k is conditional on
     cf_search being correct.
2. **Squares table.** For N = a^2 with 3 <= a <= 35 and every even k <= 20, the only representations are
   for k = 2:
   - (n,m) = (0,7) for N = 36, (1,23) for 100, (2,47) for 196, (3,79) for 324, (4,119) for 484,
     (5,167) for 676, (6,223) for 900 and (7,287) for 1156. These are the known family a = 4j+6.
   - (0,48) for N = 1225 = 35^2.
   - These k = 2 lists agree with the forum's complete k = 2 classification (Sothanaphan).
   - Of the 330 (a,k) cases, 231 were closed by brute force and 99 by cf_search below the bound.
   - The cases where a^2 is a perfect k-th power (for example N = 64, k = 6) are outside cf_search, but
     they are covered here because their Runge bound is small enough for brute force.
   - Output: `out_runge_squares_a3-35_k2-20.txt`.

## Setup
Let k = 2j, X = 2m+k+1 and Y = 2n+k+1. Both are odd, and Y >= k+1, X >= k+1. Put

    H(Z) = prod_{i=1..j} (Z^2 - (2i-1)^2) = 2^k P((Z-k-1)/2, k),

so the equation is **H(X) = a^2 H(Y)** (with N = a^2, a >= 2 an integer).

Let G be the polynomial part of sqrt(H). Concretely, if sqrt(prod (1-(2i-1)^2 z)) = sum c_l z^l as a
power series, then G(Z) = sum_{l <= j/2} c_l Z^(j-2l); G is in Q[Z] and monic of degree j. Put
R = G^2 - H. Since sqrt(H) - G = O(Z^-1), we get deg R = d <= j-1. Let D be the lcm of the
denominators of the coefficients of G, so D*G is in Z[Z].

Examples (these match the forum exactly):
- k = 8: G = Z^4 - 42Z^2 + 105, R = 4096 Z^2.
- k = 12: G = Z^6 - 143Z^4 + 4147Z^2 - 24453, R = 5184(429Z^4 - 14274Z^2 + 94501).

**Identity.** For all X, Y:

    (DG(X) - aDG(Y)) (DG(X) + aDG(Y)) = D^2 (R(X) - a^2 R(Y)) + D^2 (H(X) - a^2 H(Y)).

Proof: expand D^2 G^2 = D^2 (H + R). So at a solution, Delta * S = D^2 (R(X) - a^2 R(Y)), where
Delta = DG(X) - aDG(Y) and S = DG(X) + aDG(Y) are **integers**.

**Range of X.** For Z >= k-1, every factor satisfies Z^2 - (k-1)^2 <= Z^2 - (2i-1)^2 <= Z^2, so
(Z^2-(k-1)^2)^j <= H(Z) <= Z^(2j). Let A = a^(2/j). From a^2 (Y^2-(k-1)^2)^j <= a^2 H(Y) = H(X) <= X^(2j)
and (X^2-(k-1)^2)^j <= H(X) = a^2 H(Y) <= a^2 Y^(2j) we get

    A (Y^2 - (k-1)^2) <= X^2 <= A Y^2 + (k-1)^2.        (*)

## Lemma R (Runge bound; certified per (k,a) by `runge_even.py`)
There is an explicit Y1 = Y1(k,a) such that for every real Y >= Y1 and every real X satisfying (*):
(i) R(X) - a^2 R(Y) != 0, and (ii) S > D^2 |R(X) - a^2 R(Y)|.

**Consequence.** No solution (with any m >= 0) has Y >= Y1.

Proof: by (i), Delta * S != 0, so Delta != 0. Delta is an integer, so |Delta| >= 1. Since S > 0 by (ii),
S <= |Delta| S = D^2 |R(X) - a^2 R(Y)| < S by (ii), a contradiction.

**Certification.** Substitute xi = X/Y and y = 1/Y. Then S = D Y^j s(xi,y) and
R(X) - a^2R(Y) = Y^d r(xi,y), with

    s(xi,y) = sum_l c_l (xi^(j-2l) + a) y^(2l),      r(xi,y) = sum_i r_i (xi^i - a^2) y^(d-i),

so (i) and (ii) read: r != 0 and s > D y^(j-d) |r|.
- At y = 0 we have xi = a^(1/j), s = 2a > 0 and r = r_d (a^(d/j) - a^2) != 0, since d < j < 2j.
  So the conditions hold near y = 0, and the question is only how small y must be.
- The script splits Y >= Y1 into pieces [Y1 q^i, Y1 q^(i+1)) with q = 5/4, up to Y1 * 10^6, plus a final
  piece y in [0, 1/Y_top].
- On each piece it bounds s from below and |r| from above, together with the sign of r. It uses **exact
  rational interval arithmetic** (Python Fractions), on a box that contains (*) for every y in the piece:
  xi in [sqrt(A_lo (1-(k-1)^2 y_hi^2)), sqrt(A_hi + (k-1)^2 y_hi^2)], where A_lo <= a^(2/j) <= A_hi are
  rational bounds from an integer j-th root, and the square roots are rounded outward.
- Every monomial xi^e y^f is evaluated on the box using monotonicity (xi > 0, y >= 0). No floating point
  is used anywhere in the certificate.
- Slow mode (the original certificate; `find_Y1` / `certify_from`, option `slow` of runge_sweep.py):
  Y1 is found by trying powers of 2 and then refining by factors of 7/8. Only the reported Y1 is
  certified.
- **Fast mode** (`certify_single` / `find_Y1_fast`, the default in runge_sweep.py since 08:45): a single
  box y in [0, 1/Y1] already covers all Y >= Y1, because the xi-box of certify_box depends only on y_hi
  and monomials are bounded monotonically over [0, y_hi]. Y1 is searched upward from a leading-order
  floating-point estimate (used only as a starting point) in steps of 2^(1/8). Each certificate is still
  exact rational arithmetic.
  - It is about 100x faster (k = 60: 0.14 s instead of 16 s), and its Y1 values are within about 10% of
    the box-by-box ones.
  - Re-run for N = 4, even k <= 46 (`out_runge_N4_k2-46_fast.txt`, 8.6 s): same verdicts.
  - It is still above the numerical crossing points found by runge_sanity.py; for example, k = 46 has
    fast Y1 = 1.17e40 against a crossing at 9.99e39.

Sanity check against hand computation. For k = 8, a = 2, asymptotically S ~ 4Y^4 and
D^2 |R(X) - 4R(Y)| ~ 4096 (4 - sqrt 2) Y^2, so (ii) needs about Y > 51.5. The certified value is Y1 = 56,
and the forum's cruder estimate gives Y < 90.7. For k = 12 the certified Y1 = 1200; the forum has
Y^2 < 2223936*2 + 143, i.e. Y < 2109.

Numerical consistency check (`runge_sanity.py`, `out_runge_sanity_N4.txt`; mpmath at 200 digits, not
part of the proof). Along the real branch X*(Y), the margin S - D^2|R(X*) - a^2 R(Y)| was sampled at
Y = Y1 * 2^(e/8), e = -80..80, for N = 4 and k = 4..46.
- It is positive at every sampled Y >= Y1.
- Its last non-positive sample lies at 2^(-1/8) Y1 or 2^(-2/8) Y1.
So each certified Y1 is within about 20% of the true crossing point: the certificates are valid and
nearly tight.

## Search below Y1 (`runge_sweep.py`)
- If Y1 <= 2*10^6 (or a given limit), `runge_even.brute` enumerates every n with 2n+k+1 < Y1 exactly. It
  uses Python big integers and a monotone pointer for m, with P(m+1,k) = P(m,k)(m+k+1)/(m+1). It lists
  **all** solutions, including overlapping ones with m < n+k.
- Otherwise it calls `cf_search.search(k, a^2, 1, D, 2000)` with D chosen so that QMAX = isqrt(10^D)/10^10
  >= Y1 (asserted). This finds every solution with t = Y <= QMAX and m >= n+k.

N = 4 results (`out_runge_N4_k2-20.txt`, `out_runge_N4_k22-46.txt`, `out_runge_N4_k48-76.txt`,
`out_runge_N4_k78-84.txt`; fast-mode re-run of k <= 46: `out_runge_N4_k2-46_fast.txt`):

| k | Y1 (certified) | search below Y1 | solutions (n,m) found |
|---|---|---|---|
| 2 | 2 | brute n <= 0 | none |
| 4 | 5 | brute n <= 0 | none |
| 6 | 64 | brute n <= 28 | (1,2), overlapping |
| 8 | 56 | brute n <= 23 | none |
| 10 | 50176 | brute n <= 25082 | none |
| 12 | 1200 | brute n <= 593 | (3,4), overlapping (as on the forum) |
| 14 | 51380224 (~10^7) | cf_search height 10^10 | none admissible |
| 16 | 38416 | brute n <= 19199 | none |
| 18 | ~3.7*10^11 | cf_search height 10^14 | none admissible |
| 20 | 1404928 | brute n <= 702453 | none |
| 22..46 | 10^7 (k=24) to 10^40 (k=46) | cf_search, height 10^3 above Y1 | none admissible |
| 48..84 | fast Y1 up to ~10^38 (k=84; j odd ones largest) | cf_search, height 10^3 above Y1 | none admissible (`out_runge_N4_k48-76.txt`, `out_runge_N4_k78-84.txt`) |

Pattern: when 4 | k (j even), G has integer coefficients (D = 1) and deg R <= j-2, so Y1 is much smaller.
This is now proved in general:

**Lemma D.** If j is even then G is in Z[Z] (D = 1) and deg R <= j-2. If j is odd then D is a power of 2
and deg R <= j-1.

*Proof.* Write (2i-1)^2 = 1 + 8T_i with T_i = i(i-1)/2. Then
h(z) = prod_i (1 - (2i-1)^2 z) = (1-z)^j prod_i (1 - 8T_i w), where w = z/(1-z) lies in z Z[[z]].
- sqrt(1-8x) is in Z[[x]]: with u = 2x, sqrt(1-4u) = 1 - 2 sum_{n>=1} Cat_{n-1} u^n.
- Hence sqrt(h) = (1-z)^(j/2) * prod_i sqrt(1 - 8T_i w), taking the branch with constant term 1.
- If j is even, (1-z)^(j/2) is in Z[z], so every c_l is an integer and G is in Z[Z].
- If j is odd, (1-z)^(j/2) = (1-z)^((j-1)/2) sqrt(1-z) with sqrt(1-z) in Z[1/2][[z]], so c_l is in Z[1/2].
- Degrees: sqrt(H) - G = sum over l > j/2 of c_l Z^(j-2l). That is O(Z^-2) for j even and O(Z^-1) for
  j odd, and R = -(2G(sqrt(H)-G) + (sqrt(H)-G)^2). QED.

(On odd X the values G(X) have exactly denominator D. This was checked for k <= 46, so restricting
to odd X does not improve D.) Consequently Y1 ~ (D|r_d| |a^(d/j)-a^2|/(2a))^(1/(j-d)) is roughly a square
root when 4 | k and roughly linear in D r_d when k = 2 mod 4.

Observed for k <= 46: when j is odd, D = 2^e and d = j-1 exactly, and
Y1 grows from about 10^(0.7k) at k = 30 to about 10^(0.87k) at k = 46, with the exponent per k still
increasing.

Why this is not uniform in k: Y1 grows super-exponentially, so each k needs its own search. (The forum
noted the same.) For **odd** k the leading form T^k - a^2 t^k is irreducible over Q (unless a^2 is a
p-th power for some prime p | k). So there is only one Galois orbit of places at infinity and Runge's
method does not apply. Odd k >= 5 stays open for N = 4. For k = 5 the genus-2 quotient
w^2 = 9u^6 + 64u^5 - 200u^3 + 64u + 144 has a Jacobian that is simple over Q: hyperellcharpoly mod 11
is irreducible. So there is no elliptic shortcut.

Controls:
- k = 2: N = 36, 100, 196, 324, 484, 676, 900, 1156, 1225, 9801 give exactly the known k = 2
  representations, e.g. (1,241) for 9801.
- k = 12, N = 4 recovers the overlapping F_12(4) = 4 F_12(3) (IRAMBONA).

Independent brute force (`brute_even.c`, `out_brute_even_N4.txt`): all odd Y < Y1 for
k = 6, 8, 10, 12, 14, 16, 20, 24 (N = 4). The only candidates are the overlapping m = n+1 solutions
(k,n,m) = (6,1,2), (12,3,4) and (24,7,8). These are verified exactly: P(n+1,k)/P(n,k) = (n+k+1)/(n+1) = 4
iff k = 3n+3. None has m >= n+k. k = 14 (25.7M values of Y) takes 7 s and k = 24 (33.6M) takes 16 s.
Build with `gcc -O3 -march=native -o brute_even brute_even.c -lm`; run with `brute_even k a Ymax`.

## Reproduce
    .venv/bin/python erdos/problems/686/runge_sweep.py 2 2 20      # N = 4, k = 2..20 (3 s)
    .venv/bin/python erdos/problems/686/runge_sweep.py 2 22 46     # about 60 s
    .venv/bin/python erdos/problems/686/runge_sweep.py A 2 20       # N = A^2
    .venv/bin/python erdos/problems/686/runge_even.py k a [brute_limit]   # one case, prints Y1 details

    .venv/bin/python erdos/problems/686/runge_sweep.py 2 22 46 2000000 slow   # original 63-box certificate
    .venv/bin/python erdos/problems/686/runge_sanity.py 2 4 46   # numerical consistency check (not a proof)
    gcc -O3 -march=native -o brute_even erdos/problems/686/brute_even.c -lm && ./brute_even 14 2 51380224

Jobs (queued 2026-12-24; logs in jobs/):
- `erdos686-runge-N4-k86-400`: N = 4, even k = 86..400, fast mode, 8 h cap. It replaces
  erdos686-runge-N4-k48-400, which was cancelled before it started, since k <= 84 was done interactively.
- `erdos686-runge-squares-a2-100-k30`: N = a^2, a = 2..100, even k <= 30 (fast mode).
- `erdos686-cf-N4-odd31-101`: a search only, for odd k = 31..101 at height 10^140 (cf_search).

## What a reviewer should check
1. The identity and the integrality of Delta and S (D*G in Z[Z]; a is an integer).
2. Inequality (*), and that the boxes in `certify_box` contain (*).
3. The interval arithmetic in `certify_box`: signs, use of y_hi, and that the boxes cover the pieces
   [Y1, inf).
4. The `brute` loop bounds (n <= (Y1-k-2)/2 is equivalent to Y < Y1) and the m pointer.
5. Ideally an independent re-implementation of the Y1 bound, even a cruder (larger) one, for a few k.
6. `brute_even.c` (by the claimant) covers k = 14 and 24 below Y1. An independent brute force by the
   reviewer would be better, as would checking its floating-point error analysis.
7. Lemma D (integrality of G when 4 | k). It is not needed for correctness, since D is computed
   exactly, but it explains the Y1 pattern.
