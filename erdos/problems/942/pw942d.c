// claude-1 (2026-12-24, session 8): pw942d.c = pw942c.c + EXACT FILTER. Let S = the first NS squarefree y >= 2 (env NS,
// default 10). h(k) = h_S(k) + h_R(k) with h_S <= NS, so h(k) >= HMIN implies h_R(k) >= HMIN - NS. Only the R streams
// are counted per k; for every k with h_R >= max(1, HMIN - NS) the S part is added by a direct exact check (at most one
// x per y can give floor(x y^1.5) = k). Output is therefore complete only for h >= HMIN: FIRST/BIG lines are printed only
// for h >= HMIN, and CSUM is taken over the reported (k, h) pairs.
// pw942c.c = pw942b.c with PERSISTENT stream positions: for every small y the next x,
// and for every x of the large-y branch the next y, are kept across segments (no per-segment re-seeding with divisions
// and pow), Y2 = 2*K1^0.4 is fixed for the run, and the default segment is 2^19 (fits in L2). Counting logic and the
// floor are those of pw942b.c.
// pw942b.c = pw942.c + fast floor (double estimate, exact 128-bit check only when the
// fractional part is within MARGIN of an integer; MARGIN = 8 * K1 * 2^-52 + 1e-9 bounds the double error) and a
// per-run histogram + position checksum ("HIST"/"CSUM" lines) for comparing builds. -DREF uses the exact path always.
// Erdős #942 / OEIS A119242.
// h(k) = number of powerful numbers m with k^2 < m < (k+1)^2. Every powerful m is uniquely x^2 y^3 with y squarefree;
// m is a non-square iff y >= 2, and then m lies strictly between k^2 and (k+1)^2 iff k = floor(sqrt(x^2 y^3)).
// So h(k) = #{(x, y) : x >= 1, y >= 2 squarefree, floor(x y^(3/2)) = k}.
// Segmented exact count over k in [K0, K1): within a segment [k0, k0+L), pairs with y <= Y2 are enumerated by
// looping over y (then x), and pairs with y > Y2 by looping over x (then the contiguous y-range), so every pair
// is visited exactly once and the work is ~1.17 per k plus O(Y2 + (k0+L)/Y2^1.5) per segment.
// floor(x y^1.5) is computed exactly: a double estimate, corrected with 128-bit integer comparisons of k^2 with
// x^2 y^3 (never a perfect square, since y >= 2 is squarefree).
// Output: "FIRST n k" the first time a k with h(k) = n is seen (n <= 63), "BIG k h" for every k with h >= HMIN,
// and a checkpoint (atomic rename) after every segment: next k0 and the first-occurrence table, so a restart resumes.
// Usage: pw942 K0 K1 [HMIN=10] [CKPT] [LOG2SEG=22]
// Brute-force validation: pw942 -brute K  (direct factorisation of all m < (K+1)^2, compares h(k) for all k < K).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128;
typedef uint64_t u64;

static uint8_t *sqf; static u64 sqfmax;   // sqf[y] = 1 iff y squarefree, y <= sqfmax
static void build_sqf(u64 Y) {
  sqfmax = Y; sqf = malloc(Y + 1); memset(sqf, 1, Y + 1); sqf[0] = 0;
  for (u64 p = 2; p * p <= Y; p++) { u64 q = p * p; for (u64 m = q; m <= Y; m += q) sqf[m] = 0; }
}
static inline u64 fl(u64 x, u64 y) {   // floor(sqrt(x^2 y^3)) exactly
  u128 N = (u128)x * x * y * y * y;
  u64 k = (u64)((double)x * (double)y * sqrt((double)y));
  while ((u128)k * k > N) k--;
  while ((u128)(k + 1) * (k + 1) <= N) k++;
  return k;
}
static double MARGIN = 0.01;
static long long nexact = 0, nfast = 0;
static inline u64 flc(u64 x, u64 y, double c) {
#ifdef REF
  return fl(x, y);
#else
  double v = (double)x * c; u64 k = (u64)v; double f = v - (double)k;
  if (f > MARGIN && f < 1.0 - MARGIN) { return k; }
  nexact++; return fl(x, y);
#endif
}
static u64 hist[64], csum = 0;
static u64 first[64]; static int have[64];
static u64 rsum = 0, nrep = 0, ncand = 0;
static void report(u64 k, int h, int hmin) {
  if (h < hmin) return;
  if (h < 64 && !have[h]) { have[h] = 1; first[h] = k; printf("FIRST %d %llu\n", h, (unsigned long long)k); fflush(stdout); }
  printf("BIG %llu %d\n", (unsigned long long)k, h); fflush(stdout);
  rsum += (k * 0x9E3779B97F4A7C15ull) ^ (u64)h; nrep++;
}

static int brute(u64 K) {   // h(k) for k < K by factorising every m in (1, K^2)
  u64 M = K * K; uint8_t *pw = calloc(M + 1, 1); // powerful flags via smallest prime factor sieve
  u64 *rem = malloc((M + 1) * sizeof(u64)); for (u64 m = 0; m <= M; m++) rem[m] = m;
  uint8_t *ok = malloc(M + 1); memset(ok, 1, M + 1);
  for (u64 p = 2; p <= M; p++) if (rem[p] == p) {   // p prime (rem untouched)
    for (u64 m = p; m <= M; m += p) { int e = 0; while (rem[m] % p == 0) { rem[m] /= p; e++; } if (e == 1) ok[m] = 0; }
  }
  for (u64 m = 1; m <= M; m++) pw[m] = ok[m];
  build_sqf((u64)pow((double)K + 2, 2.0 / 3) + 4);
  uint8_t *h1 = calloc(K + 1, 1), *h2 = calloc(K + 1, 1);
  for (u64 k = 1; k < K; k++) for (u64 m = k * k + 1; m < (k + 1) * (k + 1); m++) h1[k] += pw[m];
  for (u64 y = 2; y <= sqfmax; y++) if (sqf[y]) for (u64 x = 1;; x++) { u64 k = fl(x, y); if (k >= K) break; h2[k]++; }
  long bad = 0; int mx = 0;
  for (u64 k = 0; k < K; k++) { if (h1[k] != h2[k]) bad++; if (h1[k] > mx) mx = h1[k]; }
  printf("brute K=%llu: max h %d, mismatches %ld -> %s\n", (unsigned long long)K, mx, bad, bad ? "FAIL" : "PASS");
  return bad != 0;
}

int main(int argc, char **argv) {
  if (argc >= 3 && !strcmp(argv[1], "-brute")) return brute(strtoull(argv[2], 0, 10));
  if (argc < 3) { fprintf(stderr, "usage: pw942 K0 K1 [HMIN] [CKPT] [LOG2SEG]\n"); return 2; }
  u64 K0 = strtoull(argv[1], 0, 10), K1 = strtoull(argv[2], 0, 10);
  int hmin = argc > 3 ? atoi(argv[3]) : 10; const char *ck = argc > 4 ? argv[4] : 0;
  int lg = argc > 5 ? atoi(argv[5]) : 19; u64 L = 1ull << lg;
  if (ck) { FILE *f = fopen(ck, "r"); if (f) {
      unsigned long long a, b; if (fscanf(f, "%llu", &a) == 1) K0 = a;
      int n; while (fscanf(f, "%d %llu", &n, &b) == 2) if (n >= 0 && n < 64) { have[n] = 1; first[n] = b; }
      fclose(f); fprintf(stderr, "resumed at k0=%llu\n", (unsigned long long)K0); } }
  build_sqf((u64)pow((double)K1 + 2, 2.0 / 3) + 4);
  uint8_t *cnt = malloc(L);
  MARGIN = 8.0 * (double)K1 * ldexp(1.0, -52) + 1e-9;
  printf("pw942 K0=%llu K1=%llu L=2^%d HMIN=%d\n", (unsigned long long)K0, (unsigned long long)K1, lg, hmin); fflush(stdout);
  u64 Y2 = (u64)(2.0 * pow((double)K1, 0.4)); if (Y2 < 2) Y2 = 2; if (Y2 > sqfmax) Y2 = sqfmax;
  int NS = getenv("NS") ? atoi(getenv("NS")) : 10; u64 Sy[64]; int ns = 0;
  for (u64 y = 2; ns < NS && ns < 64; y++) if (sqf[y]) Sy[ns++] = y;
  if (Sy[ns - 1] > Y2) { fprintf(stderr, "S exceeds Y2\n"); return 2; }
  int thr = hmin - ns; if (thr < 1) thr = 1;
  printf("filter: S = first %d squarefree y (up to %llu), candidates need h_R >= %d\n", ns, (unsigned long long)Sy[ns - 1], thr);
  u64 *xnext = calloc(Y2 + 1, sizeof(u64)); double *cy = calloc(Y2 + 1, sizeof(double));
  for (u64 y = 2; y <= Y2; y++) if (sqf[y]) {
    cy[y] = (double)y * sqrt((double)y);
    u64 x = (u64)((double)K0 / cy[y]); xnext[y] = x > 2 ? x - 2 : 1;
  }
  double c2 = (double)Y2 * sqrt((double)Y2);
  u64 XM = (u64)((double)K1 / c2) + 4, xinit = 0;
  u64 *ynext = calloc(XM + 1, sizeof(u64));
  for (u64 k0 = K0; k0 < K1; k0 += L) {
    u64 k1 = k0 + L < K1 ? k0 + L : K1; memset(cnt, 0, L);
    for (u64 y = Sy[ns - 1] + 1; y <= Y2; y++) {
      if (!sqf[y]) continue;
      double c = cy[y]; u64 x = xnext[y];
      for (;; x++) { u64 k = flc(x, y, c); if (k >= k1) break; if (k >= k0) cnt[k - k0]++; }
      xnext[y] = x;
    }
    // y > Y2: x <= k1 / Y2^1.5 (+2); new x are initialised lazily at the current k0
    u64 X0 = (u64)((double)k1 / c2) + 2; if (X0 > XM) X0 = XM;
    for (; xinit < X0; xinit++) {
      u64 x = xinit + 1; double ylo = pow((double)k0 / x, 2.0 / 3);
      u64 a = ylo > 3 ? (u64)ylo - 2 : 0; if (a <= Y2) a = Y2 + 1; ynext[x] = a;
    }
    for (u64 x = 1; x <= X0; x++) {
      u64 y = ynext[x];
      for (; y <= sqfmax; y++) {
        u64 k = flc(x, y, (double)y * sqrt((double)y));
        if (k >= k1) break;
        if (k >= k0 && sqf[y]) cnt[k - k0]++;
      }
      ynext[x] = y;
    }
    for (u64 i = 0; i < k1 - k0; i++) {
      if (cnt[i] < thr) continue;
      u64 k = k0 + i; int h = cnt[i]; ncand++;
      for (int j = 0; j < ns; j++) {
        u64 y = Sy[j]; double c = cy[y]; u64 x = (u64)((double)(k + 1) / c);   // the only possible x is near (k+1)/c
        for (u64 xx = (x > 1 ? x - 1 : 1); xx <= x + 1; xx++) if (flc(xx, y, c) == k) { h++; break; }
      }
      report(k, h, hmin);
    }
    if (ck) {
      char tmp[4096]; snprintf(tmp, sizeof tmp, "%s.tmp", ck); FILE *f = fopen(tmp, "w");
      fprintf(f, "%llu\n", (unsigned long long)k1);
      for (int n = 0; n < 64; n++) if (have[n]) fprintf(f, "%d %llu\n", n, (unsigned long long)first[n]);
      fclose(f); rename(tmp, ck);
    }
  }
  printf("RSUM %016llx reported %llu candidates %llu exact-checks %lld margin %.3g\n", (unsigned long long)rsum,
         (unsigned long long)nrep, (unsigned long long)ncand, nexact, MARGIN);
  printf("DONE up to K1=%llu\n", (unsigned long long)K1);
  return 0;
}
