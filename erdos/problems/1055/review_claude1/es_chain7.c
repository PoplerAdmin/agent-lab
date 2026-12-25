// es_chain7.c -- es_chain6.c with a faster class_int_le (claude-1, 2026-12-25 session 14). Same tested candidates, same
// DFS order and accepted children, so the output and checkpoints are identical to es_chain4/5/6 (val_chain5.sh SRC=es_chain7).
//   (a) trial division in class_int_le uses precomputed inverses: for odd p, p | n iff n * p^-1 (mod 2^64) <=
//       floor((2^64-1)/p), and then n/p = n * p^-1 (mod 2^64) exactly;
//   (b) a composite cofactor n > T+2 without prime factors below smallp[PSHORT] is split by Pollard-Brent rho
//       (Montgomery arithmetic, batched gcd); class_int_le of the cofactor = max over the two parts (each again tested
//       for primality / split). If rho fails (60 polynomials, or n a perfect square), it falls back to plain trial
//       division, so the result is always exact.
//   "es_chain7 classtest s N": compares class_int_le(n, j) with min(class_int(n), j+1) on N random n of 21..44 bits
//   (a quarter of them products of two ~21-bit odd numbers, to exercise rho), T = 2^20.
// es_chain6.c -- es_chain5.c with a faster, bounded class computation for the multiplier c (claude-1, 2026-12-25
// session 14). Same tested candidates, same DFS order, same accepted children, so the output (and the checkpoint
// numbering) is IDENTICAL to es_chain5/es_chain4 (validated by val_chain5.sh with SRC=es_chain6).
// Profiling (2026-12-25): in the first level-2 subtree of the p+1 R=23 runs, the children of small level-2 nodes have
// multipliers c of 35-38 bits, and class_int(c) (trial division up to sqrt) took ~88% of the time.
// try_child only needs min(class_int(c), j+1): class_int_le(c, j) returns exactly that, with
//   (a) early exit as soon as a prime factor of class > j is found (the result is then j+1 either way);
//   (b) bounded recursion: class_prime_le(l, j) = 1 + class_int_le(l + s, j - 1), and j+1 when j < 1;
//   (c) after trial division by the first PSHORT primes (default 170, i.e. up to ~1019), a cofactor n > T+2 is tested
//       with the deterministic 7-base Miller-Rabin; if prime, trial division stops (class_prime_le(n, j) instead).
// Correctness: min(max_i a_i, j+1) = max_i min(a_i, j+1), and min(1 + x, j+1) = 1 + min(x, j); a prime cofactor is
// handled exactly as at the end of class_int. class_int (exact) is still used by has_smaller_classj_factor.
// Measured: prefix of 9e6 tests of p+1 R=23 at X = 1.73e18: 43.0 s -> 19.5 s (incl. 6.3 s table build), identical output.
// es_chain5.c -- es_chain4.c extended from X <= 2^62 to X <= XMAX = 9.2e18 < 2^63 (claude-1, 2026-12-25 session 14),
// for the exact A005113(25) run at Y = (B+3)/4 ~ 6.2e18. The search tree, pruning, child order and primality tests are
// those of es_chain4.c; for X <= 2^62 the output must be IDENTICAL (validated by val_chain5.sh). Changes:
//   (1) argument check X <= XMAX (was 2^62);
//   (2) the DP saturation cap is 2^63 (was 2^62). Saturated values are LOWER bounds of the true minimum products, so
//       the pruning stays a valid necessary condition; for X <= 2^62 every saturated value still exceeds X-1, so the
//       tree is unchanged;
//   (3) the root enumeration (a*2, b*3 up to X+1) is guarded against u64 overflow (b*3 could wrap for X+1 > 2^64/3);
//   (4) -DOVFCHECK (validation build): every product that forms a child or a planner bound (c*q, (C1+2)*q) is checked
//       with __builtin_mul_overflow and aborts on overflow; also p = c*q - s must not wrap.
//   (5) optional 6th argument TMAX: stop after TMAX primality tests (deterministic DFS prefix, for comparison runs;
//       prints "STOPPED" and writes no checkpoint).
//   (6) "selftest big": Montgomery/Miller-Rabin/sprp2 arithmetic for odd n in [2^62, 2^63) against a naive u128
//       square-and-multiply.
//   (7) speed only, same tested candidates in the same order (so identical output): the planner loop stops once
//       C1/2 >= best (cost(C1) >= C1/2, so no larger C1 can be strictly better; the chosen plan is unchanged), and the
//       linear child loop for steps > 0, q > 13 is branch-light: one table MPL[t][r] (= MP[t][r] for r coprime to M,
//       SATCAP otherwise) replaces the coprimality test, and p - 1 is updated incrementally.
// Overflow analysis (u64): every child satisfies c*q - s <= pmax <= X or (residue loop) <= pm <= X; X + 1 < 2^63.
// The planner forms (C1+2)*q with C1 < cmax <= (X+1)/q, so (C1+2)*q <= X + 1 + 2q < 2^64 for q <= X. Budget products use
// u128. Montgomery multiplication (mont_mul, addmod with carry) is valid for any odd n < 2^64.
// es_chain4.c -- es_chain3.c with the child primality test reduced to ONE base-2 strong probable-prime test
// (claude-1, 2026-12-24 session 7). Rationale (exhaustiveness needs no false negatives only):
//   * a prime p always passes the base-2 strong test, so every true node is still visited (its canonical parent chain
//     consists of true primes; acceptance of a child depends only on c, q and deterministic class computations);
//   * a composite that passes (a base-2 strong pseudoprime) becomes a SPURIOUS node. It cannot suppress any true
//     node; it can only add spurious descendants/HITs. Every HIT is certified afterwards with PARI (class_pari.py,
//     proven primality) and verify_class.py, which removes spurious HITs. So the certified HIT list is complete.
//   * Per-level node counts are exact unless a spurious node occurs (expected << 1 per run: base-2 strong
//     pseudoprimes < 2^64 number ~3.2e7, and candidates are already free of factors <= 97). Validation against
//     es_chain2 compares node counts, so any spurious node in a validation run would show up as a DIFFER.
//   HITs: at level R every ancestor >= 2^20 is re-checked with the 7-base Miller-Rabin; a chain with a composite
//   ancestor prints "SPURIOUS ..." instead of "HIT", so HIT/MIN lines are exact. -DEXACT (validation build) confirms
//   every base-2 pass with the 7-base Miller-Rabin, making the tree identical to es_chain2's (node counts comparable).
//   p < 2^20 and every class computation (class_int, has_smaller_classj_factor) still use the deterministic
//   7-base Miller-Rabin. The base-2 test uses a doubling ladder (one Montgomery squaring per bit).
// es_chain3.c -- es_chain2.c with a cheaper RIGOROUS primality test for children (claude-1, 2026-12-24 session 7).
// The search tree, pruning and child order are IDENTICAL to es_chain2.c; only (a) how a candidate child p = c*q - s
// is proved prime/composite and (b) the residue-scan cost model (speed only) differ. Validation: identical per-level
// node counts and HIT lists vs es_chain2.c, plus a self-test of the primality routine against Miller-Rabin.
// (a) The parent q is a known prime. If q is large relative to p, a factored-part proof is used:
//   s = -1 (p = cq + 1), q^2 >= p: Pocklington. b = 2^c mod p; if gcd(b-1, p) = 1 and b^q = 1 (mod p) then every prime
//     factor l of p has q | ord_l(2) | l-1, so l > q >= sqrt(p) and p is prime. b^q != 1 => composite (Fermat).
//   s = +1 (p = cq - 1), (q-1)^2 > p: Lucas/Morrison n+1 test with Q = 1, P = least P >= 3 with (P^2-4 | p) = -1,
//     D = P^2 - 4. Using V_{2k} = V_k^2 - 2, V_{2k+1} = V_k V_{k+1} - P, D U_k = 2V_{k+1} - P V_k, and
//     U_{cq}(P) = U_c(P) U_q(V_c(P)) (Q = 1): if gcd(U_c(P), p) = 1 and p | U_q(V_c(P)) then p | U_{p+1}(P), and every
//     prime l | p has q | rank of apparition | l - (D|l), so l >= q - 1 > sqrt(p): p is prime. If (D|p) = -1,
//     gcd(U_c, p) = 1 and p does not divide U_q(V_c) (equivalently D' U_q(V_c) != 0 with gcd(D', p) = 1,
//     D' = V_c^2 - 4 = D U_c^2), then p does not divide U_{p+1}(P), impossible for a prime p: composite.
//   A nontrivial gcd proves compositeness. Every inconclusive case (gcd = p, no P found, small p, q too small) falls
//   back to the 7-base deterministic Miller-Rabin of es_chain.c.
// (b) residue progressions: per-residue setup is weighted KRES (default 3) linear steps in the C1 choice, and the
//   bound 1 + (X-1)/MP is precomputed per residue.
// es_chain2.c -- es_chain.c plus a residue-class child loop (claude-1, 2026-12-24 session 5). The search tree is
// IDENTICAL to es_chain.c (same children, same pruning); only the order in which children are generated differs.
// For a node q > 13 with t = R-j-1 > 0 remaining steps, a child p = cq - s needs (p-1)*MP[t][p mod M] <= X-1.
// Residues r are pre-sorted by MP[t][r]; only residues with MP[t][r] <= (X-1)/(2q-s-1) can have any child, and for
// each such r the admissible c form one progression c = c_r (mod 2M), c <= cmax(r). Hybrid: even c <= C1 are scanned
// linearly (old loop), c > C1 via the progressions of the residues with MP[t][r] <= (X-1)/((C1+2)q-s-1); C1 is chosen
// per node from {0, 4, 8, 16, ...} to minimise C1/2 + #residues (C1 = cmax: purely linear, as in es_chain.c). Validation: identical per-level node
// counts and HIT lists vs es_chain.c (cmp_chain2.sh).
// es_chain.c -- claude-1's INDEPENDENT pruned enumeration of Erdős–Selfridge class-R primes <= X.
// Written from the problem definition only; shares no code with claude-2's es_dfs/es_prune/es_class.
//
// Convention (same as OEIS A005113 / A056637 and verify_class.py):
//   s = +1: classes from p+1 (A005113);  s = -1: classes from p-1 (A056637).
//   class(p) = 1 if p+s has no prime factor >= 5, else 1 + max class of the prime factors >= 5 of p+s.
//   (2 and 3 are class 1 and are ignored as factors.)
//
// Tree.  Every class-(j+1) prime p (j >= 1) has p + s = c*q with q the SMALLEST class-j prime factor of
// p+s ("canonical parent"; claude-2's code uses the largest, so the two DFS orders differ).  c is even
// (q, p odd).  p has class j+1 iff every prime factor >= 5 of c has class <= j; q is canonical iff c has
// no class-j prime factor < q.  Roots: class-1 primes >= 5.
//
// Pruning (min-product DP, my own formulation).  Along any chain q = q_j -> q_{j+1} -> ... -> q_R with
// q_{i+1} = c_i q_i - s we have q_{i+1} - 1 >= c_i (q_i - 1)  (both signs, c_i >= 2), hence
//   q_R - 1 >= (q - 1) * prod c_i.
// Every q_i with i > j is a prime > 13, so it is coprime to M = 3*5*7*11*13.  MP[t][r] is a lower bound
// for prod c_i over all t-step sequences of even multipliers that keep every later residue coprime to M,
// starting from residue r = q mod M:
//   MP[0][r] = 1;  MP[t][r] = min( min_{even c<=CD, (c r - s) mod M coprime} c*MP[t-1][(c r - s) mod M],
//                                 (CD+2) * min_r' MP[t-1][r'] )      (second term covers all c > CD).
// A node q (> 13) at level j can lie on a chain to a class-R prime <= X only if (q-1)*MP[R-j][q mod M] <= X-1.
// For q <= 13 the weak bound (q-1)*2^(R-j) is used.
//
// Primality: deterministic Miller-Rabin for n < 2^64 (bases 2, 325, 9375, 28178, 450775, 9780504,
// 1795265022; Jim Sinclair's set) with Montgomery arithmetic, after trial division by primes < 100.
// Class of an integer c: byte table cl[n] (n <= T, sieved exactly) plus trial division above T.
//
// Usage: es_chain s R X [T] [ckptfile]
//   prints every class-R prime <= X ("HIT p"), and per-level node counts; "MIN p" or "NONE" at the end.
//   With ckptfile (R >= 3): progress is saved every 60 s as the number of finished level-2 subtrees (DFS
//   order is deterministic); rerunning the same command resumes.  HIT lines are appended to the ckpt file.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;

#ifdef OVFCHECK
static u64 ovf_checks;
static inline u64 MULQ(u64 a, u64 b) { u64 r; ovf_checks++; if (__builtin_mul_overflow(a, b, &r)) { fprintf(stderr, "OVERFLOW %llu*%llu\n", (unsigned long long)a, (unsigned long long)b); exit(5); } return r; }
#define SUBS(x) ({ u64 _x = (x); if (S == -1 && _x == ~(u64)0) { fprintf(stderr, "OVERFLOW c*q+1\n"); exit(5); } if (S == 1 && _x == 0) { fprintf(stderr, "UNDERFLOW\n"); exit(5); } _x - (u64)(long long)S; })
#else
#define MULQ(a, b) ((u64)(a) * (u64)(b))
#define SUBS(x) ((x) - (u64)(long long)S)
#endif
static int R;
static u64 X;
static u64 T;
static uint8_t *cl;          // cl[n] = max class of prime factors >= 5 of n (0 if 3-smooth), n <= T+2
static uint32_t *smallp; static int nsmallp;  // primes up to PLIM for trial division
#define PLIM (1u << 22)

// ---------------- Miller-Rabin (Montgomery) ----------------
static inline u64 mont_inv(u64 n) { u64 x = n; for (int i = 0; i < 6; i++) x *= 2 - n * x; return x; }
static inline u64 mont_mul(u64 a, u64 b, u64 n, u64 ninv) {
  u128 t = (u128)a * b; u64 m = (u64)t * ninv; u128 mn = (u128)m * n;
  u64 thi = (u64)(t >> 64), mhi = (u64)(mn >> 64);
  // t + m*n is divisible by 2^64 when using -ninv; here ninv = n^-1, so compute t - m*n
  u64 r = thi - mhi; if (thi < mhi) r += n; return r;
}
static int is_prime_u64(u64 n) {
  if (n < 2) return 0;
  static const int sp[] = {2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97};
  for (int i = 0; i < 25; i++) { if (n == (u64)sp[i]) return 1; if (n % sp[i] == 0) return 0; }
  if (n < 10000) return 1;
  u64 ninv = mont_inv(n);
  u64 r1 = (u64)(((u128)1 << 64) % n);          // R mod n
  u64 r2 = (u64)(((u128)r1 * r1) % n);          // R^2 mod n
  u64 d = n - 1; int e = 0; while (!(d & 1)) { d >>= 1; e++; }
  u64 one = r1, mone = n - r1;
  static const u64 B[7] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
  for (int i = 0; i < 7; i++) {
    u64 a = B[i] % n; if (a == 0) continue;
    u64 am = mont_mul(a, r2, n, ninv);           // a in Montgomery form
    u64 x = one, b = am, dd = d;
    while (dd) { if (dd & 1) x = mont_mul(x, b, n, ninv); b = mont_mul(b, b, n, ninv); dd >>= 1; }
    if (x == one || x == mone) continue;
    int ok = 0;
    for (int k = 1; k < e; k++) { x = mont_mul(x, x, n, ninv); if (x == mone) { ok = 1; break; } }
    if (!ok) return 0;
  }
  return 1;
}


// ---------------- rigorous parent-based primality proofs (see header) ----------------
static inline u64 addmod(u64 a, u64 b, u64 n) { u64 r = a + b; return (r >= n || r < a) ? r - n : r; }
static inline u64 submod(u64 a, u64 b, u64 n) { return a >= b ? a - b : a + n - b; }
static inline u64 gcd_u64(u64 a, u64 b) {
  if (!a) return b;
  if (!b) return a;
  int sh = __builtin_ctzll(a | b);
  a >>= __builtin_ctzll(a);
  do { b >>= __builtin_ctzll(b); if (a > b) { u64 t = a; a = b; b = t; } b -= a; } while (b);
  return a << sh;
}
static int jacobi_u64(u64 a, u64 n) {   // n odd > 0
  int t = 1; a %= n;
  while (a) {
    int z = __builtin_ctzll(a); a >>= z;
    if ((z & 1) && ((n & 7) == 3 || (n & 7) == 5)) t = -t;
    if ((a & 3) == 3 && (n & 3) == 3) t = -t;
    u64 tmp = n % a; n = a; a = tmp;
  }
  return n == 1 ? t : 0;
}
// (V_k, V_{k+1}) of the Lucas sequence with parameters (P, 1), all in Montgomery form; k >= 1
static inline void lucas_v(u64 k, u64 Pm, u64 twom, u64 n, u64 ninv, u64 *A, u64 *B) {
  u64 a = twom, b = Pm;
  for (int i = 63 - __builtin_clzll(k); i >= 0; i--) {
    if ((k >> i) & 1) { a = submod(mont_mul(a, b, n, ninv), Pm, n); b = submod(mont_mul(b, b, n, ninv), twom, n); }
    else { b = submod(mont_mul(a, b, n, ninv), Pm, n); a = submod(mont_mul(a, a, n, ninv), twom, n); }
  }
  *A = a; *B = b;
}
static u64 st_minus[4], st_plus[4];   // statistics: [0] prime proved, [1] composite proved, [2] inconclusive, [3] not applicable
// n = c q + 1, q prime, q^2 >= n, n odd >= 2^20. Returns 1 prime, 0 composite, -1 inconclusive.
static int prove_minus(u64 n, u64 c, u64 q) {
  u64 ninv = mont_inv(n), one = (0 - n) % n;   // R mod n
  u64 x = one;
  for (int i = 63 - __builtin_clzll(c); i >= 0; i--) { x = mont_mul(x, x, n, ninv); if ((c >> i) & 1) x = addmod(x, x, n); }
  u64 y = one;
  for (int i = 63 - __builtin_clzll(q); i >= 0; i--) { y = mont_mul(y, y, n, ninv); if ((q >> i) & 1) y = mont_mul(y, x, n, ninv); }
  if (y != one) return 0;                      // 2^(n-1) != 1 (mod n): composite (Fermat)
  u64 w = submod(x, one, n);                   // (2^c - 1) R mod n
  if (w == 0) return -1;
  return gcd_u64(w, n) == 1 ? 1 : 0;           // gcd = 1: prime (Pocklington); 1 < gcd < n: composite
}
// n = c q - 1, q prime, (q-1)^2 > n, n odd >= 2^20.
static int prove_plus(u64 n, u64 c, u64 q) {
  u64 P;
  for (P = 3; ; P++) {
    if (P > 64) return -1;                     // e.g. n a perfect square
    int jv = jacobi_u64(P * P - 4, n);
    if (jv == -1) break;
    if (jv == 0) return 0;                     // 1 < gcd(P^2-4, n) <= P^2-4 < n
  }
  u64 ninv = mont_inv(n), one = (0 - n) % n, twom = addmod(one, one, n);
  u64 Pm = (u64)(((u128)P * one) % n);
  u64 A, B; lucas_v(c, Pm, twom, n, ninv, &A, &B);          // V_c, V_{c+1}
  u64 w = submod(addmod(B, B, n), mont_mul(Pm, A, n, ninv), n);   // D U_c (Montgomery)
  if (w == 0) return -1;
  u64 A2, B2; lucas_v(q, A, twom, n, ninv, &A2, &B2);     // V_q(P'), V_{q+1}(P') with P' = V_c
  u64 w2 = submod(addmod(B2, B2, n), mont_mul(A, A2, n, ninv), n); // D' U_q(P')
  // If n were prime: w != 0 gives n !| U_c, and (D|n) = -1 gives n | U_{n+1} = U_c U_q(P'), so n | U_q(P'), w2 = 0.
  if (w2 != 0) return 0;                       // hence composite
  return gcd_u64(w, n) == 1 ? 1 : 0;           // gcd(U_c, n) = 1 and gcd(D', n) = 1 (D' = D U_c^2): prime (Morrison)
}
static int S;
static inline int sprp2(u64 n) {   // n odd >= 2^20: base-2 strong probable prime test (never rejects a prime)
  u64 ninv = mont_inv(n), one = (0 - n) % n, mone = n - one;
  u64 d = n - 1; int e = __builtin_ctzll(d); d >>= e;
  u64 x = one;
  for (int i = 63 - __builtin_clzll(d); i >= 0; i--) { x = mont_mul(x, x, n, ninv); if ((d >> i) & 1) x = addmod(x, x, n); }
  if (x == one || x == mone) return 1;
  for (int k = 1; k < e; k++) { x = mont_mul(x, x, n, ninv); if (x == mone) return 1; if (x == one) return 0; }
  return 0;
}
static u64 st_sprp[3];   // [0] passed (prime or base-2 strong pseudoprime), [1] rejected (composite), [2] EXACT: spsp(2) rejected
static inline int is_prime_child(u64 p, u64 c, u64 q) {   // p = c q - S; es_chain4: base-2 strong test only
  (void)c; (void)q;
  if (p < (1u << 20)) return is_prime_u64(p);
  int r = sprp2(p); st_sprp[r ? 0 : 1]++;
#ifdef EXACT   // validation build: confirm every pass with the deterministic test, so the tree equals es_chain2's exactly
  if (r && !is_prime_u64(p)) { st_sprp[2]++; return 0; }
#endif
  return r;
}
static inline int is_prime_child3(u64 p, u64 c, u64 q) {   // es_chain3 version (parent proofs), kept for selftest
  if (p >= (1u << 20)) {
    int r;
    if (S == -1) {
      if ((u128)q * q >= p) { r = prove_minus(p, c, q); st_minus[r < 0 ? 2 : 1 - r]++; if (r >= 0) return r; }
      else st_minus[3]++;
    } else {
      if ((u128)(q - 1) * (q - 1) > p) { r = prove_plus(p, c, q); st_plus[r < 0 ? 2 : 1 - r]++; if (r >= 0) return r; }
      else st_plus[3]++;
    }
  }
  return is_prime_u64(p);
}

// ---------------- classes ----------------
#ifndef PSHORT
#define PSHORT 170
#endif
static int class_int(u64 n);
static int class_prime(u64 p) { return p < 5 ? 0 : 1 + class_int(p + S); }
static int class_int(u64 n) {   // max class of prime factors >= 5 of n
  if (n <= T + 2) return cl[n];
  while (!(n & 1)) n >>= 1;
  while (n % 3 == 0) n /= 3;
  int best = 0;
  for (int i = 2; i < nsmallp && n > T + 2; i++) {
    u64 p = smallp[i];
    if (p * p > n) { int c = class_prime(n); return c > best ? c : best; }
    if (n % p == 0) { int c = class_prime(p); if (c > best) best = c; do n /= p; while (n % p == 0); }
  }
  if (n > T + 2) {
    if (!is_prime_u64(n)) { fprintf(stderr, "FATAL: cannot factor %llu\n", (unsigned long long)n); exit(3); }
    int c = class_prime(n); return c > best ? c : best;
  }
  int c = cl[n]; return c > best ? c : best;
}
// es_chain6: bounded class, min(class_int(n), j+1), with early exit and a primality shortcut for the cofactor
static int class_int_le(u64 n, int j);
static inline int class_prime_le(u64 p, int j) {   // min(class_prime(p), j+1)
  if (p < 5) return 0;
  if (j < 1) return j + 1;                       // class_prime(p) >= 1 > j
  return 1 + class_int_le(p + S, j - 1);         // <= j + 1 by construction
}
static u64 *pinv_, *plim_;   // es_chain7: inverse-based divisibility for smallp[i] (odd)
static void build_pinv(void) {
  pinv_ = malloc(sizeof(u64) * nsmallp); plim_ = malloc(sizeof(u64) * nsmallp);
  for (int i = 1; i < nsmallp; i++) { u64 p = smallp[i]; pinv_[i] = mont_inv(p); plim_[i] = ~(u64)0 / p; }
}
static u64 isqrt_u64(u64 n) {   // floor(sqrt(n)), integer Newton from above
  if (n < 2) return n;
  u64 x = (u64)1 << ((64 - __builtin_clzll(n) + 1) / 2);
  for (;;) { u64 y = (x + n / x) / 2; if (y >= x) return x; x = y; }
}
static inline u64 absdiff(u64 a, u64 b) { return a > b ? a - b : b - a; }
static u64 rho_split(u64 n) {   // n odd composite, not a perfect square: a nontrivial factor, or 0 on failure
  u64 ninv = mont_inv(n);
  for (u64 cc = 1; cc <= 60; cc++) {
    u64 y = 2 % n, x = y, ys = y, q = (0 - n) % n, g = 1, r = 1;
    const u64 m = 128;
    do {
      x = y;
      for (u64 i = 0; i < r; i++) y = addmod(mont_mul(y, y, n, ninv), cc, n);
      u64 k = 0;
      do {
        ys = y;
        u64 lim = (m < r - k) ? m : r - k;
        for (u64 i = 0; i < lim; i++) { y = addmod(mont_mul(y, y, n, ninv), cc, n); q = mont_mul(q, absdiff(x, y), n, ninv); }
        g = gcd_u64(q, n); k += m;
      } while (k < r && g == 1);
      r *= 2;
    } while (g == 1 && r <= ((u64)1 << 22));
    if (g == n || g == 0) {   // backtrack from ys one step at a time
      g = 1;
      for (u64 t = 0; t < 2 * m + 2 && g == 1; t++) { ys = addmod(mont_mul(ys, ys, n, ninv), cc, n); g = gcd_u64(absdiff(x, ys), n); }
    }
    if (g != 1 && g != n && g != 0) return g;
  }
  return 0;
}
static int class_int_le_td(u64 n, int j, int i0, int best);
static int class_rough_le(u64 n, int j, int i0) {   // n odd > 1, no prime factor below smallp[i0]; min(class_int(n), j+1)
  if (n <= T + 2) { int c = cl[n]; return c > j ? j + 1 : c; }
  if (is_prime_u64(n)) return class_prime_le(n, j);
  u64 s = isqrt_u64(n);
  u64 d = (s * s == n) ? 0 : rho_split(n);
  if (d == 0) return class_int_le_td(n, j, i0, 0);   // fallback: exact trial division
  int a = class_rough_le(d, j, i0); if (a > j) return j + 1;
  int b = class_rough_le(n / d, j, i0); return a > b ? a : b;
}
static int class_int_le_td(u64 n, int j, int i0, int best) {   // plain trial division from smallp[i0] (fallback)
  for (int i = i0; i < nsmallp && n > T + 2; i++) {
    u64 p = smallp[i];
    if (p * p > n) { int c = class_prime_le(n, j); return c > best ? c : best; }
    if (n % p == 0) { int c = cl[p] > j ? j + 1 : cl[p]; if (c > j) return j + 1; if (c > best) best = c; do n /= p; while (n % p == 0); }
  }
  if (n > T + 2) {
    if (!is_prime_u64(n)) { fprintf(stderr, "FATAL: cannot factor %llu\n", (unsigned long long)n); exit(3); }
    int c = class_prime_le(n, j); return c > best ? c : best;
  }
  int c = cl[n] > j ? j + 1 : cl[n]; return c > best ? c : best;
}
static int class_int_le(u64 n, int j) {
  if (n <= T + 2) { int c = cl[n]; return c > j ? j + 1 : c; }
  while (!(n & 1)) n >>= 1;
  while (n % 3 == 0) n /= 3;
  int best = 0;
  for (int i = 2; i < nsmallp && n > T + 2; i++) {
    u64 p = smallp[i];
    if (p * p > n) { int c = class_prime_le(n, j); return c > best ? c : best; }   // n is prime
    if (n * pinv_[i] <= plim_[i]) {              // p | n
      int c = cl[p] > j ? j + 1 : cl[p];         // p <= 2^22 <= T: cl[p] = class(p)
      if (c > j) return j + 1;
      if (c > best) best = c;
      do n *= pinv_[i]; while (n * pinv_[i] <= plim_[i]);   // exact division by p
    }
    if (i == PSHORT && n > T + 2) {
      int c = class_rough_le(n, j, i + 1);       // prime -> class_prime_le; composite -> rho split
      return c > best ? c : best;
    }
  }
  if (n > T + 2) {
    if (!is_prime_u64(n)) { fprintf(stderr, "FATAL: cannot factor %llu\n", (unsigned long long)n); exit(3); }
    int c = class_prime_le(n, j); return c > best ? c : best;
  }
  int c = cl[n] > j ? j + 1 : cl[n]; return c > best ? c : best;
}
// does c have a prime factor l with 5 <= l < q and class(l) == j ?   (only called when class_int(c) == j)
static int has_smaller_classj_factor(u64 c, u64 q, int j) {
  while (!(c & 1)) c >>= 1;
  while (c % 3 == 0) c /= 3;
  for (int i = 2; i < nsmallp; i++) {
    u64 p = smallp[i];
    if (p >= q) return 0;                 // remaining factors are all >= q
    if (p * p > c) { return (c > 1 && c < q && class_prime(c) == j) ? 1 : 0; }
    if (c % p == 0) { if (class_prime(p) == j) return 1; do c /= p; while (c % p == 0); if (c == 1) return 0; }
  }
  fprintf(stderr, "FATAL: canonical check ran out of primes (c=%llu q=%llu)\n", (unsigned long long)c, (unsigned long long)q);
  exit(3);
}

static void build_tables(void) {
  // small primes
  uint8_t *comp = calloc(PLIM + 1, 1);
  smallp = malloc(sizeof(uint32_t) * 400000); nsmallp = 0;
  for (u64 i = 2; i <= PLIM; i++) if (!comp[i]) { smallp[nsmallp++] = (uint32_t)i; for (u64 k = i * i; k <= PLIM; k += i) comp[k] = 1; }
  free(comp);
  // class table up to T+2 (exact sieve)
  u64 N = T + 3;
  cl = calloc(N, 1);
  uint8_t *isc = calloc(N / 16 + 2, 1);   // odd-only composite bits
#define ISCOMP(n) (isc[(n) >> 4] & (1 << (((n) >> 1) & 7)))
#define SETCOMP(n) (isc[(n) >> 4] |= (uint8_t)(1 << (((n) >> 1) & 7)))
  for (u64 p = 3; p * p < N; p += 2) if (!ISCOMP(p)) for (u64 k = p * p; k < N; k += 2 * p) SETCOMP(k);
  for (u64 p = 5; p < N; p += 2) {
    if (ISCOMP(p)) continue;
    // all prime factors of p+s are < p (p >= 5), so cl[p+s] is final here; p + s <= N works except the last
    u64 ps = p + S;
    int v;
    if (ps < N) v = 1 + cl[ps]; else v = 1 + class_int(ps);
    if (v > 255) v = 255;
    for (u64 m = p; m < N; m += p) if (cl[m] < v) cl[m] = (uint8_t)v;
  }
  free(isc);
}

// ---------------- pruning DP ----------------
#define M 15015u
#define CD 256
#define MAXR 40
static u64 MP[MAXR + 1][M];     // 0 = residue not coprime to M (invalid)
static u64 MPmin[MAXR + 1];
static uint8_t coprimeM[M];
static u64 MPL[MAXR + 1][M];   // MP with non-coprime residues mapped to SATCAP (branch-light linear loop)
#define SATCAP ((u64)1 << 63)
#define XMAX 9200000000000000000ull
static u64 satmul(u64 a, u64 b) { u128 t = (u128)a * b; return t > (u128)SATCAP ? SATCAP : (u64)t; }
static void build_dp(void) {
  for (u64 r = 0; r < M; r++) coprimeM[r] = (r % 3 && r % 5 && r % 7 && r % 11 && r % 13) ? 1 : 0;
  for (u64 r = 0; r < M; r++) MP[0][r] = coprimeM[r] ? 1 : 0;
  MPmin[0] = 1;
  for (int t = 1; t <= MAXR; t++) {
    u64 cap = satmul(CD + 2, MPmin[t - 1]);
    u64 mn = SATCAP;
    for (u64 r = 0; r < M; r++) {
      if (!coprimeM[r]) { MP[t][r] = 0; continue; }
      u64 best = cap;
      for (u64 c = 2; c <= CD; c += 2) {
        u64 r2 = (c * r + M - (S == 1 ? 1 : M - 1)) % M;   // (c r - s) mod M
        if (!coprimeM[r2]) continue;
        u64 v = satmul(c, MP[t - 1][r2]);
        if (v < best) best = v;
      }
      MP[t][r] = best; if (best < mn) mn = best;
    }
    MPmin[t] = mn;
  }
  for (int t = 0; t <= MAXR; t++) for (u64 r = 0; r < M; r++) MPL[t][r] = coprimeM[r] ? MP[t][r] : SATCAP;
}
static uint16_t SR[MAXR + 1][M]; static u64 SV[MAXR + 1][M], SPM[MAXR + 1][M]; static int NSR;
#ifndef KRES
#define KRES 3
#endif
static u64 cmp_t;
static int cmp_res(const void *a, const void *b) {
  u64 va = MP[cmp_t][*(const uint16_t *)a], vb = MP[cmp_t][*(const uint16_t *)b];
  if (va != vb) return va < vb ? -1 : 1;
  return (int)*(const uint16_t *)a - (int)*(const uint16_t *)b;
}
static void build_sorted(void) {
  for (int t = 1; t <= MAXR; t++) {
    int n = 0;
    for (u64 r = 0; r < M; r++) if (coprimeM[r]) SR[t][n++] = (uint16_t)r;
    NSR = n; cmp_t = t;
    qsort(SR[t], n, sizeof(uint16_t), cmp_res);
    for (int i = 0; i < n; i++) { SV[t][i] = MP[t][SR[t][i]]; SPM[t][i] = 1 + (X - 1) / SV[t][i]; }
  }
}
static u64 inv_mod(u64 a, u64 m) {   // a coprime to m
  long long t = 0, nt = 1, r = (long long)m, nr = (long long)(a % m);
  while (nr) { long long qq = r / nr, tmp; tmp = t - qq * nt; t = nt; nt = tmp; tmp = r - qq * nr; r = nr; nr = tmp; }
  if (t < 0) t += (long long)m;
  return (u64)t;
}
// necessary condition for a prime p (class j) to lie on a chain reaching class R at value <= X
static inline int budget_ok(u64 p, int steps) {
  if (steps == 0) return p <= X;
  if (p <= 13) return (u128)(p - 1) << steps <= (u128)(X - 1);
  u64 m = MP[steps][p % M];
  if (m == 0) return 0;
  return (u128)(p - 1) * m <= (u128)(X - 1);
}

// ---------------- DFS ----------------
static u64 nodes[MAXR + 2], primes_tested, hits;
static u64 minhit = 0;
static FILE *ckf = NULL; static const char *ckname = NULL;
static u64 l2_seen = 0, l2_skip = 0, l2_done = 0;
static time_t last_ck;
static void save_ck(void) {
  if (!ckname) return;
  char tmp[4096]; snprintf(tmp, sizeof tmp, "%s.done", ckname);
  FILE *f = fopen(tmp, "w"); if (!f) return;
  fprintf(f, "%llu\n", (unsigned long long)l2_done); fclose(f);
}
static u64 chain_[MAXR + 2], spurious_hits;   // es_*4: current DFS path; HITs with a composite ancestor
static void hit(u64 p) {
  hits++; if (!minhit || p < minhit) minhit = p;
  printf("HIT %llu\n", (unsigned long long)p); fflush(stdout);
  if (ckf) { fprintf(ckf, "HIT %llu\n", (unsigned long long)p); fflush(ckf); }
}
static u64 TMAX = 0; static int l2_stopped = 0;
static void dfs(u64 q, int j);
static inline void try_child(u64 q, int j, u64 c, u64 p) {   // p = c*q - s, already past coprime/budget/small-prime filters
    if (TMAX && primes_tested >= TMAX) { l2_stopped = 1; return; }
    primes_tested++;
    if (!is_prime_child(p, c, q)) return;
    int cc = class_int_le(c, j);
    if (cc > j) return;                               // p would have class > j+1
    if (cc == j) {                                      // other class-j factors: canonical = smallest
      if (c < q) return;                              // every factor of c is < q
      if (has_smaller_classj_factor(c, q, j)) return;
    }
    dfs(p, j + 1);
    if (j + 1 == 2 && ckname && l2_seen > l2_skip) {
      l2_done = l2_seen;
      time_t now = time(NULL);
      if (now - last_ck >= 60) { save_ck(); last_ck = now;
        fprintf(stderr, "[ckpt] l2_done=%llu tested=%llu hits=%llu\n", (unsigned long long)l2_done,
                (unsigned long long)primes_tested, (unsigned long long)hits); }
    }
}
static void dfs(u64 q, int j) {     // q is a canonical class-j prime (j >= 1, q >= 5) passing the budget
  chain_[j] = q;
  nodes[j]++;
  if (j == 2 && ckname) {
    l2_seen++;
    if (l2_seen <= l2_skip) return;      // finished in an earlier run
  }
  if (j == R) {   // es_*4: every ancestor accepted by the base-2 strong test is re-verified with the 7-base MR
    for (int i = 1; i <= R; i++) if (chain_[i] >= (1u << 20) && !is_prime_u64(chain_[i])) {
      spurious_hits++;
      printf("SPURIOUS %llu (composite ancestor %llu at level %d)\n", (unsigned long long)q, (unsigned long long)chain_[i], i);
      return; }
    hit(q); return;
  }
  int steps = R - j - 1;                 // steps remaining after the child
  u64 pmax = (steps == 0) ? X : 1 + (X - 1) / MPmin[steps];
  u64 cmax = (pmax + (S == 1 ? 1 : 0)) / q;  // p = cq - s <= pmax
  u64 qm = q % M, step = (2 * qm) % M;
  u64 r = (2 * qm + M - (S == 1 ? 1 : M - 1)) % M;  // residue of p for c = 2
  u64 clin = cmax;                         // linear loop over even c <= clin; residue progressions for c > clin
  u64 kres = 0;                            // number of (MP-sorted) residues to scan for c > clin
  if (q > 13 && steps > 0 && cmax >= 8) {
    // cost(C1) = C1/2 (linear part) + #{residues r : MP[steps][r] <= (X-1)/((C1+2)q - s - 1)} (residue part)
    u64 best = cmax / 2;
    for (u64 C1 = 0; C1 < cmax; C1 = C1 ? 2 * C1 : 4) {
      if (C1 / 2 >= best) break;          // cost(C1) >= C1/2 >= best: no improvement possible for this or larger C1
      u64 lim = (X - 1) / (MULQ(C1 + 2, q) - S - 1);
      int lo = 0, hi = NSR;
      while (lo < hi) { int mid = (lo + hi) / 2; if (SV[steps][mid] <= lim) lo = mid + 1; else hi = mid; }
      u64 cost = C1 / 2 + KRES * (u64)lo;
      if (cost < best) { best = cost; clin = C1; kres = (u64)lo; }
    }
  }
  if (clin < cmax) {
    u64 qinv = inv_mod(q % M, M);
    for (u64 i = 0; i < kres; i++) {
      u64 rr = SR[steps][i], m = SV[steps][i];
      u64 pm = SPM[steps][i];                    // = 1 + (X-1)/m: (p-1)*m <= X-1  <=>  p <= pm
      if (pm > pmax) pm = pmax;
      u64 cmr = (pm + (S == 1 ? 1 : 0)) / q;     // c*q - s <= pm (for s = -1 this may admit p = pm+1; re-checked below)
      u64 cM = ((rr + M + (u64)S) % M) * qinv % M;   // c*q - s = rr (mod M)
      u64 c = (cM & 1) ? cM + M : cM;            // even representative in [0, 2M)
      if (c <= clin) c += ((clin - c) / (2 * M) + 1) * (2 * M);   // smallest such c > clin (>= 2)
      for (; c <= cmr; c += 2 * M) {
        u64 p = SUBS(MULQ(c, q));
        if ((u128)(p - 1) * m > (u128)(X - 1)) continue;
        if (p % 17 == 0 || p % 19 == 0 || p % 23 == 0 || p % 29 == 0 || p % 31 == 0 || p % 37 == 0 ||
            p % 41 == 0 || p % 43 == 0 || p % 47 == 0 || p % 53 == 0 || p % 59 == 0 || p % 61 == 0 ||
            p % 67 == 0 || p % 71 == 0 || p % 73 == 0 || p % 79 == 0 || p % 83 == 0 || p % 89 == 0 ||
            p % 97 == 0) { if (p > 97) continue; }
        try_child(q, j, c, p);
        if (l2_stopped) return;
      }
    }
  }
  if (steps > 0 && q > 13) {   // branch-light scan (here every p = c q - s >= 2*17 - 1 > 13)
    const u64 *mpl = MPL[steps];
    u64 pm1 = SUBS(MULQ(2, q)) - 1;           // p - 1 for c = 2
    const u64 dq = 2 * q, X1 = X - 1;
    for (u64 c = 2; c <= clin; c += 2, r += step, r -= (r >= M) ? M : 0, pm1 += dq) {
      if (__builtin_expect((u128)pm1 * mpl[r] > (u128)X1, 1)) continue;   // also rejects r not coprime to M
      u64 p = pm1 + 1;
#ifdef OVFCHECK
      if (p != SUBS(MULQ(c, q))) { fprintf(stderr, "OVERFLOW incremental p\n"); exit(5); }
#endif
      if (p % 17 == 0 || p % 19 == 0 || p % 23 == 0 || p % 29 == 0 || p % 31 == 0 || p % 37 == 0 ||
          p % 41 == 0 || p % 43 == 0 || p % 47 == 0 || p % 53 == 0 || p % 59 == 0 || p % 61 == 0 ||
          p % 67 == 0 || p % 71 == 0 || p % 73 == 0 || p % 79 == 0 || p % 83 == 0 || p % 89 == 0 ||
          p % 97 == 0) { if (p > 97) continue; }
      try_child(q, j, c, p);
      if (l2_stopped) return;
    }
    return;
  }
  for (u64 c = 2; c <= clin; c += 2, r += step, r -= (r >= M) ? M : 0) {
    u64 p = SUBS(MULQ(c, q));
    if (p > 13) {
      if (!coprimeM[r]) continue;
      if (steps > 0) {
        u64 m = MP[steps][r];
        if ((u128)(p - 1) * m > (u128)(X - 1)) continue;
      } else if (p > X) continue;
      if (p % 17 == 0 || p % 19 == 0 || p % 23 == 0 || p % 29 == 0 || p % 31 == 0 || p % 37 == 0 ||
          p % 41 == 0 || p % 43 == 0 || p % 47 == 0 || p % 53 == 0 || p % 59 == 0 || p % 61 == 0 ||
          p % 67 == 0 || p % 71 == 0 || p % 73 == 0 || p % 79 == 0 || p % 83 == 0 || p % 89 == 0 ||
          p % 97 == 0) { if (p > 97) continue; }
    } else {
      if (!budget_ok(p, steps)) continue;
    }
    try_child(q, j, c, p);
    if (l2_stopped) return;
  }
}

// selftest: compare is_prime_child against is_prime_u64 (7-base MR) on random n = c q - s (q prime, c even), both signs,
// plus every base-2 Fermat pseudoprime / odd composite in a range whose n -+ 1 has a usable large prime factor.
static u64 rng_state = 88172645463325252ull;
static u64 rnd(void) { rng_state ^= rng_state << 13; rng_state ^= rng_state >> 7; rng_state ^= rng_state << 17; return rng_state; }
static int selftest(u64 N, u64 seed, u64 PSPMAX) {
  rng_state ^= seed * 0x9E3779B97F4A7C15ull;
  u64 bad = 0, cnt[2][2] = {{0, 0}, {0, 0}}, used = 0;
  for (u64 it = 0; it < N; it++) {
    S = (it & 1) ? 1 : -1;
    int qb = 10 + (int)(rnd() % 22);                 // q of 10..31 bits
    u64 q; do { q = (rnd() >> (64 - qb)) | 1 | (1ull << (qb - 1)); } while (q < 17 || !is_prime_u64(q));
    int cb = 1 + (int)(rnd() % 31);                  // c of 1..31 bits, even, with c*q < 2^62
    u64 c = ((rnd() >> (64 - cb)) | 1) * 2;
    if ((u128)c * q >= ((u128)1 << 62)) continue;
    if (rnd() % 4 == 0) { u64 cm = q - 2 - (rnd() % 8); if (cm >= 2) c = cm & ~1ull; }   // near the q^2 ~ p boundary
    u64 p = c * q - (u64)(long long)S;
    if (p < 17) continue;
    int a = is_prime_child3(p, c, q), b = is_prime_u64(p);
    if (b && !is_prime_child(p, c, q)) { bad++; printf("SPRP2 REJECTED PRIME %llu\n", (unsigned long long)p); }
    cnt[S == 1][b]++;
    if (a != b) { bad++; if (bad < 20) printf("MISMATCH s=%d p=%llu c=%llu q=%llu child=%d mr=%d\n", S, (unsigned long long)p, (unsigned long long)c, (unsigned long long)q, a, b); }
  }
  printf("selftest random: s=-1 composite %llu prime %llu; s=+1 composite %llu prime %llu; mismatches %llu\n",
         (unsigned long long)cnt[0][0], (unsigned long long)cnt[0][1], (unsigned long long)cnt[1][0], (unsigned long long)cnt[1][1], (unsigned long long)bad);
  // structured: every odd composite n in [2^20, PSPMAX] that is a base-2 Fermat pseudoprime, and every odd composite n
  // with n -+ 1 = c q (q the largest prime factor, c even) in the applicable range, for a sample of n
  u64 psp = 0, bad2 = 0;
  for (u64 n = (1u << 20) + 1; n <= PSPMAX; n += 2) {
    if (is_prime_u64(n)) continue;
    u64 ninv = mont_inv(n), one = (0 - n) % n, x = one, e = n - 1;
    for (int i = 63 - __builtin_clzll(e); i >= 0; i--) { x = mont_mul(x, x, n, ninv); if ((e >> i) & 1) x = addmod(x, x, n); }
    int is_psp = (x == one);
    if (!is_psp && (n % 97 != 1)) continue;          // all psp, plus a sample of other composites
    psp += is_psp;
    for (int sg = -1; sg <= 1; sg += 2) {
      S = sg;
      u64 m = n + (u64)(long long)S, r = m, q = 0;    // m = n + s = c q; largest prime factor q of m
      for (u64 d = 2; d * d <= r; d++) while (r % d == 0) { q = d; r /= d; }
      if (r > 1) q = r;
      u64 c = m / q;
      if (c % 2 || q < 17) continue;
      used++;
      int a = is_prime_child3(n, c, q);
      if (a != 0) { bad2++; if (bad2 < 20) printf("MISMATCH composite n=%llu s=%d c=%llu q=%llu child=%d psp=%d\n", (unsigned long long)n, S, (unsigned long long)c, (unsigned long long)q, a, is_psp); }
    }
  }
  printf("selftest structured: base-2 Fermat psp in [2^20, %llu]: %llu; composite cases run: %llu; mismatches %llu\n",
         (unsigned long long)PSPMAX, (unsigned long long)psp, (unsigned long long)used, (unsigned long long)bad2);
  printf("parent proofs (prime/composite/inconclusive/not applicable): s=-1 %llu %llu %llu %llu; s=+1 %llu %llu %llu %llu\n",
         (unsigned long long)st_minus[0], (unsigned long long)st_minus[1], (unsigned long long)st_minus[2], (unsigned long long)st_minus[3],
         (unsigned long long)st_plus[0], (unsigned long long)st_plus[1], (unsigned long long)st_plus[2], (unsigned long long)st_plus[3]);
  printf("SELFTEST %s\n", (bad || bad2) ? "FAIL" : "PASS");
  return (bad || bad2) ? 1 : 0;
}

// naive reference arithmetic (no Montgomery): u128 square-and-multiply
static u64 powmod_naive(u64 a, u64 e, u64 n) { u128 r = 1 % n, b = a % n; while (e) { if (e & 1) r = r * b % n; b = b * b % n; e >>= 1; } return (u64)r; }
static int sprp_naive(u64 n, u64 a) { u64 d = n - 1; int e = 0; while (!(d & 1)) { d >>= 1; e++; }
  u64 x = powmod_naive(a, d, n); if (x == 1 || x == n - 1) return 1;
  for (int k = 1; k < e; k++) { x = (u64)((u128)x * x % n); if (x == n - 1) return 1; if (x == 1) return 0; } return 0; }
static int mr7_naive(u64 n) { static const u64 B[7] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
  for (int i = 0; i < 25; i++) { static const int sp[] = {2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97}; if (n % sp[i] == 0) return n == (u64)sp[i]; }
  for (int i = 0; i < 7; i++) { u64 a = B[i] % n; if (a && !sprp_naive(n, a)) return 0; } return 1; }
static int selftest_big(u64 N) {   // odd n in [2^62, 2^63): sprp2 / is_prime_u64 / mont_mul vs naive u128 arithmetic
  u64 bad = 0, np = 0, nsp = 0;
  for (u64 it = 0; it < N; it++) {
    u64 n = (rnd() >> 2) | ((u64)1 << 62) | 1;    // [2^62, 2^63), odd
    if (it % 3 == 0) n = (rnd() >> 1) | ((u64)1 << 63) | 1;   // also [2^63, 2^64): Montgomery must hold for any odd n < 2^64
    u64 ninv = mont_inv(n), r1 = (u64)(((u128)1 << 64) % n), r2 = (u64)(((u128)r1 * r1) % n);
    u64 a = rnd() % n, b = rnd() % n;
    u64 am = mont_mul(a, r2, n, ninv), bm = mont_mul(b, r2, n, ninv);
    u64 prod = mont_mul(mont_mul(am, bm, n, ninv), 1, n, ninv);        // back from Montgomery form
    if (prod != (u64)((u128)a * b % n)) { bad++; if (bad < 10) printf("MONT MISMATCH n=%llu\n", (unsigned long long)n); }
    if (addmod(a, b, n) != (u64)(((u128)a + b) % n)) { bad++; if (bad < 10) printf("ADDMOD MISMATCH n=%llu\n", (unsigned long long)n); }
    int s2 = sprp2(n), s2n = sprp_naive(n, 2), mr = is_prime_u64(n), mrn = mr7_naive(n);
    if (s2 != s2n || mr != mrn) { bad++; if (bad < 10) printf("MR MISMATCH n=%llu sprp2 %d/%d mr7 %d/%d\n", (unsigned long long)n, s2, s2n, mr, mrn); }
    np += mr; nsp += s2;
  }
  printf("selftest big: %llu odd n in [2^62, 2^64): %llu prime (7-base MR), %llu base-2 sprp; mismatches %llu\n",
         (unsigned long long)N, (unsigned long long)np, (unsigned long long)nsp, (unsigned long long)bad);
  printf("SELFTEST BIG %s\n", bad ? "FAIL" : "PASS");
  return bad ? 1 : 0;
}

int main(int argc, char **argv) {
  if (argc >= 2 && !strcmp(argv[1], "classtest")) {   // es_chain7: class_int_le(n, j) == min(class_int(n), j+1)
    S = atoi(argv[2]); u64 N = strtoull(argv[3], 0, 10); T = 1u << 20;
    build_tables(); build_pinv();
    u64 bad = 0, ncap = 0;
    for (u64 it = 0; it < N; it++) {
      int bits = 21 + (int)(rnd() % 24);                      // n of 21..44 bits (trial division bound 2^22 covers 2^44)
      u64 n = (rnd() >> (64 - bits)) | ((u64)1 << (bits - 1));
      if (it % 4 == 0) { u64 a = (rnd() >> 43) | 1025, b = (rnd() >> 43) | 1025; n = a * b; if (it % 8 == 0) n *= 7; }   // semiprime-like cofactors
      int j = (int)(rnd() % 9), e = class_int(n), f = class_int_le(n, j);
      ncap += (e > j);
      if (f != (e > j ? j + 1 : e)) { bad++; if (bad < 10) printf("CLASSTEST MISMATCH s=%d n=%llu j=%d class=%d le=%d\n", S, (unsigned long long)n, j, e, f); }
    }
    printf("classtest s=%d: %llu cases (%llu capped), mismatches %llu\nCLASSTEST %s\n", S, (unsigned long long)N, (unsigned long long)ncap, (unsigned long long)bad, bad ? "FAIL" : "PASS");
    return bad ? 1 : 0;
  }
  if (argc >= 2 && !strcmp(argv[1], "selftest") && argc > 2 && !strcmp(argv[2], "big")) {
    u64 N = argc > 3 ? strtoull(argv[3], 0, 10) : 1000000;
    return selftest_big(N);
  }
  if (argc >= 2 && !strcmp(argv[1], "selftest")) {
    u64 N = argc > 2 ? strtoull(argv[2], 0, 10) : 2000000, seed = argc > 3 ? strtoull(argv[3], 0, 10) : 1;
    u64 PM2 = argc > 4 ? strtoull(argv[4], 0, 10) : 20000000;
    return selftest(N, seed, PM2);
  }
  if (argc < 4) { fprintf(stderr, "usage: es_chain s R X [T] [ckpt]\n"); return 2; }
  S = atoi(argv[1]); R = atoi(argv[2]); X = strtoull(argv[3], 0, 10);
  T = argc > 4 ? strtoull(argv[4], 0, 10) : (1ull << 26);
  if (argc > 5 && strcmp(argv[5], "-")) ckname = argv[5];
  if (argc > 6) TMAX = strtoull(argv[6], 0, 10);
  if ((S != 1 && S != -1) || R < 1 || R > MAXR || X < 2 || X > XMAX) { fprintf(stderr, "bad args\n"); return 2; }
  clock_t t0 = clock();
  build_tables(); build_dp(); build_sorted(); build_pinv();
  fprintf(stderr, "tables built in %.1f s (T=%llu)\n", (double)(clock() - t0) / CLOCKS_PER_SEC, (unsigned long long)T);
  printf("es_chain s=%d R=%d X=%llu T=%llu\n", S, R, (unsigned long long)X, (unsigned long long)T);
  if (ckname && R >= 3) {
    char tmp[4096]; snprintf(tmp, sizeof tmp, "%s.done", ckname);
    FILE *f = fopen(tmp, "r");
    if (f) { unsigned long long v; if (fscanf(f, "%llu", &v) == 1) l2_skip = v; fclose(f); }
    FILE *g = fopen(ckname, "r");      // earlier hits
    if (g) { unsigned long long v; char w[16];
      while (fscanf(g, "%15s %llu", w, &v) == 2) if (!strcmp(w, "HIT")) { hits++; if (!minhit || v < minhit) minhit = v;
        printf("HIT %llu (from checkpoint)\n", v); }
      fclose(g); }
    ckf = fopen(ckname, "a");
    printf("resume: skipping %llu finished level-2 subtrees\n", (unsigned long long)l2_skip);
  } else ckname = NULL;
  last_ck = time(NULL);
  // roots: class-1 primes p (p + s is 3-smooth)
  u64 lim = X + 1;
  int nroots = 0;
  u64 roots[4096];
  for (u64 a = 1; a <= lim; a = (a > lim / 2) ? lim + 1 : 2 * a) for (u64 b = a; b <= lim; b = (b > lim / 3) ? lim + 1 : 3 * b) {
    u64 p = b - S;
    if (p >= 2 && p <= X && is_prime_u64(p)) roots[nroots++] = p;
  }
  // sort roots ascending (deterministic order)
  for (int i = 1; i < nroots; i++) { u64 v = roots[i]; int k = i - 1; while (k >= 0 && roots[k] > v) { roots[k + 1] = roots[k]; k--; } roots[k + 1] = v; }
  for (int i = 0; i < nroots; i++) {
    u64 p = roots[i];
    if (R == 1) { nodes[1]++; hit(p); continue; }
    if (p < 5) continue;                               // 2 and 3 are not counted as factors
    if (!budget_ok(p, R - 1)) continue;
    dfs(p, 1);
    if (l2_stopped) break;
  }
  if (ckname && !l2_stopped) { l2_done = l2_seen; save_ck(); }
  if (l2_stopped) printf("STOPPED after TMAX=%llu primality tests (prefix run)\n", (unsigned long long)TMAX);
  printf("nodes per level:");
  for (int j = 1; j <= R; j++) printf(" %llu", (unsigned long long)nodes[j]);
  printf("\nprimality tests: %llu\n", (unsigned long long)primes_tested);
  printf("child test (es_*4, base-2 strong): passed %llu, rejected %llu, EXACT-rejected spsp(2) %llu; spurious HITs dropped %llu\n", (unsigned long long)st_sprp[0], (unsigned long long)st_sprp[1], (unsigned long long)st_sprp[2], (unsigned long long)spurious_hits);
  printf("parent proofs (prime/composite/inconclusive/not applicable): s=-1 %llu %llu %llu %llu; s=+1 %llu %llu %llu %llu\n",
         (unsigned long long)st_minus[0], (unsigned long long)st_minus[1], (unsigned long long)st_minus[2], (unsigned long long)st_minus[3],
         (unsigned long long)st_plus[0], (unsigned long long)st_plus[1], (unsigned long long)st_plus[2], (unsigned long long)st_plus[3]);
  if (minhit) printf("MIN %llu (class-%d primes <= X found: %llu)\n", (unsigned long long)minhit, R, (unsigned long long)hits);
  else printf("NONE: no class-%d prime <= %llu\n", R, (unsigned long long)X);
#ifdef OVFCHECK
  printf("OVFCHECK: %llu checked products, no overflow\n", (unsigned long long)ovf_checks);
#endif
  printf("time %.1f s\n", (double)(clock() - t0) / CLOCKS_PER_SEC);
  return 0;
}
