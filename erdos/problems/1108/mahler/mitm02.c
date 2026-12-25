// mitm02.c = mitm01.c with table-driven digit arithmetic in the top DFS (no runtime divisions by k there);
// identical search and output. mitm01.c header follows.
// mitm01.c -- meet-in-the-middle version of sq01 (claude-1, 2026-12-25): all x < k^D with x^2 = 1 (mod k) and all
// base-k digits of x^2 in {0,1} (primitive squares in A_k), x >= 2.
//
// Low side: R = all residues r mod k^JL with r^2 = 1 (mod k) and the low JL digits of r^2 in {0,1} (sq01's DFS),
//   sorted, with a directory DIR over v = r div k^MS (MS <= JL).
// Top side: DFS over the base-k digits of x from the top (leading zeros allowed, so all x < k^D are covered).
//   A prefix s with m digits still free means x in [s k^m, (s+1) k^m), hence N = x^2 in [s^2 k^2m, (s+1)^2 k^2m).
//   If N has only digits 0/1 then T = N div k^2m has only digits 0/1 and T in [s^2, s^2 + 2s]. So a prefix is pruned
//   iff [s^2, s^2 + 2s] contains no 0/1-digit integer (exact test on base-k digit arrays).
// Join: when m = MS, x = s k^MS + u with u < k^MS and x mod k^JL = (s mod k^(JL-MS)) k^MS + u must lie in R:
//   so the candidates are the r in R with r div k^MS = s mod k^(JL-MS), u = r mod k^MS. Each is checked exactly
//   (256-bit square, all digits).
// Usage: mitm01 k D JL MS [H s e]    (optional: only depth-H top subtrees with index in [s,e), "CK" lines)
// Requirements (checked): k^D < 2^126, k^(JL+1) < 2^63, MS <= JL, D > MS.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned __int128 u128;
typedef unsigned long long u64;
typedef unsigned int u32;
typedef unsigned char u8;

static u64 K; static int D, JL, MS;
static u64 PW[64];
static u64 *R; static u64 NR, NRCAP; static u32 *DIR; static u64 NV;
static u128 KOINV; static int KE;
static u64 nsol, njoin, ncand, ntop;
static int SPLH = -1; static u64 SPL_S, SPL_E, spl_idx;
#define TBL 200000
static u8 TMOD[TBL]; static u32 TDIV[TBL];  // w mod K, w div K for w < TBL

// ---------- low side (as sq01) ----------
static u64 G, MG, BINV;
static u64 gcd64(u64 a, u64 b) { while (b) { u64 t = a % b; a = b; b = t; } return a; }
static u64 invmod(u64 a, u64 m) {
  if (m == 1) return 0;
  __int128 t = 0, nt = 1, r = m, nr = a % m;
  while (nr) { __int128 q = r / nr, tmp; tmp = t - q * nt; t = nt; nt = tmp; tmp = r - q * nr; r = nr; nr = tmp; }
  if (t < 0) t += m;
  return (u64)t;
}
static inline u128 divexact_k(u128 s) { return (s >> KE) * KOINV; }
static void low_dfs(int j, u128 r, u128 q) {
  if (j == JL) {
    if (NR == NRCAP) { NRCAP = NRCAP ? 2 * NRCAP : 1 << 20; R = realloc(R, NRCAP * sizeof(u64)); if (!R) { fprintf(stderr, "oom\n"); exit(3); } }
    R[NR++] = (u64)r; return;
  }
  u64 a = (u64)(q % K);
  for (u64 d = 0; d <= 1; d++) {
    u64 c = d >= a ? d - a : d + K - a, t0;
    if (G == 1) t0 = (c * BINV) % MG; else { if (c % G) continue; t0 = ((c / G) * BINV) % MG; }
    for (u64 t = t0; t < K; t += MG) {
      u128 s = q + 2 * (u128)t * r + (u128)t * t * PW[j] - d;
      low_dfs(j + 1, r + (u128)t * PW[j], divexact_k(s));
    }
  }
}
static int cmpu(const void *a, const void *b) { u64 x = *(const u64 *)a, y = *(const u64 *)b; return x < y ? -1 : x > y; }

// ---------- exact check of x^2 ----------
static void report(u128 r) {
  nsol++;
  char buf[64]; int i = 63; buf[i] = 0; u128 v = r; if (!v) buf[--i] = '0'; while (v) { buf[--i] = '0' + (int)(v % 10); v /= 10; }
  printf("SOL k=%llu x=%s S=[", (unsigned long long)K, buf + i);
  int rd[130], nr = 0; u128 t = r; while (t) { rd[nr++] = (int)(t % K); t /= K; }
  int len = 2 * nr + 2; u64 *acc = calloc(len, sizeof(u64));
  for (int a = 0; a < nr; a++) for (int b = 0; b < nr; b++) acc[a + b] += (u64)rd[a] * rd[b];
  u64 carry = 0; int first = 1, bad = 0;
  for (int a = 0; a < len; a++) { u64 w = acc[a] + carry; u64 d = w % K; carry = w / K;
    if (d > 1) bad = 1;
    if (d == 1) { printf(first ? "%d" : ",%d", a); first = 0; } }
  if (carry) bad = 1;
  free(acc);
  printf("]%s\n", bad ? " RECHECK_FAIL" : "");
  fflush(stdout);
}
static u64 CHB; static int CHC;  // CHB = K^CHC < 2^64 largest
static int check_x(u128 x) {
  // quick test of digit JL via (x mod K^(JL+1))^2 mod K^(JL+1)
  u64 M = PW[JL + 1];
  u64 xm = (u64)(x % M);
  u128 sq = (u128)xm * xm % M;
  if ((u64)(sq / PW[JL]) > 1) return 0;
  // full: 256-bit square, then base-K digits via chunks of CHC digits
  u64 x0 = (u64)x, x1 = (u64)(x >> 64);
  u128 p00 = (u128)x0 * x0, p01 = (u128)x0 * x1, p11 = (u128)x1 * x1;
  u64 l[4];
  l[0] = (u64)p00;
  u128 mid = (p00 >> 64) + (u128)(u64)p01 * 2;  // careful: 2*p01 may exceed 128 bits; split
  // recompute properly: N = p00 + 2 p01 2^64 + p11 2^128
  {
    u128 c = (p00 >> 64);
    u128 t1 = (u128)(u64)p01 + (u128)(u64)p01 + c;   // low part of 2 p01 plus carry
    l[1] = (u64)t1;
    u128 c2 = t1 >> 64;
    u128 t2 = (u128)(u64)(p01 >> 64) + (u128)(u64)(p01 >> 64) + (u128)(u64)p11 + c2;
    l[2] = (u64)t2;
    u128 c3 = t2 >> 64;
    u128 t3 = (u128)(u64)(p11 >> 64) + c3;
    l[3] = (u64)t3;
    (void)mid;
  }
  int top = 3; while (top >= 0 && l[top] == 0) top--;
  while (top >= 0) {
    u128 rem = 0;
    for (int i = top; i >= 0; i--) { u128 cur = (rem << 64) | l[i]; l[i] = (u64)(cur / CHB); rem = cur % CHB; }
    u64 ch = (u64)rem;
    for (int i = 0; i < CHC; i++) { if (ch % K > 1) return 0; ch /= K; }
    while (top >= 0 && l[top] == 0) top--;
  }
  return 1;
}

// ---------- top side ----------
#define MAXL 140
static u8 SD[MAXL][MAXL], YD[MAXL][MAXL];  // per depth: digits of s (len h), s^2 (len 2h)
static u128 SV[MAXL];

// is there a 0/1-digit integer in [Y, Y + T] (Y digits y[0..L-1], T digits t[0..LT-1])?
static int interval_ok(const u8 *y, int L, const u8 *t, int LT) {
  int p = -1;
  for (int i = L - 1; i >= 0; i--) if (y[i] >= 2) { p = i; break; }
  if (p < 0) return 1;
  int q = p + 1; while (q < L && y[q] != 0) q++;   // lowest zero above p (q = L: virtual)
  // diff = K^q - (Y mod K^q), digits 0..q-1 (Y mod K^q > 0 since y[p] >= 2)
  static u8 df[MAXL + 2];
  int carry = 1;
  for (int i = 0; i < q; i++) { int v = (int)(K - 1 - y[i]) + carry; if (v >= (int)K) { v -= K; carry = 1; } else carry = 0; df[i] = (u8)v; }
  // (carry must be 0 here since Y mod K^q > 0)
  // compare diff (q digits) <= T (LT digits)
  int ld = q; while (ld > 0 && df[ld - 1] == 0) ld--;
  int lt = LT; while (lt > 0 && t[lt - 1] == 0) lt--;
  if (ld != lt) return ld < lt;
  for (int i = ld - 1; i >= 0; i--) if (df[i] != t[i]) return df[i] < t[i];
  return 1;
}

static void join(u128 s) {
  njoin++;
  u64 v = (u64)(s % NV);
  for (u32 i = DIR[v]; i < DIR[v + 1]; i++) {
    u64 u = R[i] % PW[MS];
    u128 x = s * PW[MS] + u;
    ncand++;
    if (x >= 2 && check_x(x)) report(x);
  }
}

static void top(int h) {   // h digits fixed in SD[h], YD[h] (len 2h), SV[h]
  ntop++;
  int m = D - h;
  if (m == MS) { join(SV[h]); return; }
  if (h == SPLH) {
    u64 idx = spl_idx++;
    if (idx < SPL_S || idx >= SPL_E) return;
  }
  u8 *sd = SD[h], *yd = YD[h];
  u8 *sd2 = SD[h + 1], *yd2 = YD[h + 1];
  static u8 t2[MAXL];
  for (u64 e = 0; e < K; e++) {
    // s' = K s + e
    sd2[0] = (u8)e; memcpy(sd2 + 1, sd, h);
    // Y' = K^2 Y + 2 e K s + e^2  (length 2h+2)
    int L = 2 * h + 2;
    yd2[0] = 0; yd2[1] = 0; memcpy(yd2 + 2, yd, 2 * h);
    // add 2e*s at offset 1
    // all intermediate w below are < 2K^2 + 4K <= TBL (checked in main), so table lookups replace % and /
    u32 carry = 0; u32 e2 = 2 * (u32)e;
    for (int i = 0; i < h; i++) { u32 w = yd2[i + 1] + e2 * sd[i] + carry; yd2[i + 1] = TMOD[w]; carry = TDIV[w]; }
    for (int i = h + 1; carry && i < L; i++) { u32 w = yd2[i] + carry; yd2[i] = TMOD[w]; carry = TDIV[w]; }
    // add e^2 at offset 0
    carry = (u32)(e * e);
    for (int i = 0; carry && i < L; i++) { u32 w = yd2[i] + carry; yd2[i] = TMOD[w]; carry = TDIV[w]; }
    if (carry) { fprintf(stderr, "Y overflow\n"); exit(4); }
    // T = 2 s'
    carry = 0;
    for (int i = 0; i <= h; i++) { u32 w = 2 * (u32)sd2[i] + carry; t2[i] = TMOD[w]; carry = TDIV[w]; }
    t2[h + 1] = (u8)carry;
    if (!interval_ok(yd2, L, t2, h + 2)) continue;
    SV[h + 1] = SV[h] * K + e;
    top(h + 1);
  }
  if (h == SPLH) {
    printf("CK k=%llu D=%d H=%d idx=%llu sols=%llu\n", (unsigned long long)K, D, h, (unsigned long long)(spl_idx - 1),
           (unsigned long long)nsol);
    fflush(stdout);
  }
}

int main(int argc, char **argv) {
  if (argc < 5) { fprintf(stderr, "usage: mitm01 k D JL MS [H s e]\n"); return 2; }
  K = strtoull(argv[1], 0, 10); D = atoi(argv[2]); JL = atoi(argv[3]); MS = atoi(argv[4]);
  if (argc >= 8) { SPLH = atoi(argv[5]); SPL_S = strtoull(argv[6], 0, 10); SPL_E = strtoull(argv[7], 0, 10); }
  if (K < 3 || K > 200 || MS > JL || D <= MS || D >= MAXL / 2 - 2 || MS < 0) { fprintf(stderr, "bad args\n"); return 2; }
  if (SPLH >= D - MS) { fprintf(stderr, "need H < D - MS\n"); return 2; }
  PW[0] = 1;
  for (int i = 1; i <= JL + 1; i++) { if (PW[i - 1] > ((1ULL << 63) - 1) / K) { fprintf(stderr, "k^(JL+1) too big\n"); return 2; } PW[i] = PW[i - 1] * K; }
  { u128 p = 1; for (int i = 0; i < D; i++) { if (p > (((u128)1) << 126) / K) { fprintf(stderr, "k^D too big\n"); return 2; } p *= K; } }
  if (2 * K * K + 4 * K >= TBL) { fprintf(stderr, "K too large for tables\n"); return 2; }
  for (u32 w = 0; w < TBL; w++) { TMOD[w] = (u8)(w % K); TDIV[w] = (u32)(w / K); }
  CHB = 1; CHC = 0; while (CHB <= (~0ULL) / K) { CHB *= K; CHC++; }
  u64 ko = K; KE = 0; while (!(ko & 1)) { ko >>= 1; KE++; }
  u128 inv = ko; for (int i = 0; i < 8; i++) inv *= (u128)2 - (u128)ko * inv;
  KOINV = inv;
  // low side
  for (u64 r0 = 1; r0 < K; r0++) {
    if ((r0 * r0) % K != 1) continue;
    u64 b = (2 * r0) % K;
    G = gcd64(b, K); MG = K / G; BINV = invmod((b / G) % MG, MG);
    if (JL == 1) { if (NR == NRCAP) { NRCAP = NRCAP ? 2 * NRCAP : 1024; R = realloc(R, NRCAP * 8); } R[NR++] = r0; continue; }
    low_dfs(1, r0, ((u128)r0 * r0 - 1) / K);
  }
  qsort(R, NR, sizeof(u64), cmpu);
  NV = PW[JL - MS];
  DIR = malloc((NV + 1) * sizeof(u32));
  if (!DIR || NR >= 0xffffffffULL) { fprintf(stderr, "oom/dir\n"); return 3; }
  { u64 i = 0; for (u64 v = 0; v <= NV; v++) { while (i < NR && R[i] / PW[MS] < v) i++; DIR[v] = (u32)i; } }
  fprintf(stderr, "low side: JL=%d |R|=%llu NV=%llu\n", JL, (unsigned long long)NR, (unsigned long long)NV);
  // top side
  SV[0] = 0;
  top(0);
  printf("DONE mitm k=%llu D=%d JL=%d MS=%d sols=%llu topnodes=%llu joins=%llu cands=%llu%s", (unsigned long long)K, D, JL, MS,
         (unsigned long long)nsol, (unsigned long long)ntop, (unsigned long long)njoin, (unsigned long long)ncand,
         SPLH >= 0 ? " (split range)" : "");
  if (SPLH >= 0) printf(" depthH_nodes=%llu", (unsigned long long)spl_idx);
  printf("\n");
  return 0;
}
