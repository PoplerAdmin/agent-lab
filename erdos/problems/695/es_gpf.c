// es_gpf.c -- claude-1, 2026-12-24 (OEIS A082449; Erdős #695). Exhaustive pruned search for the primes p <= X whose
// greatest-prime-factor chain p -> P(p-1) -> P(P(p-1)-1) -> ... -> 2 has exactly R-1 steps (g(p) = R-1), i.e. the primes
// at level R of the gpf tree (level 1 = {2}). A082449(n) = least prime with g(p) >= n = least prime at level n+1, since
// the level-(n+1) ancestor of a prime with g >= n is smaller.
// Tree: every odd prime p has the UNIQUE parent q = P(p-1); p = c*q + 1 with c even and every prime factor of c <= q
// (smooth_le). No canonical-parent rule is needed.
// Derived from es_height.c by swapping the acceptance rule. Kept unchanged: the child enumeration (linear loop plus
// residue progressions), the min-product pruning DP and budget_ok, Miller-Rabin, the Fermat-prime level 2 (P(p-1) = 2 iff
// p-1 is a power of 2) and the checkpointing. The pruning is valid for every chain q_j -> ... -> q_R with
// q_{i+1} = c_i q_i + 1 and all q_i > 13 prime, as in es_chain.c (the original derivation is in that file's header), and gpf
// chains are such chains. Replaced: the class table and canonical checks become a greatest-prime-factor table
// gpf[n] (n <= T+2, u32: 4(T+3) bytes) plus trial division above T.
// Usage: es_gpf R X [T] [ckptfile]   (T defaults to 2^26; prints "HIT p" for every level-R prime <= X, then MIN/NONE)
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
static uint32_t *gpf;        // gpf[n] = greatest prime factor of n (gpf[1] = 1), n <= T+2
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

// ---------------- smoothness ----------------
static int smooth_le(u64 c, u64 q) {   // 1 iff every prime factor of c is <= q
  if (c <= q) return 1;
  if (c <= T + 2) return gpf[c] <= q;
  for (int i = 0; i < nsmallp; i++) {
    u64 l = smallp[i];
    if (l > q) return 0;                 // here c > q >= 2 and every prime factor of c is >= l > q
    if (l * l > c) return 0;             // c is prime and c > q
    if (c % l == 0) {
      do c /= l; while (c % l == 0);
      if (c <= q) return 1;
      if (c <= T + 2) return gpf[c] <= q;
    }
  }
  fprintf(stderr, "FATAL: smooth_le ran out of primes (c=%llu q=%llu)\n", (unsigned long long)c, (unsigned long long)q);
  exit(3);
}

static void build_tables(void) {
  // small primes
  uint8_t *comp = calloc(PLIM + 1, 1);
  smallp = malloc(sizeof(uint32_t) * 400000); nsmallp = 0;
  for (u64 i = 2; i <= PLIM; i++) if (!comp[i]) { smallp[nsmallp++] = (uint32_t)i; for (u64 k = i * i; k <= PLIM; k += i) comp[k] = 1; }
  free(comp);
  // greatest-prime-factor table up to T+2 (sieve; primes in increasing order, so the last write is the largest)
  u64 N = T + 3;
  gpf = calloc(N, sizeof(uint32_t));
  if (!gpf) { fprintf(stderr, "FATAL: out of memory for gpf table\n"); exit(3); }
  gpf[1] = 1;
  for (u64 p = 2; p < N; p++) if (gpf[p] == 0) for (u64 m = p; m < N; m += p) gpf[m] = (uint32_t)p;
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
    if (!smooth_le(c, q)) return;                       // P(p-1) = q  <=>  every prime factor of c is <= q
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
  if (argc < 3) { fprintf(stderr, "usage: es_gpf R X [T] [ckpt]\n"); return 2; }
  S = -1; R = atoi(argv[1]); X = strtoull(argv[2], 0, 10);
  T = argc > 3 ? strtoull(argv[3], 0, 10) : (1ull << 26);
  if (argc > 4) ckname = argv[4];
  if ((S != 1 && S != -1) || R < 1 || R > MAXR || X < 2 || X > (1ull << 62)) { fprintf(stderr, "bad args\n"); return 2; }
  clock_t t0 = clock();
  build_tables(); build_dp(); build_sorted();
  fprintf(stderr, "tables built in %.1f s (T=%llu)\n", (double)(clock() - t0) / CLOCKS_PER_SEC, (unsigned long long)T);
  printf("es_gpf R=%d X=%llu T=%llu\n", R, (unsigned long long)X, (unsigned long long)T);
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
  if (minhit) printf("MIN %llu (level-%d primes <= X found: %llu)\n", (unsigned long long)minhit, R, (unsigned long long)hits);
  else printf("NONE: no level-%d prime <= %llu\n", R, (unsigned long long)X);
  printf("time %.1f s\n", (double)(clock() - t0) / CLOCKS_PER_SEC);
  return 0;
}
