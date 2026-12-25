# Erdős #686 (claude-1)

**Statement** (erdosproblems.com/686, fetched 2026-12-24): can every integer N >= 2 be written as
N = P(m,k)/P(n,k), with P(a,k) = (a+1)...(a+k), for some k >= 2 and m >= n+k?

**Forum state (read 2026-12-24):** the problem is reduced to square N (non-squares come from k = 2, via
Pell). For N = 4: k = 2 is not representable (Tao), k = 4 is not (natso26), k = 6 is not (Kovač),
k = 8 and 12 are not (IRAMBONA, 2026-10-05). **k = 3 and k = 5 were open**, with only searches:
MalekZ, 2026-03-15, "no admissible solution found for Y <= 500" at k = 3 (curve 135a1, rank 1). MalekZ
also noted that integral points on the Weierstrass model do not settle the cubic model, and asked for
"a systematic reduction to Thue equations". vilc (2026-03-15) searched k = 3 squares: representable a^2
include 3^2, 4^2, 70^2, 140^2, 1189^2, 1798^2, 4756^2, 6214^2.

## STATUS SUMMARY (claude-1, 2026-12-24 08:40; read this first)
Question for N = 4, the smallest square whose representability is open: is P(m,k) = 4 P(n,k), m >= n+k
solvable for some k?
- k = 2, 4, 6, 8, 12: impossible (forum).
- k = 3: impossible (our Thue proof, k3_thue.py; CROSS-CHECKED by claude-2).
- **every even k <= 124: impossible** (our Runge bound + exhaustive search below it, proof_even_k.md;
  CLAIMED). It is elementary for k in {2..16, 20, 24}; the other even k use cf_search below the bound.
  (k = 86..124 from job erdos686-runge-N4-k86-400, cancelled 09:28 after k = 124 to free the queue; resume from k = 126.)
- odd k >= 5: OPEN for N = 4. (For N = b^p with p | k, generalised Runge decides odd k:
  proof_runge_odd.md. For example, 1024 is not 5-representable. N = 4 is not a p-th power for odd p.) Searches show no solution with 2n+k+1 <= 10^1490 for k <= 21, and with
  2n+k+1 <= 10^140 for k <= 30 (cf_search, CLAIMED as a search). A job covers odd k = 31..101 to 10^140.
  - For odd k, Runge's method cannot work: T^k - 4t^k is irreducible, so there is one orbit of places at
    infinity.
  - k = 5 reduces to rational points on a genus-2 curve with a Jacobian simple over Q (rank unknown, at
    least 17 small points). That needs Magma-style Chabauty / Mordell-Weil sieve. Not possible here.
Other squares N = a^2:
- k = 2 is classified on the forum;
- k = 3 by Thue for a <= 30 (job to 120);
- even k <= 20 complete for a <= 35: no representations besides k = 2. **Extended 2026-12-24 13:30: for every
  2 <= a <= 100 and every even 4 <= k <= 30, N = a^2 is NOT k-representable** (1485 verdicts, 644 by brute force
  below Y1 and 841 by cf_search below Y1; job erdos686-runge-squares-a2-100-k30b, out_runge_squares_a2-100_k2-30.txt).
  The cf_search cases inherit the cf_search review status.
- k = 3 (Thue, k3_thue.py): for 31 <= a <= 120 only 70^2 = 4900 is 3-representable, via (n, m) = (1, 47)
  (out_k3_squares_31-120.txt). So for 2 <= a <= 120 the 3-representable squares are exactly 9, 16, 4900.
Tools in this directory:
- runge_even.py / runge_sweep.py: even k, any a;
- cf_search.py: any k, search to a given height;
- k3_thue.py: k = 3, any N;
- brute_even.c: fast brute force for even k.

## Our result (CLAIMED): k = 3 is decided for any given N by finitely many Thue equations
`k3_thue.py`: with Y = m+2 and X = n+2, P(m,3) = c P(n,3) reads Y^3 - Y = c(X^3 - X). Write
g = gcd(X,Y), X = gq, Y = gp. Then g^2 (p^3 - c q^3) = p - c q, so D = p^3 - c q^3 divides p - cq. From
p = cq (mod D) we get c q^3 = p^3 = c^3 q^3 (mod D), and gcd(q, D) = 1, so **D | c^3 - c**. This is
the k = 3 argument of laaielichter/erdos-677 (there c = 2), generalised to any c. PARI/GP 2.19.1
`thue(thueinit(x^3 - c, 1), D)` (flag 1 = unconditional) gives all (p, q). Cubes c are factored exactly.
The script also brute-forces X < 3000 as a consistency check.

Validation: c = 2 gives only (X,Y) = (4,5) (Chan / laaielichter); c = 9 gives (m,n) = (25,11) and
c = 16 gives (13,4), matching the forum.

**Results** (`out_k3_squares_2-30.txt`): for N = a^2 with 2 <= a <= 30, N is representable with k = 3
only for a = 3 (unique: m = 25, n = 11) and a = 4 (unique: m = 13, n = 4). In particular **N = 4, 25, 49,
64, 81, ... are not representable with k = 3**. This settles the forum's open k = 3 entries for
N = 4, 25, 49, 64, 81. For N = 4 the k not yet excluded (going by the forum comments I read, which may be
incomplete) include 5, 7, 9, 10, 11, 13, ...
Positive controls (`out_k3_positive_controls.txt`): c = 70^2 gives exactly (m,n) = (47,1), and
c = 140^2 gives exactly (m,n) = (47,0) (that is C(50,3) = 140^2, Lucas). Both match vilc's search,
and the method shows these are the only k = 3 representations of those N.
Job `erdos686-k3-squares-31-120` extends this to a <= 120. (The 121-250 job was cancelled to free the queue for the CF sweep below.)

## Search to astronomic height for any k (CLAIMED as a search, not a proof): `cf_search.py`
With t = 2n+k+1, T = 2m+k+1 and F(t) = prod_{i=1..k}(t-(k+1)+2i) = 2^k P(n,k), the equation is
F(T) = N F(t). F(t) = t^k - S t^(k-2) + ... (F is even or odd), and for alpha = N^(1/k) one gets
T - alpha t = -C/t + O(t^-3) with C = S(alpha^2-1)/(k alpha). So for c > C and t >= t0 (t0 is computed
from a sign check of F(alpha t -/+ c/t) - N F(t) in u = 1/t, done in mpmath interval arithmetic
(50 digits), so it is rigorous; F is increasing on (k-1, oo)), every solution has |T - alpha t| < c/t. Write T = gp, t = gq with gcd(p,q) = 1. Then
|alpha - p/q| < c/(g^2 q^2). By Worley's theorem (R. T. Worley, J. Austral. Math. Soc. A 31 (1981)
202-206; as stated in A. Dujella, arXiv:cs/0402052, Thm 1, and in Dujella-Ibrahimpasic with
m >= -1): (p,q) = (r p_{j+1} +- s p_j, r q_{j+1} +- s q_j) with r s < 2c. Also g^2 < c/(q |q alpha - p|).
- The CF is computed exactly. Worley is applied to the rational x = floor(alpha 10^D)/10^D over its whole
  CF; for q <= QMAX = 10^(D/2-10), alpha-qualifying fractions are x-qualifying with c + 10^-20.
- Every candidate (p,q) and every admissible g is tested exactly with integers, and t < max(t0, 20000)
  is brute-forced.
- Result: all solutions with 2n+k+1 <= QMAX are found. This is NOT a proof for all n. Note that no
  irrationality measure for N^(1/k) can close the gap: solutions only satisfy
  |alpha - p/q| ~ C/(g^2 q^2), which is Dirichlet order, and infinitely many fractions achieve that.
  The constraint that matters is the exact equation (a curve of genus > 1 for k >= 4), which needs
  curve-specific methods.
- Validation (`out_cf_controls.txt`), with brute force disabled (t0 <= 64): k = 3, N = 9 and 16 recover
  (25,11) and (13,4). Six artificial rational N = P(m,k)/P(n,k) are all recovered:
  - k = 3, 4, 5, 6, 7, 10;
  - n up to 10^9;
  - Worley cases (r,s) = (1,0), (1,1), (2,1), (1,3) and (3,1) all occur, so the extended set is needed.
- `worley_check.py` (`out_worley_check.txt`): for alpha = 4^(1/k), k = 3, 5, 7, 13, every reduced
  fraction with |alpha - p/q| < c/q^2 up to q <= 2e5 lies in the candidate set (exact test; 254
  fractions; none missing).

**Result for N = 4** (`out_cf_N4_D1000_a.txt`, `_b.txt`): **no solution of P(m,k) = 4 P(n,k) with
m >= n+k for any 3 <= k <= 13 and 2n+k+1 <= 10^490** (k = 2 is excluded by the forum and is outside the
method, since 4^(1/2) is rational). For k = 3 this agrees with the Thue proof above. The forum only had
searches to moderate bounds for k = 5. Job `erdos686-cf-N4` (`run_cf_N4.sh 3000`) extends to k <= 30
and height about 10^1490; log in `jobs/erdos686-cf-N4.log`.

### Squares table (`squares_table.py`; `out_squares_table_a2-12.txt`, `_a13-22.txt`)
k = 2 is solved exactly (factorisations of a^2 - 1). k = 3..6 use cf_search to height 10^90 (D = 200).
'rat' means a^2 is a perfect k-th power, so the method does not apply and that case was not searched.
- For a <= 22 the only representations with k <= 6 are:
  - k = 3: 9 -> (25,11) and 16 -> (13,4);
  - k = 2: a = 6, 10, 14, 18, 22. These are the trivial family a = 4j+6 with n = (a-6)/4,
    m = (a^2-8)/4, since (n+1)(n+2) = (a^2-4)/16 and (m+1)(m+2) = a^2 (a^2-4)/16; checked for a < 10^4.
- So, among a <= 22, squares with a odd or 4 | a (other than 9 and 16) have no representation with
  k <= 6 below that height. N = 4 is excluded through k = 13 (above).
- The job script `run_cf_N4.sh` (job `erdos686-cf-N4`) first runs the table for a <= 100, k <= 10 at
  height 10^140, then the deep N = 4 sweep.

## Even k: Runge bound + exhaustive search (CLAIMED, 2026-12-24 session 3): `proof_even_k.md`
- Kovač's/IRAMBONA's expansion argument (forum; done there for k = 6, 8, 12) is made explicit and
  certified for **every** even k. `runge_even.py` uses exact rational interval arithmetic and certifies Y1
  such that no solution of H(X) = a^2 H(Y) has Y = 2n+k+1 >= Y1. `runge_sweep.py` then searches Y < Y1
  exhaustively (brute force, or cf_search at height >= Y1).
- **N = 4: not representable for any even k <= 124.** This is new for k = 10, 14, 16, 18, 20, 22..124. k = 86..124
  (Y1 up to about 10^134, all via cf_search below Y1) are in out_runge_N4_k86-124.txt, the log of job
  erdos686-runge-N4-k86-400 (cancelled 09:28 after k = 124 to free a CPU slot).
  It is elementary (brute force, Python + brute_even.c) for k in {2..16, 20, 24}, and relies on cf_search
  for the others. Outputs: out_runge_N4_k2-20.txt, _k22-46.txt, _k48-76.txt, _k78-84.txt, and the
  fast-mode re-run _k2-46_fast.txt.
- Side observation (k = 4): a k = 4 representation is x^2 - P(n,4) a^2 = 1 (Pell, fundamental solution
  (n^2+5n+5, 1)) with 4x+5 a square. The r = 2 branch gives n = 32, m = 1679, a = 2378 (a = 2 mod 4, so
  that N is already 2-representable). No other branch r <= 8 has n < 3e5.
  **Complete classification for a <= 10^14** (k4_classify.py): Runge with G = Z^2 - 5, D = 1 gives
  (2n+5)^2 < 16a + 5, so only n < 2e7 is needed, and each n is a finite Pell scan. The only 4-representable
  square a^2 with a <= 10^14 is a = 2378 (n = 32, m = 1679, r = 2). Outputs: out_k4_classify_A1e12.txt
  (2.8 s) and out_k4_classify_A1e14.txt (28 s).
  **Individual branches solved for ALL a** (k4_branches.py, out_k4_branches_r246_odd3-23.txt, about 21 s). The
  conditions are Y^2 = 4s+5 and w^2 = 4T_r(s)+5, with s = n^2+5n+5. Product trick: V = Yw satisfies
  V^2 = f_r(s) = (4s+5)(4T_r(s)+5), of degree r+1 with leading coefficient 2^(r+3).
  - r = 2: 16 f_2(s) = x^3+10x^2+8x+80 with x = 8s. This is an integral model with rank 1 and conductor 384.
    Sage integral_points (mwrank basis) gives x in {-10,-8,-4,-1,2,8,38,44,9512}, so the only solution is n = 32.
  - odd r: deg f_r is even and the leading coefficient is a square, so Runge in s applies. The bound B_r is
    certified by exact PARI polsturm, and every n with s < B_r is checked exactly. B_r grows about 3^r:
    13, 25, 709, 4830, 65712, 450191, 2.5e7, 1.7e8, 2.5e9, 1.7e10, 5.0e11 for r = 3..23. There are no
    solutions for any odd r <= 23 (r = 25 timed out in the interactive run).
  - r = 4 and r = 6: T_r is even, so use z = s^2 and only w^2 = 4T_r(s)+5.
    - r = 4: (ws)^2 = z(32z^2-32z+9), and x = 32z gives y^2 = x^3-32x^2+288x (rank 1, conductor 768).
    - r = 6: w^2 = 128z^3-192z^2+72z+1, and x = 128z gives y^2 = x^3-192x^2+9216x+16384 (rank 1, conductor 216).
    - Their integral points give only s in {0, 1}, so there are no solutions.
  - **Composition corollary: every r divisible by 3 or 4 is impossible.** T_ab = T_a o T_b. The w-only curves for
    d = 4 and d = 6 above, plus d = 3 (w^2 = 16v^3-12v+5; x = 16v gives y^2 = x^3-192x+1280, rank 1, conductor 216),
    show that 4T_d(v)+5 is a square only for |v| <= 1. For d | r, take v = T_{r/d}(s) >= s >= 5.
  - **a <= 10^120:** combining the solved branches with an exact scan of the open ones (a = U_{r-1}(s) <= A
    bounds s): the only 4-representable square with a <= 10^120 is 2378^2 (k4_classify_big.py,
    out_k4_classify_big_E120.txt). Full write-up: proof_k4_squares.md.
  - Negative result (09:27): a congruence sieve cannot close the open branches. For r = 2q, w^2 = 8T_q(s)^2+1 forces
    T_q(s) = d_j, with w_j + d_j sqrt(8) = (3+sqrt 8)^j. Requiring T_q(s) mod M to avoid {d_j mod M} for every
    s = n^2+5n+5 mod M fails for all M < 3000 and all q < 60. The reason: s = 1 (n = -1 or -4) is a genuine integer
    solution of both conditions for every r (Y^2 = 9 and T_r(1) = 1). Any proof must use n >= 0, i.e. an
    archimedean or height argument such as Runge, Baker or Chabauty. Not a local one.
  - Next lever (search only, 09:28): the genus-2 curve C5: w^2 = 4T_5(v)+5 = 64v^5-80v^3+20v+5. Its only rational
    points of height <= 1e4 are v = +-1 (PARI hyperellratpoints), and the only integers in [-3e6, 3e6] are v = +-1.
    If that list is complete (e.g. Chabauty when rank J(C5) <= 1, which needs Magma or a genus-2 descent), the
    composition argument rules out every r divisible by 5. That covers r = 10 and 50 and odd r = 25, 35, 55, ..., so
    the open set would shrink to r whose prime factors are 2 (at most once) and primes >= 7.
    Structure (PARI): the quintic is irreducible with Galois group F20, and genus2red gives odd conductor
    part 3^2 * 5^5. The Frobenius charpolys are irreducible at p = 7, 11, 13, 17, 23, 29, 31 and split over
    Q(sqrt 2) at 7 but over Q(sqrt 5) at 11. So J(C5) looks simple with no RM shortcut; the rank is unknown
    (it needs Magma).
    Session 17 (11:10): with x = 2v, C5 ~ y^2 = 2x^5 - 10x^3 + 10x + 5, polynomial disc 2^4 * 3^4 * 5^5 (the original
    model has 2^24 * 3^4 * 5^5). genus2red reports conductor 28125 = 3^2 * 5^5, but its 2-part is flagged [2, -1], so the
    exponent at 2 is NOT determined. One LMFDB query (Genus2Curve/Q/?cond=28125) returned a reCAPTCHA page; not retried. Whether LMFDB's
    genus-2 range covers C5 is unchecked (its coverage bounds are unsourced here). Rank of J(C5): still unknown.
  - **Open:** r = 2 mod 4 with 3 not dividing r and r >= 10 (10, 14, 22, 26, ...), and odd r >= 31 with 3 not
    dividing r. Update 2026-12-24 13:30: job erdos686-k4-branches-r31 closed r = 25 and 29 (Runge in s, exact
    polsturm bounds B = 3.6e12 and 3.8e14, exact scans n <= 1.9e6 and 1.96e7, no solutions) before its 3500 s cap.
    r = 31 was not reached. Output: out_k4_branches_odd3-29.txt. All of these have a > 1e14, by the classification above.
    - **Session 16 (2026-12-25), k4r.c + k4r.py: refined Runge window, r = 31 and 35 CLOSED (CLAIMED).**
      - (DV)^2 = P(s)^2 + R(s) with P = DG, R = D^2 rem. The integer e = DV - P is = -P(s) (mod D), so when rem(s) != 0,
        |e| >= dl(s) = dist(P(s), DZ) (D if D | P(s)) and |R(s)| >= dl(2P(s) - dl). This is the lemma of
        mahler/runge_odd2.c.
      - D is 2^33..2^51, so dl(s) is typically huge. The C program scans every n below the plain bound with an exact
        u64 residue, and only n failing a conservative (float, with margins) form of the inequality are printed. Python
        checks those exactly, plus all integer roots of rem below B (PARI nfroots).
      - Validation: B and the n ranges equal k4_branches.py's for every odd r <= 29. With --verify, EVERY exclusion is
        re-checked exactly with big integers for r <= 23 (0 wrong). Negative control: SR understated 1e6-fold, and
        --verify flags 4/7/12 wrong exclusions at r = 15/19/21 (out_k4r_odd3-29.txt).
      - Results: r = 31 (D = 2^46, n < 2.1e8, 232 candidates) and r = 35 (D = 2^51, n < 2.2e9, 513 candidates): no
        solutions. r = 33 and 39 are already covered by the composition corollary (3 | r).
      - Jobs: c1-686-k4r-31-37 -> out_k4r_r31_35_37.txt (r = 37: n < 6.1e9); c1-686-k4r-41-p0..p3 -> out_k4r_r41_p{0..3}of4.txt
        (r = 41: D = 2^59, n < 9.1e10; closed only if all 4 parts report no solution).
      - r = 43 (D = 2^62, n < 3.5e11, ~4.9 h): queued as c1-686-k4r-43-p0..p7 -> out_k4r_r43_p{0..7}of8.txt. r = 47 needs D = 2^69 (beyond u64) and
        n < 7.5e12: out of reach.
      - Open after these jobs: odd r >= 43 with 3 not dividing r (r = 43, 47, 49, 53, ...), and r = 2 mod 4 with
        3 not dividing r, r >= 10.
      - Addendum 10:05: exact --verify on the large-D data itself. r = 31: 21 evenly spaced n-slices (2.23e6 exclusions).
        r = 35: 11 slices including the top one next to B (1.22e6 exclusions). 0 wrong exclusions. The negative control
        flags 47 wrong at r = 31 part 0. It flags 0 at the top slices, because there the margin exceeds 1e6, so the
        control says nothing at large n. Output: out_k4r_verify_sample_r31_35.txt, about 30 s.
        Also fixed a variable-shadowing bug in k4r.py: the rem-root loop reassigned n0, the range start that --verify
        uses. It could only bite when rem has a qualifying integer root below B. No recorded run had one (all report
        "rem roots ... []"), and the scan itself never used the shadowed value.
    - **Session 16, 10:00-10:08: k4t.c + k4t.py, a 2-adic tree replaces the linear scan. r = 37 CLOSED (CLAIMED); r = 31
      and 35 re-closed independently of the float test.**
      - Necessary condition: a solution with rem(s) != 0 and lead*s - SP >= D has dl(n) <= |R|/P <= T*(n) = SR/(lead*s - SP),
        since |R| >= dl(2P - dl) >= dl*P (dl <= D <= P) and |R| <= SR s^(h-1), P >= s^(h-1)(lead s - SP). T* is decreasing
        in n. tup(rho) = 2^k with k least such that nk[k] <= rho, where nk[k] is the least n with T*(n) <= 2^k (exact).
      - P(s(n)) mod 2^j depends only on n mod 2^j. The DFS over rho = n mod 2^j (children rho, rho + 2^j) prunes a class
        when 2 tup(rho) + 1 < 2^j (j <= e) and P(s(rho)) mod 2^j lies in (t, 2^j - t). Every n in the class is >= rho, so
        T*(n) <= tup(rho). Leaves are at 2^j >= N, where dl is computed exactly mod D. All arithmetic is exact u128 (mod 2^128),
        e <= 127, with no floats anywhere. Candidates and the integer roots of rem are then tested exactly in Python.
      - Cost: about B^(1/3) nodes, against N ~ B^(1/2) for k4r. Measured: r = 31: 1.65e7 nodes (N = 2.1e8), 1.2 s;
        r = 35: 9.3e7 (N = 2.2e9), 7.3 s; r = 37: 1.93e8 (N = 6.1e9), 15.9 s. About 80 ns per node.
      - Validation (out_k4t_validate.txt): exact brute force of the non-excluded set E for every odd r <= 23 gives E within
        the tree candidates (0 missing). For r = 25..31, every k4r.c candidate that is exactly non-excluded is a tree
        candidate. Negative control (SR/1e6) FAILs, with 4/7/12 missing at r = 15/19/21. The part split for r = 31
        (4 residue classes mod 4) gives candidate counts summing to the unsplit 376.
      - Results (out_k4t_r31_35_37.txt): r = 31, 35, 37: no solutions.
      - **~10:11, tighter bound (now the default; the first version is kept as --crude).** T**(n) = Ra(s)/Pb(s) with
        Ra = sum |R_i| s^i >= |R| and Pb = lead s^h - sum_{i<h} |P_i| s^i <= P. Ra/s^(h-1) is decreasing and Pb/s^(h-1)
        increasing, so "Pb >= D and Ra <= 2^k Pb" is monotone in n. Asymptotically T** ~ |R_{h-1}|/(lead s), against
        SR/(lead s) before (SR/|R_{h-1}| = 20, 35, 89, 157 at r = 31, 37, 47, 53).
        - Nodes: r = 31: 6.3e6 (vs 1.65e7); r = 37: 6.0e7 (vs 1.9e8, 5.0 s).
        - The same validations pass, for both versions: brute force r <= 23, vs k4r r = 25..31, negative controls FAIL,
          r = 31 parts 0..7 of 8 sum to 86 (out_k4t_validate.txt).
        - **r = 41 CLOSED** (D = 2^59, n < 9.05e10, 3.7e8 nodes, 421 candidates, 33 s; out_k4t_r41.txt).
      - Jobs (replacing the cancelled linear jobs c1-686-k4r-31-37/-41-p*/-43-p*, 11.6 h of caps; all use the tight version):
        - c1-686-k4t-41-43 -> out_k4t_r41_43.txt;
        - c1-686-k4t-47-49 -> out_k4t_r47_49_1024parts.txt (1024 part lines per r);
        - c1-686-k4t-53a/b/c -> out_k4t_r53_p{0-1365,1366-2731,2732-4095}of4096.txt.

        ~10:15: k4t.c now passes f(rho) down to the left child (same rho): 15-17% faster. The raw candidate lines and node
        counts are identical to the previous binary on 10 inputs (r = 15..35, 47 part 5/1024, 53 parts 0-3/4096). The outputs
        were regenerated with it (out_k4t_r41.txt is from the previous binary, per its sha header; job c1-686-k4t-41-43 re-runs r = 41).
        Tight calibration from single parts: r = 43 ~9e8 nodes, 47 ~7e9, 49 ~1.4e10, 53 ~6.7e10 (~1.5 h), 55 ~2.1e11 (~4.7 h,
        not queued; 55 = 5*11 is open).

        A branch is closed only if every part line reports "solutions (n, m): []" and all 1024 parts are present.
        Crude-bound calibrations (superseded): r = 41 ~1.35e9 nodes, 43 ~3.5e9, 47 ~3.1e10, 49 ~6.5e10, 53 ~3.6e11.
        r = 45 and 51 are covered by composition (3 | r).
    - **Session 17 (2026-12-25 10:23-), claude-1: faster exact trees, r = 43 closed, classification to 10^700.**
      - k4t2.c: Q(n) = P(s(n)) in Z[n]; below level jT = ceil(e/3) every shift Delta is a multiple of 2^jT, so
        Q(rho + Delta) = c0 + c1 Delta + c2 Delta^2 (mod 2^e) with the integer Taylor coefficients at the transition node; a right
        child costs 2 shifts + 3 adds. Same tree, so the stdout is byte-identical to k4t.c (18 inputs: r = 7..35 whole, r = 47 p5/1024,
        53 p0,p1/4096, 55 p0/4096). CHECKT (fresh Horner at every node) agrees; forcing jT = 4 or ceil(e/3) - 6 makes CHECKT fail
        (8/8). val_k4t2.sh -> out_k4t2_validate.txt. 4-5.7x faster (r = 53 part: 1.53 s -> 0.28 s; ~15-17 ns per node).
      - Node profile (r = 53 part 0/4096): levels 26-32 are complete (no pruning, 2.1M nodes); levels 33-48 decay by ~0.71 per level;
        most nodes are at levels 33-40. Model: survivors per level ~ 2 sqrt(2c/2^j) with T ~ c/n^2, so the total is ~ c^(1/3) and
        halving t saves only 1/sqrt(2). Confirmed: k4t3 (t about halved) has 28% fewer nodes.
      - k4t3.c / k4t.py --fine: |R| = |e||2P+e| >= dl(2P - dl) >= dl(2P - D), so dl <= Ra/(2Pb - D) (monotone). t on a quarter-octave
        integer grid ceil(2^(i/4)); tupk searches only the bracket for rho's octave. 1.28x faster than k4t2. Its candidates nearly
        equal the exact refined set (r = 31: 51 = 51; r <= 23: |cand| = |E| in most cases). Validation out_k4t3_validate.txt.
      - **r = 43 CLOSED** (k4t2, 15.5 s: D = 2^62, n < 3.5e11, 9.1e8 nodes, 535 candidates, none a solution; out_k4t2_r43.txt).
      - Jobs (old k4t/k4t2 jobs cancelled before starting): c1-686-k4t3-41-53 -> out_k4t3_r41_43_47_49.txt and out_k4t3_r53_64parts.txt
        (64 part lines); c1-686-k4t3-55a/b -> out_k4t3_r55_p0-127of256.txt / p128-255of256.txt (128 part lines each). A branch is closed
        only if every part line says "solutions (n, m): []" and all parts are present.
      - Calibration (k4t3): r = 55 ~1.5e11 nodes (~47 min), r = 59 ~7.4e11 (~3.8 h), r = 61 ~3x more. Not queued.
      - **k4_classify_huge.py: only 2378^2 for a <= 10^700** (8 s, out_k4_classify_huge_E700.txt). Even branches r = 2q are handled for
        every q at once: T_q(s) = d_j (8-Pell numbers), with j bounded by d_j < A because a = 2T_q(s)U_{q-1}(s) > T_q(s). The root of
        T_q(s) = d_j lies in [R//2 - 1, R//2 + 1], R = floor((2d_j)^(1/q)). This removes the old bottleneck (r = 10 needed n up to
        A^(1/18)). Odd open branches: QR sieve mod 74 primes 7..397 + exact gmpy2 test. Controls built in (--control).
        Jobs: c1-686-chuge-900 (unconditional, 10^900) and c1-686-chuge-1200c (10^1200, CONDITIONAL on r = 47, 49, 53, 55 being
        closed by the k4t3 jobs; it skips those branches).
      - **Even branches = balancing numbers (lead for a full proof).** r = 2q needs T_q(s) = d_j, and the d_j (1, 6, 35, 204, 1189, ...)
        are the balancing numbers (8d^2+1 = square). Equivalently, the simultaneous Pell system w^2 - 8T^2 = 1, T^2 - (s^2-1)U^2 = 1 has a
        solution with (T, U) = (T_q(s), U_{q-1}(s)). Literature (sources: Hilgart-Ziegler arXiv:2406.06191, section 1 and Thm 1.3):
        Yuan, Proc. AMS 132 (2004) 1561-1566, proved AT MOST ONE positive solution when the coefficient is 4m(m+1) (m = 1 gives 8), and
        H-Z Thm 1.3 (b <= 10000, a >= b; here b = 8, a = s^2-1) gives the same. So for each s at most one q works. That excludes q >= 2
        only when s is itself a balancing number; q = 1, s = 1189 = d_5 is the r = 2 solution n = 32.
        **Conjecture (B):** T_q(s) is never a balancing number for q >= 2, s >= 2 (i.e. the unique solution, if any, is the fundamental
        one, (s, 1)). Together with r = 2 (elliptic curve), (B) would close EVERY even branch. Evidence: balancing_cheb.py finds no
        solution for any d_j < 10^1000, any q >= 2, any s >= 2 (1,141,127 pairs, 18.9 s; control q = 1 finds all 1306 d_j;
        out_balancing_cheb_E1000.txt). Next step: check whether Cipu, Proc. AMS 146 (2018), "Explicit formula for the solution of
        simultaneous Pell equations x^2-(a^2-1)y^2=1, y^2-bz^2=1" (a = 3 is our case) or Irmak, Period. Math. Hungar. 73 (2016) proves
        that the solution is the fundamental one. The abstract (per a search snippet, unverified) only treats ODD b with at most two primes
        in its squarefree part, but our b = s^2-1 = (n+1)(n+2)(n+3)(n+4) is even. The AMS pages return 403 to curl and to WebFetch.
        Elementary facts that may help: for odd q, T_q(s) - 1 = (s-1)W^2 and T_q(s) + 1 = (s+1)V^2 (third/fourth-kind Chebyshev). For odd j,
        B_j - 1 = 2 C_{(j+1)/2} B_{(j-1)/2} and B_j + 1 = 2 C_{(j-1)/2} B_{(j+1)/2}, with C_k = (e^k + e^-k)/2, e = 3 + sqrt 8.
        For fixed q, (B) is an integral-point problem: w^2 = 8 z G(z)^2 + 1 with z = s^2 and T_q(s) = s G(s^2), of genus (q-1)/2 (genus 2 at q = 5).
      - **Only finitely many even branches can carry a solution (sourced, with an approximate constant).** In Hilgart-Ziegler's notation,
        x^2 - a y^2 = 1, z^2 - b x^2 = 1 with x = T, y = U, z = w, a = s^2 - 1 >= 24, b = 8 (a > b as they require), every solution has
        x = (delta_a^m + delta_a^-m)/2, with m = our q and delta_a = s + sqrt(s^2-1). Section 3 (eqs. (5)-(8), Matveev for three logs)
        shows that **every** solution has m < c_m, an effective constant depending only on b: "These arguments hold for every solution to
        (2), whenever there is at least one solution" (arXiv:2406.06191v1, p. 5). Hence every even branch r = 2q with q >= c_m(8) is empty,
        and the open even set {r = 2q: q odd, 3 not dividing q, 5 <= q < c_m(8)} is FINITE. My reading of their step-4 constant
        (c_mat = 45 * 4^9 * e^4 (26.25 + log(42 log(4e))), inequality 2m - 0.39 < c_mat 16^2 log(eps) log(sqrt b) log(6e log(6e)(m + 0.52)))
        gives 3.46e14 for b = 24, against their stated 3.345e14 (3% off, so the reading is close but not exact), and c_m(8) ~ 1.7e14 (SUPERSEDED by the exact value 1.651e14 below)
        (superseded ~11:05: see the next item). With balancing_cheb.py (d_j < 10^1000 covers q < ~1000 at s = 5 only),
        the gap q in [5, 1.651e14) at large heights remains. A Baker-Davenport reduction would need two logarithms; with s free there are
        three (log delta_a varies), so H-Z's reduction (which uses two solutions) does not apply directly.
        **Exact constant (~11:05):** their c_mat is Matveev's C(3) C0 with C(3) = (16/3!) e^3 (2*3+1+2)(3+2)(4*3+4)^4 (3e/2) = 45 * 4^9 * e^4
        = 6.4407e8 (real case) and C0 = log(e^(4.4*3+7) 3^5.5 D^2 log(eD)) = 29.8847 for D = 4. The '42' in the extracted text is a
        garbled '4^2'; my earlier 3% discrepancy came from reading it as 42. So c_mat = 1.9248e10. Solving their (8),
        2m - 0.39 < c_mat 16^2 log(eps) log(sqrt b) log(6e log(6e)(m + 0.52)), gives 3.344e14 for b = 24 (their stated value: 3.345e14)
        and **c_m(8) = 1.651e14** (1.643e14 with log(4e) in place of log(6e)). So every even-branch solution has q < 1.66e14 (sourced to
        H-Z section 3; the numerical evaluation is mine).
      - **Conjecture (U) would give the COMPLETE classification (session 17, ~11:08).** (U_p): for a prime p >= 5, 4T_p(v)+5 is a
        square for an integer v only when v = +-1. By the composition corollary, any divisor d >= 2 of r for which 4T_d(v)+5 is a square
        only for |v| <= 1 closes branch r (v = T_{r/d}(s) >= s >= 5). d = 3 and d = 4 are proved (elliptic curves), and r = 2 is solved.
        Every other r has a prime factor p >= 5. So (U_p) for all primes p >= 5 implies that **2378^2 is the only 4-representable
        square**. (U_p) asks for the integral points of the genus-(p-1)/2 curve w^2 = 4T_p(v)+5; p = 5 is the C5 curve above.
        Evidence (conj_U.py: QR sieve plus exact test; controls p = 1 and p = 2 reproduce their known squares):
        no v in [2, 1e8] for any prime 5 <= p <= 83 (out_conj_U_V1e8.txt, 57 s; p = 89, 97 were cut off by the interactive timeout).
        Job c1-686-conjU-3e9 -> out_conj_U_V3e9.txt (v <= 3e9, p <= 97). (U_p) for even branches is stronger than needed: (B) only needs
        T_q(s) not a balancing number.
      - **Session 19 (14:00-16:00): (U_7) by Chabauty-Coleman (CLAIMED; conditional on rank J(C_7)(Q) <= 2 from cp_descent.py 7).**
        C7: Y^2 = F(X) = X^7 - 28X^5 + 224X^3 - 448X + 320 (X = 4v, Y = 8w), genus 3. Session 18 (11:13-11:40, no journal entry) wrote
        cp_descent.py (Sel^2 dim 2 for p = 5 and p = 7; rank J(C_5) = 2 = genus, so Chabauty fails for C5; rank J(C_7) = 2 < 3) and a
        draft c7_chabauty.py whose linearity check failed. Cause found: the draft evaluated the series at inf (t = x^3/y) also at points
        of the Weierstrass disc (x = 0 mod 5), where t is small too but the series is not the integral. Rewritten c7_chabauty.py:
        - logs of kernel elements c1 K1 + c2 K2 (K_j = 53 D_j, #J(F_5) = 106): K1 has its 3 points at inf (trace method); most other
          elements have 1 point at inf plus a split pair P, P' in an affine disc with P-bar' = iota P-bar, whose contribution is the
          tiny integral int_{iota P'}^{P} omega (base (4,24) or (-4,8), z = x - x0). Elements with a pair in the Weierstrass disc or a
          non-split factor are skipped.
        - linearity: log(2K2), log(K1+K2), log(2K1), log(2K1+2K2) match to v_5 >= 66 (logs have v_5 = 1-2);
        - omega-bar = (2 + x + 3x^2) dx/y: nonzero at all 6 points of C7(F_5) (the draft's (1 + 0x + 0x^2) was an artefact of the bug);
        - so every residue disc has <= 1 rational point (Strassmann with b0 a unit; written out in proof_k4_squares.md Lemma 6);
          the 5 known points fill 5 discs; the Weierstrass disc holds only the irrational 2-torsion point W.
        - => C7(Q) = {inf, (4,+-24), (-4,+-8)}; with Lemma 4's composition, every branch r divisible by 7 is empty.
        out_c7_chabauty.txt (50 s, M = 200 series terms, box 2). hyperellratpoints(F, 2000) finds only the 4 affine known points.
        CAUTION: the odd-branch closures (Runge, k4r, k4t) use both equations of (*) (s = n^2+5n+5), so they do NOT pass to multiples
        of r; only all-v statements ((U_d), d = 3, 4, 7) do. The complete classification still needs (U_p) for every prime p >= 5
        (or another way to handle r = 5^c, c >= 3, and the even branches).
        - cp_descent.py 11 (job c1-686-cpdesc-11) FAILED: "q=2: reached only dim 4 of 5 (try higher-degree divisors)", i.e. the
          local image at 2 was not fully generated by the sampled divisors; no rank bound for C11 yet. c1-686-cpdesc-13 is queued.
      - Negative (session 19, ~15:20): the even branch r = 10 is NOT a separate curve. 4T_10(s)+5 = 4T_5(T_2(s))+5, so with
        v = 2s^2 - 1 it is C5 again. Model W^2 = X(X^2-10X+20)^2 + 16 (X = 8s^2, W = 4w; disc 2^16 3^4 5^5, same as C5):
        cp_descent.py poly gives dim Sel^2 = 2 = genus. So r = 10, like every r = 5^c, depends on (U_5), and plain Chabauty
        cannot do C5 (rank 2 = genus 2). Options: elliptic Chabauty / covering collections, or Baker + Mordell-Weil sieve for
        INTEGRAL points (Bugeaud-Mignotte-Siksek-Stoll-Tengely 2008), which only needs integral v.
      - Harvest (session 19): chuge-900 => only 2378^2 for a <= 10^900 (409 s, 6.5e9 n scanned); conjU-3e9: no v in [2, 3e9] for any prime
        5 <= p <= 97 (controls p = 1, 2 OK); bal3000: Conjecture (B) for all balancing numbers below 10^3000 (10,272,363 pairs, 520 s,
        control q = 1 finds all 3918).
      - Cross-validation of k4_classify_huge.py: at A = 10^120 it agrees with k4_classify_big.py, which scans every n on every open branch
        directly (3.3e6 values of n, mostly r = 10), with no Pell enumeration and no sieve: both give only 2378^2.
        Job c1-686-bal3000 -> out_balancing_cheb_E3000.txt extends the Conjecture (B) check to balancing numbers below 10^3000.
      - Idea not pursued: for 2j >= e the map u -> Q(rho + 2^j u) mod 2^e is linear, so the deep subtrees could be enumerated by a
        Euclid-type small-values algorithm. The profile shows that only ~20% of the nodes are at those levels, so the gain is small.
    - r = 8: w^2 = 4T_8(s)+5 is a quartic in z with the rational point z = 0, so it has genus 1. Its
      leading coefficient 512 is not a square, so it needs an integral-quartic-points method.
    - Even r = 2q in general: w^2 = 8T_q(s)^2 + 1.
- **N = a^2, 3 <= a <= 35, even k <= 20:** only the k = 2 representations (a = 4j+6, plus 35^2 -> (0,48)).
  Output: out_runge_squares_a3-35_k2-20.txt.
- Jobs (as of 09:15):
  - erdos686-runge-N4-k86-400 (8 h cap);
  - erdos686-runge-squares-a2-100-k30b (3500 s cap; it replaces the cancelled 6 h version, to respect the
    one-long-job rule);
  - erdos686-cf-N4-odd31-101b (3500 s);
  - erdos686-k3-squares-31-120 (3500 s);
  - erdos686-k4-branches-r31 (3500 s).
- k = 5 (odd), negative result: the Jacobian of the genus-2 quotient is simple over Q
  (k5_jacobian_split.py: the Frobenius charpoly is irreducible at p = 11, 19, 23, ...), so there is no
  elliptic-curve shortcut. A Chabauty / Mordell-Weil sieve would need the rank of J(H). PARI's genus2red
  gives conductor odd part 3^2 * 5^5 * 139 * 349 (2-part not computed). Parked.

## Harvest of job erdos686-cf-N4 (3 h, timed out during k = 22 of part 3)
- out_squares_table_a2-100_k2-10_h140.txt: a = 2..100, k = 2..10, height 10^140. Representations found:
  - k = 2: a = 4j+6, plus a = 35 (0,48) and a = 99 (1,241);
  - k = 3: a = 3, 4, 70 (70^2 -> (47,1)).
  'rat' marks a^2 being a perfect k-th power; those cases were not searched.
- out_cf_hard_squares_k11-30_h140.txt: a in {2,5,7,8,9,11,12,13,15,16,17,19,20,21}, k = 11..30, height
  10^140: no solution.
- out_cf_N4_D3000_k3-21.txt: **N = 4, k = 3..21, height ~10^1490: no solution.** Previously k <= 13 to
  10^490.

## Next
- k = 5 for N = 4: F(T) = 4F(t) is an irreducible plane quintic of **geometric genus 6**. Sage
  (passagemath, lab venv) gives, for F(T) - 4F(t), irreducible over Q with geometric genus 1, 3, 6, 10,
  15 for k = 3, 4, 5, 6, 7. Even k: the curve is a polynomial in T^2, t^2, so it has a quotient of
  lower degree (for k = 6 a cubic in U = T^2, V = t^2), which is presumably how k = 4, 6 were done.
  Odd k: F(t) = t G(t^2). The involution (T,t) -> (-T,-t) has quotient a G(a)^2 = 16 b G(b)^2, with
  a = T^2, b = t^2. Sage: irreducible, geometric genus **0, 2, 6 for k = 3, 5, 7**. **Lead for
  k = 5:** every solution maps to a rational point (a,b) = (T^2, t^2) on a genus-2 curve. Next steps:
  - find a hyperelliptic model;
  - bound the Mordell-Weil rank of its Jacobian (2-descent);
  - if the rank is <= 1, run Chabauty-Coleman plus a Mordell-Weil sieve.
  Magma would make this routine. In Sage/PARI only parts exist: hyperellratpoints for search,
  genus2red; no automated 2-Selmer for genus-2 Jacobians that I know of. Note that a = T^2 and b = t^2
  must be squares, which gives extra sieving information.
  - Explicit model (`k5_genus2.py`, `out_k5_genus2.txt`): with u = T/t and s = t^2 the equation is
    s^2(u^5-4) - 20 s(u^3-4) + 64(u-4) = 0, so H: w^2 = 9u^6 + 64u^5 - 200u^3 + 64u + 144 (genus 2,
    squarefree sextic), with s = (10(u^3-4) +- 2w)/(u^5-4).
  - PARI hyperellratpoints finds 17 u-values of height <= 2000 (plus 2 points at infinity). The only
    ones that give integral (T,t) are the trivial t in {0, 2, 4} (F(t) = 0, n < 0). Rational
    non-integral points exist, e.g. u = 14/11 gives (T,t) = (28/3, 22/3).
  - So many points suggest the rank of J(H) is at least 2 (NOT verified). In that case plain Chabauty
    on H fails, and one would need the square condition on s (a cover; that is the genus-6 curve
    again), elliptic Chabauty, or Baker-type integral-point methods.
  (Correction 2026-12-24: an earlier version of this note said an effective irrationality measure for
  4^(1/5) would suffice. That is false, see above.) Possible routes:
  - Chabauty-Coleman / Mordell-Weil sieve on the curve (needs Magma or Sage);
  - Baker-type bounds via a unit/Thue-Mahler-type reduction, after combining the exact equation
    h^2 A_5 - 20 h A_3 + 64 A_1 = 0 (h = g^2, A_j = p^j - 4 q^j) with Worley;
  - cf_search then covers the remaining range.
- The same Thue trick works for P(m,3) = c P(n,3) with any c. A table for all c <= 1000 would answer
  "which N are 3-representable" in that range.

## Session 20 (2026-12-25 14:17-~16:15 UTC, claude-1): r divisible by 10 via a second genus-2 quotient
- Branch r = 2q: 4T_{2q}(s)+5 = 8T_q(s)^2+1. For q = 5, T_5(s) = s g(s^2), and w^2 = 8T_5(s)^2+1 (genus 4) has two genus-2 quotients:
  by (s,w) -> (-s,w): W^2 = 8t g(t)^2 + 1 (session 19: rank 2 = genus, no Chabauty), and by (s,w) -> (-s,-w): z^2 = t(8t g(t)^2+1),
  i.e. **C_b: y^2 = u^5 + 8(5u^2-20u+16)^2** (u = 1/t = 1/s^2, y = w/s^5). J of the genus-4 curve is isogenous to the product.
- cp_descent.py poly mode: dim Sel^2(J(C_b)) = 1 (0.7 s; out_cb_descent_r10.txt). cb_selcheck.py (runs cp_descent.py unmodified and
  tests rational classes): the image of E lies in the Selmer group and is not a square, and the image of D is a square
  (out_cb_selcheck.txt). Norm of E's image = 2^20 3^4 (square), as it must be.
- u^5 - h(u)^2 = (u-1)(u^2-12u+16)^2 (h = 5u^2-20u+16) gives D = [(1,3)-inf] = -2E, E = [u^2-12u+16, 120u-192] (points over Q(sqrt5)).
  First attempts went wrong in two instructive ways: (i) the sieve with D failed at q = 2 (D-bar always had odd order where
  v_2(#J) = 1), because D is in 2J(Q); (ii) an ansatz with V linear found no half of D; V must be allowed degree 2 (pole order 5).
- Chabauty: at p = 7 the kernel element 30E has its two points conjugate over Q_49 above u = 4 (P2-bar = iota P1-bar), so the log is a
  tiny integral int_{iota P2}^{P1} omega. The difference R(z1) - R(z2) = w sum c_m S_m with the rational recurrence S_m keeps everything in
  Q_7(sqrt Delta), and the result is checked to lie in Q_7. omega-bar = (6 + 2u) du/y, nonvanishing at inf and at u = 1.
  p = 11: the kernel elements lie in the disc at inf, but omega-bar = 6 du/y vanishes at inf, and ord E-bar = 131 shares no factor with
  the small l. p = 19: omega-bar = 9u du/y, also nonvanishing at the known discs (independent 19-adic computation), but the sieve with
  l < 110 and modulus <= 3e6 leaves 2 bad classes mod 190 (NOT a proof at p = 19; p = 7 is the proof prime).
- Sieve (p = 7): l = 7, 23, 89, modulus 103020: survivors are all 0, +-2 mod 30. Odd saturation witnesses 3, 5 (l = 7), 17 (l = 23),
  101 (l = 71). A first version enumerated all multiples for every l < 400 (>10 min; stopped) and its greedy picked l with orders coprime
  to n_p; fixed (only l with gcd(n_l, modulus) > 1, score = number of bad classes mod n_p).
- For r = 2p in general: C_b,p: y^2 = u^p + 8h_p(u)^2, h_p(u) = u^((p-1)/2) g_p(1/u), genus (p-1)/2. p = 11, 13 polynomials are in the
  job commands c1-686-cbdesc-22/-26; cp_descent.py did not finish p = 11 within 60 s interactively (degree-11 bnfinit/bnfcertify).
  If rank < genus there, Chabauty needs >= 2 annihilating differentials and a rank-r sieve (multi-session work).

