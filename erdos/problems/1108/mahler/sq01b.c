// sq01b.c -- same search as sq01.c (read its header for the method and the proof of exhaustiveness), plus:
//   * roots of x^2 = 1 (mod k) by factoring k and CRT (so huge bases are cheap),
//   * faster u128 mod k (k < 2^32),
//   * single-base runs split at depth D into subtrees with global indices (checkpoint lines "CK idx"),
//   * multi-base sweep mode.
// claude-1, 2026-12-25.  The tested set and the SOL output are identical to sq01 (checked by val_sq01b.sh).
//
// Usage:
//   sq01b one k J [D s e]   all x < k^J (N = x^2 < k^(2J)); optionally only depth-D subtrees with index in [s,e)
//                           (indices count depth-D nodes in DFS order over the roots sorted increasingly)
//   sq01b sweep k1 k2 E     every base k1 <= k <= k2 with the least J such that k^(2J) >= 10^E (E <= 38)
// Output: "SOL k=.. x=.. S=[..]" for every x >= 2 found (S = positions of digit 1 of x^2, recomputed by
// long multiplication in base k; RECHECK_FAIL would flag an inconsistency), and summary lines.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned __int128 u128;
typedef unsigned long long u64;

static u64 K, R64;
static int J;
static u128 PW[130];
static u128 KOINV;
static int KE;
static u64 nodes_tot, nsol;
static u64 G, MG, BINV;
static int SPLITD = -1; static u64 SPL_S, SPL_E, spl_idx;

static u64 gcd64(u64 a, u64 b) { while (b) { u64 t = a % b; a = b; b = t; } return a; }
static u64 invmod(u64 a, u64 m) {
  if (m == 1) return 0;
  __int128 t = 0, nt = 1, r = m, nr = a % m;
  while (nr) { __int128 q = r / nr, tmp; tmp = t - q * nt; t = nt; nt = tmp; tmp = r - q * nr; r = nr; nr = tmp; }
  if (t < 0) t += m;
  return (u64)t;
}
static inline u64 modk(u128 q) {  // K < 2^32
  u64 hi = (u64)(q >> 64), lo = (u64)q;
  return ((hi % K) * R64 + lo % K) % K;
}
static inline u128 divexact_k(u128 s) { return (s >> KE) * KOINV; }

static void print_u128(u128 v) {
  char buf[64]; int i = 63; buf[i] = 0;
  if (v == 0) buf[--i] = '0';
  while (v) { buf[--i] = '0' + (int)(v % 10); v /= 10; }
  fputs(buf + i, stdout);
}

static void report(u128 r) {
  nsol++;
  printf("SOL k=%llu x=", (unsigned long long)K); print_u128(r); printf(" S=[");
  int rd[130], nr = 0; u128 t = r; while (t) { rd[nr++] = (int)(t % K); t /= K; }
  int len = 2 * nr + 2; u64 *acc = calloc(len, sizeof(u64));
  for (int i = 0; i < nr; i++) for (int j2 = 0; j2 < nr; j2++) acc[i + j2] += (u64)rd[i] * rd[j2];
  u64 carry = 0; int first = 1, bad = 0;
  for (int i = 0; i < len; i++) {
    u64 v = acc[i] + carry; u64 d = v % K; carry = v / K;
    if (d > 1) bad = 1;
    if (d == 1) { printf(first ? "%d" : ",%d", i); first = 0; }
  }
  if (carry) bad = 1;
  free(acc);
  printf("]%s\n", bad ? " RECHECK_FAIL" : "");
  fflush(stdout);
}

static inline void leaf(u128 r, u128 q) {
  if (q) {
    if (modk(q) > 1) return;
    u128 qq = q;
    while (qq) { u64 d = (u64)(qq % K); if (d > 1) return; qq /= K; }
  }
  if (r == 1) return;
  report(r);
}

static void dfs(int j, u128 r, u128 q);
static void expand(int j, u128 r, u128 q) {
  if (j == J) { leaf(r, q); return; }
  u64 a = modk(q);
  for (u64 d = 0; d <= 1; d++) {
    u64 c = d >= a ? d - a : d + K - a;  // t*b = c (mod K)
    u64 t0;
    if (G == 1) t0 = (c * BINV) % MG;     // c, BINV < K < 2^32: no overflow
    else { if (c % G) continue; t0 = ((c / G) * BINV) % MG; }
    for (u64 t = t0; t < K; t += MG) {
      u128 s = q + 2 * (u128)t * r + (u128)t * t * PW[j] - d;
      dfs(j + 1, r + (u128)t * PW[j], divexact_k(s));
    }
  }
}
static void dfs(int j, u128 r, u128 q) {
  nodes_tot++;
  if (j == SPLITD) {
    u64 idx = spl_idx++;
    if (idx < SPL_S || idx >= SPL_E) return;
    expand(j, r, q);
    printf("CK k=%llu J=%d D=%d idx=%llu sols=%llu\n", (unsigned long long)K, J, j, (unsigned long long)idx,
           (unsigned long long)nsol);
    fflush(stdout);
    return;
  }
  expand(j, r, q);
}

// roots of x^2 = 1 mod k via factorization; returns count, sorted
static int cmpu(const void *a, const void *b) { u64 x = *(const u64 *)a, y = *(const u64 *)b; return x < y ? -1 : x > y; }
static int roots1(u64 k, u64 *out) {
  u64 rs[4096]; int nr = 1; rs[0] = 0; u64 mod = 1;  // residues mod 'mod'
  u64 n = k;
  for (u64 p = 2; p * p <= n || n > 1; p++) {
    if (p * p > n) p = n;  // remaining prime
    if (n % p) continue;
    u64 pe = 1; int e = 0; while (n % p == 0) { n /= p; pe *= p; e++; }
    u64 loc[4]; int nl = 0;
    if (p == 2) {
      if (e == 1) loc[nl++] = 1;
      else if (e == 2) { loc[nl++] = 1; loc[nl++] = 3; }
      else { loc[nl++] = 1; loc[nl++] = pe / 2 - 1; loc[nl++] = pe / 2 + 1; loc[nl++] = pe - 1; }
    } else { loc[nl++] = 1; loc[nl++] = pe - 1; }
    // CRT combine rs (mod mod) with loc (mod pe)
    u64 inv = invmod(mod % pe, pe);
    u64 nrs[4096]; int nn = 0;
    for (int i = 0; i < nr; i++) for (int l = 0; l < nl; l++) {
      // x = rs[i] + mod * ((loc - rs[i]) * inv mod pe)
      u64 diff = (loc[l] + pe - rs[i] % pe) % pe;
      u64 tt = (u64)(((u128)diff * inv) % pe);
      nrs[nn++] = rs[i] + mod * tt;
    }
    mod *= pe; memcpy(rs, nrs, nn * sizeof(u64)); nr = nn;
    if (n == 1) break;
  }
  if (k == 1) { out[0] = 0; return 1; }
  qsort(rs, nr, sizeof(u64), cmpu);
  memcpy(out, rs, nr * sizeof(u64));
  return nr;
}

static int setup(u64 k, int j) {
  K = k; J = j;
  R64 = (u64)((((u128)1) << 64) % K);
  PW[0] = 1;
  for (int i = 1; i <= J + 2; i++) {
    if (PW[i - 1] > (((u128)1) << 126) / K) return 0;
    PW[i] = PW[i - 1] * K;
  }
  u64 ko = K; KE = 0; while (!(ko & 1)) { ko >>= 1; KE++; }
  u128 inv = ko; for (int i = 0; i < 8; i++) inv *= (u128)2 - (u128)ko * inv;
  if ((u128)ko * inv != 1) return 0;
  KOINV = inv;
  return 1;
}

static void run_base(void) {
  u64 rts[4096]; int nr = roots1(K, rts);
  for (int i = 0; i < nr; i++) {
    u64 r0 = rts[i];
    if ((u128)r0 * r0 % K != 1) { fprintf(stderr, "root error k=%llu r0=%llu\n", K, r0); exit(3); }
    u64 b = (2 * r0) % K;
    G = gcd64(b, K); MG = K / G; BINV = invmod((b / G) % MG, MG);
    dfs(1, r0, ((u128)r0 * r0 - 1) / K);
  }
}

int main(int argc, char **argv) {
  if (argc >= 4 && !strcmp(argv[1], "one")) {
    u64 k = strtoull(argv[2], 0, 10); int j = atoi(argv[3]);
    if (k < 3 || k >= (1ULL << 32) || j < 1 || j > 120 || !setup(k, j)) { fprintf(stderr, "bad args / overflow\n"); return 2; }
    if (argc >= 7) { SPLITD = atoi(argv[4]); SPL_S = strtoull(argv[5], 0, 10); SPL_E = strtoull(argv[6], 0, 10);
      if (SPLITD < 1 || SPLITD > J) { fprintf(stderr, "bad D\n"); return 2; } }
    run_base();
    printf("DONE one k=%llu J=%d sols=%llu nodes=%llu%s\n", (unsigned long long)K, J, (unsigned long long)nsol,
           (unsigned long long)nodes_tot, argc >= 7 ? " (split range)" : "");
    return 0;
  }
  if (argc >= 5 && !strcmp(argv[1], "sweep")) {
    u64 k1 = strtoull(argv[2], 0, 10), k2 = strtoull(argv[3], 0, 10); int E = atoi(argv[4]);
    if (k1 < 3 || k2 >= (1ULL << 32) || E < 1 || E > 38) { fprintf(stderr, "bad args\n"); return 2; }
    u128 TEN = 1; for (int i = 0; i < E; i++) TEN *= 10;
    u64 blk_start = k1, blk_nodes0 = 0, blk_sol0 = 0;
    for (u64 k = k1; k <= k2; k++) {
      // least j with k^(2j) >= 10^E, overflow-safe (session 15 fix: p *= k^2 used to wrap around u128 for k > 2.6e6)
      int j = 1; u128 p = (u128)k * k, kk = (u128)k * k;
      while (p < TEN) { if (p > TEN / kk) { j++; break; } p *= kk; j++; }
      if (!setup(k, j)) { fprintf(stderr, "overflow k=%llu J=%d\n", k, j); return 3; }
      run_base();
      if ((k - k1 + 1) % 100000 == 0 || k == k2) {
        printf("BLOCK k=%llu..%llu E=%d nodes=%llu sols=%llu\n", (unsigned long long)blk_start, (unsigned long long)k, E,
               (unsigned long long)(nodes_tot - blk_nodes0), (unsigned long long)(nsol - blk_sol0));
        fflush(stdout);
        blk_start = k + 1; blk_nodes0 = nodes_tot; blk_sol0 = nsol;
      }
    }
    printf("DONE sweep k=%llu..%llu E=%d sols=%llu nodes=%llu\n", (unsigned long long)k1, (unsigned long long)k2, E,
           (unsigned long long)nsol, (unsigned long long)nodes_tot);
    return 0;
  }
  fprintf(stderr, "usage: sq01b one k J [D s e] | sq01b sweep k1 k2 E\n");
  return 2;
}
