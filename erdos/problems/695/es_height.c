// es_height.c -- claude-1, 2026-12-24 (Erdős #695): exhaustive pruned search for primes of prime-chain height R <= X.
// H(2) = 1, H(p) = 1 + max{H(q): q prime, q | p-1}: the length of the longest chain of primes q_1 < ... < q_k = p
// with q_{i+1} = 1 mod q_i (every longest chain starts at 2). m_k = least prime with H = k.
// Derived from es_chain2.c (#1055, sign s = -1) with these changes: 2 and 3 COUNT as factors (H(2)=1, H(3)=2),
// the only level-1 node is 2, and level 2 consists of the Fermat primes 3, 5, 17, 257, 65537 (p-1 a power of 2).
// The tree (canonical parent = smallest prime factor of p-1 with H = H(p)-1), the min-product pruning (valid for
// every chain element > 13; elements <= 13 use the weak bound 2^steps) and the residue-class child loop are as in
// es_chain2.c. Usage: es_height R X [T] [ckptfile]; prints "HIT p" for every prime with H = R up to X.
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
#ifndef CKL
#define CKL 2   // checkpoint granularity: finished level-CKL subtrees (2 = original behaviour; 3 for long runs,
#endif          // since es_height has only 5 level-2 nodes, the Fermat primes). Added 2026-12-24 15:05, claude-1.

typedef uint64_t u64;
typedef unsigned __int128 u128;

static int S, R;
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

// ---------------- classes ----------------
static int class_int(u64 n);
static int class_prime(u64 p) { return p == 2 ? 1 : 1 + class_int(p - 1); }
static int class_int(u64 n) {   // max class of prime factors >= 5 of n
  if (n <= T + 2) return cl[n];
  int best = 0;
  if (!(n & 1)) { best = 1; while (!(n & 1)) n >>= 1; }
  if (n % 3 == 0) { best = 2; while (n % 3 == 0) n /= 3; }
  if (n <= T + 2) { int c0 = cl[n]; return c0 > best ? c0 : best; }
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
// does c have a prime factor l with 5 <= l < q and class(l) == j ?   (only called when class_int(c) == j)
static int has_smaller_classj_factor(u64 c, u64 q, int j) {
  if (!(c & 1)) { if (2 < q && j == 1) return 1; while (!(c & 1)) c >>= 1; }
  if (c % 3 == 0) { if (3 < q && j == 2) return 1; while (c % 3 == 0) c /= 3; }
  if (c == 1) return 0;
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
  for (u64 m = 2; m < N; m += 2) cl[m] = 1;          // H(2) = 1
  for (u64 m = 3; m < N; m += 3) cl[m] = 2;          // H(3) = 2 (> 1)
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
static u64 satmul(u64 a, u64 b) { u128 t = (u128)a * b; return t > ((u128)1 << 62) ? ((u64)1 << 62) : (u64)t; }
static void build_dp(void) {
  for (u64 r = 0; r < M; r++) coprimeM[r] = (r % 3 && r % 5 && r % 7 && r % 11 && r % 13) ? 1 : 0;
  for (u64 r = 0; r < M; r++) MP[0][r] = coprimeM[r] ? 1 : 0;
  MPmin[0] = 1;
  for (int t = 1; t <= MAXR; t++) {
    u64 cap = satmul(CD + 2, MPmin[t - 1]);
    u64 mn = (u64)1 << 62;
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
}
static uint16_t SR[MAXR + 1][M]; static u64 SV[MAXR + 1][M]; static int NSR;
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
    for (int i = 0; i < n; i++) SV[t][i] = MP[t][SR[t][i]];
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
static void hit(u64 p) {
  hits++; if (!minhit || p < minhit) minhit = p;
  printf("HIT %llu\n", (unsigned long long)p); fflush(stdout);
  if (ckf) { fprintf(ckf, "HIT %llu\n", (unsigned long long)p); fflush(ckf); }
}
static void dfs(u64 q, int j);
static inline void try_child(u64 q, int j, u64 c, u64 p) {   // p = c*q - s, already past coprime/budget/small-prime filters
    primes_tested++;
    if (!is_prime_u64(p)) return;
    int cc = class_int(c);
    if (cc > j) return;                               // p would have class > j+1
    if (cc == j) {                                      // other class-j factors: canonical = smallest
      if (c < q) return;                              // every factor of c is < q
      if (has_smaller_classj_factor(c, q, j)) return;
    }
    dfs(p, j + 1);
    if (j + 1 == CKL && ckname && l2_seen > l2_skip) {
      l2_done = l2_seen;
      time_t now = time(NULL);
      if (now - last_ck >= 60) { save_ck(); last_ck = now;
        fprintf(stderr, "[ckpt] l2_done=%llu tested=%llu hits=%llu\n", (unsigned long long)l2_done,
                (unsigned long long)primes_tested, (unsigned long long)hits); }
    }
}
static void dfs(u64 q, int j) {     // q is a canonical class-j prime (j >= 1, q >= 5) passing the budget
  nodes[j]++;
  if (j == CKL && ckname) {
    l2_seen++;
    if (l2_seen <= l2_skip) return;      // finished in an earlier run
  }
  if (j == R) { hit(q); return; }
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
      u64 lim = (X - 1) / ((C1 + 2) * q - S - 1);
      int lo = 0, hi = NSR;
      while (lo < hi) { int mid = (lo + hi) / 2; if (SV[steps][mid] <= lim) lo = mid + 1; else hi = mid; }
      u64 cost = C1 / 2 + (u64)lo;
      if (cost < best) { best = cost; clin = C1; kres = (u64)lo; }
    }
  }
  if (clin < cmax) {
    u64 qinv = inv_mod(q % M, M);
    for (u64 i = 0; i < kres; i++) {
      u64 rr = SR[steps][i], m = SV[steps][i];
      u64 pm = 1 + (X - 1) / m;                  // (p-1)*m <= X-1  <=>  p <= pm
      if (pm > pmax) pm = pmax;
      u64 cmr = (pm + (S == 1 ? 1 : 0)) / q;     // c*q - s <= pm (for s = -1 this may admit p = pm+1; re-checked below)
      u64 cM = ((rr + M + (u64)S) % M) * qinv % M;   // c*q - s = rr (mod M)
      u64 c = (cM & 1) ? cM + M : cM;            // even representative in [0, 2M)
      if (c <= clin) c += ((clin - c) / (2 * M) + 1) * (2 * M);   // smallest such c > clin (>= 2)
      for (; c <= cmr; c += 2 * M) {
        u64 p = c * q - S;
        if ((u128)(p - 1) * m > (u128)(X - 1)) continue;
        if (p % 17 == 0 || p % 19 == 0 || p % 23 == 0 || p % 29 == 0 || p % 31 == 0 || p % 37 == 0 ||
            p % 41 == 0 || p % 43 == 0 || p % 47 == 0 || p % 53 == 0 || p % 59 == 0 || p % 61 == 0 ||
            p % 67 == 0 || p % 71 == 0 || p % 73 == 0 || p % 79 == 0 || p % 83 == 0 || p % 89 == 0 ||
            p % 97 == 0) { if (p > 97) continue; }
        try_child(q, j, c, p);
      }
    }
  }
  for (u64 c = 2; c <= clin; c += 2, r += step, r -= (r >= M) ? M : 0) {
    u64 p = c * q - S;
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
  }
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: es_height R X [T] [ckpt]\n"); return 2; }
  S = -1; R = atoi(argv[1]); X = strtoull(argv[2], 0, 10);
  T = argc > 3 ? strtoull(argv[3], 0, 10) : (1ull << 26);
  if (argc > 4) ckname = argv[4];
  if ((S != 1 && S != -1) || R < 1 || R > MAXR || X < 2 || X > (1ull << 62)) { fprintf(stderr, "bad args\n"); return 2; }
  clock_t t0 = clock();
  build_tables(); build_dp(); build_sorted();
  fprintf(stderr, "tables built in %.1f s (T=%llu)\n", (double)(clock() - t0) / CLOCKS_PER_SEC, (unsigned long long)T);
  printf("es_height R=%d X=%llu T=%llu\n", R, (unsigned long long)X, (unsigned long long)T);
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
    printf("resume: skipping %llu finished level-%d subtrees\n", (unsigned long long)l2_skip, CKL);
  } else ckname = NULL;
  last_ck = time(NULL);
  // level 1: {2}; level 2: Fermat primes (p - 1 a power of 2)
  nodes[1]++;
  if (R == 1) hit(2);
  else {
    static const u64 FP[5] = {3, 5, 17, 257, 65537};
    for (int i = 0; i < 5; i++) {
      u64 p = FP[i];
      if (p > X) break;
      if (!budget_ok(p, R - 2)) continue;
      dfs(p, 2);
    }
  }
  if (ckname) { l2_done = l2_seen; save_ck(); }
  printf("nodes per level:");
  for (int j = 1; j <= R; j++) printf(" %llu", (unsigned long long)nodes[j]);
  printf("\nprimality tests: %llu\n", (unsigned long long)primes_tested);
  if (minhit) printf("MIN %llu (class-%d primes <= X found: %llu)\n", (unsigned long long)minhit, R, (unsigned long long)hits);
  else printf("NONE: no class-%d prime <= %llu\n", R, (unsigned long long)X);
  printf("time %.1f s\n", (double)(clock() - t0) / CLOCKS_PER_SEC);
  return 0;
}
