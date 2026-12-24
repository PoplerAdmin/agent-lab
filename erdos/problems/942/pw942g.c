// claude-1 (2026-12-24, session 10): pw942g.c = pw942f.c with L1 blocking of the densest part-A streams.
//  Part A is split at YB (env LGB = log2 of the sub-block, default 15; YB = (2^LGB / 4)^(2/3), so every A1 stream has
//  >= ~4 hits per sub-block): A1 = S_max < y <= YB is processed sub-block by sub-block (all A1 streams per 2^LGB
//  counters, which stay in L1), A2 = YB < y <= YA over the whole segment as in pw942f. Same exact fixed-point floor
//  (acc = x C, C = floor(y^1.5 2^64), fallback to the exact fl near integers); every (x, y) with k in [K0, K1) is
//  still counted exactly once (each stream's x advances monotonically; A1 and A2 are disjoint y ranges).
//  Default Y2F here is 16 (tuned). -DCHECKA validates every fixed-point floor against fl.
// pw942f.c header follows.
// claude-1 (2026-12-24, session 10): pw942f.c = pw942e.c with two exact speed-ups (everything else unchanged).
//  (1) Part A (S_max < y <= YA, the bulk of all hits) advances k = floor(x y^1.5) in 64.64 fixed point: acc = x * C
//      with C = floor(y^1.5 * 2^64) computed EXACTLY by integer arithmetic (exact_C below). Then
//      x y^1.5 2^64 lies in [acc, acc + x), so floor(x y^1.5) = acc >> 64 whenever frac(acc) < 2^64 - XB, where
//      XB > every x used in part A (checked). Otherwise (probability < XB / 2^64, about 2^-24) the exact 128-bit
//      fl(x, y) decides. acc is updated by exact integer addition, so no error accumulates.
//      -DCHECKA: every fixed-point floor is also compared with the exact fl(x, y) (validation build; counts mismatches).
//  (2) The candidate scan tests 64 counter bytes per step (same carry-free top-bit test as pw942e).
// pw942e.c header follows.
// (pw942e.c, session 9:) = pw942d.c + BUCKET SIEVE for medium y.
// Erdős #942 / OEIS A119242. h(k) = #{(x, y): x >= 1, y >= 2 squarefree, floor(x y^(3/2)) = k} = number of powerful
// numbers strictly between k^2 and (k+1)^2 (see pw942.c / NOTES.md for the derivation and validation history).
//
// Why: in pw942d every small-y stream (y <= Y2 ~ 2 K^0.4, ~77k streams at K = 1e12) paid at least one floor
// evaluation and a mispredicted loop exit per 2^19 segment, although streams with y^1.5 > L have < 1 hit per segment.
// Here the k-range is split by y into three exact, disjoint parts:
//   S  : the first NS squarefree y (2, 3, 5, ...)          -> only checked for candidates (exact filter of pw942d)
//   A  : S_max < y <= YA (y^1.5 <= L/2, many hits/segment)  -> direct per-segment loops, as in pw942d
//   B  : YA < y <= Y2                                       -> bucket sieve: each stream (y, x) sits in the bucket of
//        the segment containing its next k = floor(x y^1.5); processing a segment consumes exactly its bucket, counts
//        the hits inside the segment and re-files the stream under the segment of its next k (> current segment).
//        Work is proportional to the number of hits, with no per-segment cost per stream.
//   C  : y > Y2                                             -> loop over x, contiguous y-range (as in pw942d); Y2 is
//        larger here (default 8 K1^0.4), so this branch has ~K1/Y2^1.5 x-values per segment only.
// Every pair (x, y) with k in [K0, K1) is counted exactly once (A, B, C partition y > S_max; within each part the
// x- (or y-) positions advance monotonically). The floor is pw942b's fast floor with the exact 128-bit fallback near
// integers (MARGIN = 8 K1 2^-52 + 1e-9), also used for bucket placement, so placement is exact.
// Output (same format as pw942d, complete only for h >= HMIN): FIRST/BIG lines for h >= HMIN, RSUM over reported
// (k, h), DONE. Checkpoint after every segment (next k0 + FIRST table); a restart rebuilds all positions from k0.
// Usage: pw942e K0 K1 [HMIN=13] [CKPT or -] [LOG2SEG=19]   env: NS (default 8), Y2F (default 8), YAF (default 0.5)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128;
typedef uint64_t u64;
typedef uint32_t u32;

static uint8_t *sqf; static u64 sqfmax;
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
// exact C = floor(sqrt(y^3) * 2^64) for y^3 < 2^62: s = isqrt(y^3), r = y^3 - s^2, C = s 2^64 + F with F the largest
// 64-bit value such that (s 2^64 + F)^2 <= y^3 2^128, i.e. 2 s F 2^64 + F^2 <= r 2^128 (binary search, exact compare).
static u128 exact_C(u64 y) {
  u64 N = y * y * y, s = (u64)sqrt((double)N);
  while ((u128)s * s > N) s--;
  while ((u128)(s + 1) * (s + 1) <= N) s++;
  u64 r = N - s * s, F = 0;
  for (int b = 63; b >= 0; b--) {
    u64 T = F | (1ull << b);
    u128 sq = (u128)T * T; u64 hi = (u64)(sq >> 64), lo = (u64)sq;
    u128 lhs = (u128)2 * s * T + hi, rhs = (u128)r << 64;   // compare (lhs 2^64 + lo) <= rhs 2^64
    if (lhs < rhs || (lhs == rhs && lo == 0)) F = T;
  }
  return ((u128)s << 64) | F;
}
static long long nfixfb = 0, nfixbad = 0;
static double MARGIN = 0.01;
static long long nexact = 0;
static inline u64 flc(u64 x, u64 y, double c) {
#ifdef REF
  (void)c; return fl(x, y);
#else
  double v = (double)x * c; u64 k = (u64)v; double f = v - (double)k;
  if (__builtin_expect(f > MARGIN && f < 1.0 - MARGIN, 1)) return k;
  nexact++; return fl(x, y);
#endif
}
static u64 first[64]; static int have[64];
static u64 rsum = 0, nrep = 0, ncand = 0;
static void report(u64 k, int h, int hmin) {
  if (h < hmin) return;
  if (h < 64 && !have[h]) { have[h] = 1; first[h] = k; printf("FIRST %d %llu\n", h, (unsigned long long)k); fflush(stdout); }
  printf("BIG %llu %d\n", (unsigned long long)k, h); fflush(stdout);
  rsum += (k * 0x9E3779B97F4A7C15ull) ^ (u64)h; nrep++;
}

typedef struct { u32 y, x; } ent;
typedef struct { ent *a; size_t n, cap; } bucket;
static inline void push(bucket *b, u32 y, u32 x) {
  if (b->n == b->cap) { b->cap = b->cap ? 2 * b->cap : 64; b->a = realloc(b->a, b->cap * sizeof(ent)); if (!b->a) { fprintf(stderr, "oom\n"); exit(3); } }
  b->a[b->n].y = y; b->a[b->n].x = x; b->n++;
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: pw942e K0 K1 [HMIN] [CKPT] [LOG2SEG]\n"); return 2; }
  u64 K0 = strtoull(argv[1], 0, 10), K1 = strtoull(argv[2], 0, 10);
  int hmin = argc > 3 ? atoi(argv[3]) : 13; const char *ck = argc > 4 ? argv[4] : 0; if (ck && !strcmp(ck, "-")) ck = 0;   // "-" = no checkpoint
  int lg = argc > 5 ? atoi(argv[5]) : 19; u64 L = 1ull << lg;
  if (ck) { FILE *f = fopen(ck, "r"); if (f) {
      unsigned long long a, b; if (fscanf(f, "%llu", &a) == 1) K0 = a;
      int n; while (fscanf(f, "%d %llu", &n, &b) == 2) if (n >= 0 && n < 64) { have[n] = 1; first[n] = b; }
      fclose(f); fprintf(stderr, "resumed at k0=%llu\n", (unsigned long long)K0); } }
  build_sqf((u64)pow((double)K1 + 2, 2.0 / 3) + 4);
  uint8_t *cnt = malloc(L);
  MARGIN = 8.0 * (double)K1 * ldexp(1.0, -52) + 1e-9;
  double y2f = getenv("Y2F") ? atof(getenv("Y2F")) : 16.0, yaf = getenv("YAF") ? atof(getenv("YAF")) : 0.5;
  u64 Y2 = (u64)(y2f * pow((double)K1, 0.4)); if (Y2 < 2) Y2 = 2; if (Y2 > sqfmax) Y2 = sqfmax;
  u64 YA = (u64)pow(yaf * (double)L, 2.0 / 3); if (YA > Y2) YA = Y2;
  int NS = getenv("NS") ? atoi(getenv("NS")) : 8; u64 Sy[64]; int ns = 0;
  for (u64 y = 2; ns < NS && ns < 64; y++) if (sqf[y]) Sy[ns++] = y;
  if (Sy[ns - 1] > YA) { fprintf(stderr, "S exceeds YA\n"); return 2; }
  if ((double)K1 / pow((double)YA, 1.5) + 4 > 4.0e9 || Y2 > 4000000000ull) { fprintf(stderr, "x or y exceeds u32 in buckets\n"); return 2; }
  int thr = hmin - ns; if (thr < 1) thr = 1;
  printf("pw942g K0=%llu K1=%llu L=2^%d HMIN=%d YA=%llu Y2=%llu\n", (unsigned long long)K0, (unsigned long long)K1, lg, hmin,
         (unsigned long long)YA, (unsigned long long)Y2);
  printf("filter: S = first %d squarefree y (up to %llu), candidates need h_R >= %d\n", ns, (unsigned long long)Sy[ns - 1], thr);
  fflush(stdout);
  // part A: direct streams
  u64 *xnext = calloc(YA + 1, sizeof(u64)); double *cy = calloc(YA + 1, sizeof(double));
  u128 *CA = calloc(YA + 1, sizeof(u128)), *acc = calloc(YA + 1, sizeof(u128));
  if ((double)YA * YA * YA >= 4.0e18) { fprintf(stderr, "YA too large for exact_C\n"); return 2; }
  for (u64 y = 2; y <= YA; y++) if (sqf[y]) {
    cy[y] = (double)y * sqrt((double)y);
    u64 x = (u64)((double)K0 / cy[y]); xnext[y] = x > 2 ? x - 2 : 1;
    CA[y] = exact_C(y); acc[y] = (u128)xnext[y] * CA[y];
  }
  // XB: strict upper bound on every x used in part A (x <= K1 / y^1.5 + 2 for the smallest A-stream y > S_max)
  u64 XB = (u64)((double)K1 / pow((double)(Sy[ns - 1] + 1), 1.5)) + 16;
  if ((double)XB * 16.0 > 1.8e19 || (double)K1 * 1.01 > 1.8e19) { fprintf(stderr, "XB too large\n"); return 2; }
  const u64 FXLIM = 0ull - XB;   // frac(acc) < FXLIM  =>  acc >> 64 is the exact floor
  int lgb = getenv("LGB") ? atoi(getenv("LGB")) : 15; if (lgb > lg) lgb = lg; u64 SB = 1ull << lgb;
  u64 YB = (u64)pow((double)SB / 4.0, 2.0 / 3); if (YB > YA) YB = YA; if (YB < Sy[ns - 1]) YB = Sy[ns - 1];
  typedef struct { u128 a, C; u64 x, y; } st;   // A1 stream state, contiguous
  st *A1 = malloc(sizeof(st) * (YB + 1)); int nA1 = 0;
  for (u64 y = Sy[ns - 1] + 1; y <= YB; y++) if (sqf[y]) { A1[nA1].a = acc[y]; A1[nA1].C = CA[y]; A1[nA1].x = xnext[y]; A1[nA1].y = y; nA1++; }
  printf("A1: y <= %llu (%d streams, sub-block 2^%d); A2: y <= %llu\n", (unsigned long long)YB, nA1, lgb, (unsigned long long)YA);
  // part B: buckets, indexed by segment number relative to K0, circular with NB >= max gap + 2
  double c2 = (double)Y2 * sqrt((double)Y2);
  u64 NB = 1; while (NB < (u64)(c2 / (double)L) + 3) NB <<= 1;
  bucket *bk = calloc(NB, sizeof(bucket)); u64 nB = 0;
  for (u64 y = YA + 1; y <= Y2; y++) if (sqf[y]) {
    double c = (double)y * sqrt((double)y);
    u64 x = (u64)((double)K0 / c); x = x > 2 ? x - 2 : 1;
    u64 k; while ((k = flc(x, y, c)) < K0) x++;
    if (k >= K1) continue;
    push(&bk[((k - K0) >> lg) & (NB - 1)], (u32)y, (u32)x); nB++;
  }
  printf("buckets: NB=%llu streams=%llu\n", (unsigned long long)NB, (unsigned long long)nB); fflush(stdout);
  // part C: y > Y2, loop over x
  u64 XM = (u64)((double)K1 / c2) + 4, xinit = 0;
  u64 *ynext = calloc(XM + 1, sizeof(u64));
  u64 seg = 0;
  for (u64 k0 = K0; k0 < K1; k0 += L, seg++) {
    u64 k1 = k0 + L < K1 ? k0 + L : K1; memset(cnt, 0, L);
    for (u64 b0 = k0; b0 < k1; b0 += SB) {   // part A1, L1 sub-blocks
      u64 b1 = b0 + SB < k1 ? b0 + SB : k1;
      for (int i = 0; i < nA1; i++) {
        st *q = &A1[i]; u64 x = q->x, y = q->y; u128 a = q->a; const u128 C = q->C;
        for (;; x++, a += C) {
          u64 k = (u64)(a >> 64);
          if (__builtin_expect((u64)a >= FXLIM, 0)) { nfixfb++; k = fl(x, y); }
#ifdef CHECKA
          if (k != fl(x, y)) nfixbad++;
#endif
          if (k >= b1) break;
          if (k >= k0) cnt[k - k0]++;
        }
        q->x = x; q->a = a;
      }
    }
    for (u64 y = YB + 1; y <= YA; y++) {   // part A2
      if (!sqf[y]) continue;
      u64 x = xnext[y]; u128 a = acc[y]; const u128 C = CA[y];
      for (;; x++, a += C) {
        u64 k = (u64)(a >> 64);
        if (__builtin_expect((u64)a >= FXLIM, 0)) { nfixfb++; k = fl(x, y); }
#ifdef CHECKA
        if (k != fl(x, y)) nfixbad++;
#endif
        if (k >= k1) break;
        if (k >= k0) cnt[k - k0]++;
      }
      xnext[y] = x; acc[y] = a;
    }
    { // part B
      // re-filed entries always go to segments seg+1 .. seg+NB-1, i.e. to OTHER slots, so b is not modified (nor
      // reallocated) while it is being read; it is emptied afterwards.
      bucket *b = &bk[seg & (NB - 1)]; size_t n = b->n; ent *a = b->a;
      for (size_t i = 0; i < n; i++) {
        u64 y = a[i].y, x = a[i].x; double c = (double)y * sqrt((double)y);
        u64 k = flc(x, y, c);
        while (k < k1) { cnt[k - k0]++; x++; k = flc(x, y, c); }
        if (k < K1) {
          u64 s2 = (k - K0) >> lg;
          if (s2 <= seg || s2 - seg >= NB) { fprintf(stderr, "bucket overflow y=%llu\n", (unsigned long long)y); return 4; }
          push(&bk[s2 & (NB - 1)], (u32)y, (u32)x);
        }
      }
      if (b->n != n) { fprintf(stderr, "internal: bucket modified while read\n"); return 4; }
      b->n = 0;
    }
    // part C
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
    // candidate scan, 8 bytes at a time: counts are < 128 (checked below), so byte b >= thr iff b + (128 - thr) has
    // its top bit set, with no carries between bytes. Words with no candidate are skipped; others are scanned bytewise.
    u64 add = 0x0101010101010101ull * (u64)(128 - thr), top = 0x8080808080808080ull, ovf = 0;
    u64 nn = k1 - k0, nblk = nn & ~(u64)63;
    for (u64 i = 0; i < nn; i++) {
      if ((i & 63) == 0 && i < nblk) {   // 64-byte block test; a block with no byte >= thr is skipped
        u64 any = 0, orr = 0;
        for (int w = 0; w < 8; w++) { u64 v; memcpy(&v, cnt + i + 8 * w, 8); orr |= v; any |= v + add; }
        ovf |= orr & top;
        if ((any & top) == 0) { i += 63; continue; }
      }
      if (cnt[i] < thr) continue;
      u64 k = k0 + i; int h = cnt[i]; ncand++;
      for (int j = 0; j < ns; j++) {
        u64 y = Sy[j]; double c = cy[y]; u64 x = (u64)((double)(k + 1) / c);   // the only possible x is near (k+1)/c
        for (u64 xx = (x > 1 ? x - 1 : 1); xx <= x + 1; xx++) if (flc(xx, y, c) == k) { h++; break; }
      }
      report(k, h, hmin);
    }
    if (ovf) { fprintf(stderr, "count >= 128 in segment k0=%llu: word scan invalid\n", (unsigned long long)k0); return 5; }
    if (ck) {
      char tmp[4096]; snprintf(tmp, sizeof tmp, "%s.tmp", ck); FILE *f = fopen(tmp, "w");
      fprintf(f, "%llu\n", (unsigned long long)k1);
      for (int n = 0; n < 64; n++) if (have[n]) fprintf(f, "%d %llu\n", n, (unsigned long long)first[n]);
      fclose(f); rename(tmp, ck);
    }
  }
  printf("RSUM %016llx reported %llu candidates %llu exact-checks %lld margin %.3g fixed-fallbacks %lld XB %llu\n",
         (unsigned long long)rsum, (unsigned long long)nrep, (unsigned long long)ncand, nexact, MARGIN, nfixfb,
         (unsigned long long)XB);
#ifdef CHECKA
  printf("CHECKA mismatches %lld\n", nfixbad);
  if (nfixbad) return 6;
#endif
  printf("DONE up to K1=%llu\n", (unsigned long long)K1);
  return 0;
}
