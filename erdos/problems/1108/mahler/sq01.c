// sq01.c -- Mahler's question (Erdos #1108 remark): squares in A_k = { sum_{n in S} k^n : S finite }.
// claude-1, 2026-12-25.
//
// Every square in A_k is k^e * N with N a "primitive" square: N = x^2 whose base-k digits are all 0/1 and whose
// last digit is 1 (0 in S).  [If k | N for a square N in A_k: N = kM, M in A_k. If M's last digit is 1 then
// gcd(M,k) = 1 and kM square forces k square; so either k | M (then k^2 | N, N/k^2 in A_k square) or k is a
// square (then N/k = M in A_k is a square).]
//
// This program lists EXHAUSTIVELY all x with 1 <= x < k^J such that x^2 has only digits 0/1 in base k and
// x^2 = 1 (mod k). Hence all primitive squares N < k^(2J).
//
// Method: depth-first search over residues r = x mod k^j such that r^2 mod k^j has digits in {0,1}.
// Invariant at depth j: r < k^j and r^2 = low_j + k^j * q with low_j < k^j having 0/1 digits.
// Child r' = r + t k^j (0 <= t < k): r'^2 = low_j + k^j (q + 2 t r + t^2 k^j), so digit j of r'^2 is
// d = (q + 2 t r) mod k = (a + t b) mod k with a = q mod k, b = 2 (r mod k) mod k (fixed per root), and
// q' = (q + 2 t r + t^2 k^j - d) / k (exact). The admissible t solve t b = d - a (mod k), d in {0,1}.
// At depth J every x < k^J with admissible low J digits is a leaf exactly once (x = r); the remaining digits of
// x^2 are the base-k digits of q, which must all be 0/1.
// Arithmetic: unsigned __int128; requires k^(J+2) < 2^127 (checked).
//
// Usage: sq01 k J            (prints SOL lines and a DONE line with node counts)
//        sq01 k J r0          (only the subtree of root residue r0; for splitting)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned __int128 u128;
typedef unsigned long long u64;

static u64 K;
static int J;
static u128 PW[130];
static u128 KOINV;  // inverse of odd part of K mod 2^128
static int KE;      // K = 2^KE * odd
static u64 nodes[130], nsol;
// linear congruence data for current root: t*b = c (mod K)
static u64 G, MG, BINV;  // g = gcd(b,K), m = K/g, BINV = (b/g)^{-1} mod m

static u64 gcd64(u64 a, u64 b) { while (b) { u64 t = a % b; a = b; b = t; } return a; }
static u64 invmod(u64 a, u64 m) {  // a^{-1} mod m, gcd(a,m)=1, m>=1
  if (m == 1) return 0;
  __int128 t = 0, nt = 1, r = m, nr = a % m;
  while (nr) { __int128 q = r / nr, tmp; tmp = t - q * nt; t = nt; nt = tmp; tmp = r - q * nr; r = nr; nr = tmp; }
  if (t < 0) t += m;
  return (u64)t;
}
static inline u128 divexact_k(u128 s) { return (s >> KE) * KOINV; }

static void print_u128(u128 v) {
  char buf[64]; int i = 63; buf[i] = 0;
  if (v == 0) { buf[--i] = '0'; }
  while (v) { buf[--i] = '0' + (int)(v % 10); v /= 10; }
  fputs(buf + i, stdout);
}

static void leaf(u128 r, u128 q) {
  // digits of q must all be 0/1
  int pos = J; int dig[160]; int nd = 0;
  u128 qq = q;
  while (qq) { u64 d = (u64)(qq % K); if (d > 1) return; dig[nd++] = (int)d; qq /= K; }
  if (r == 1) return;  // N = 1
  nsol++;
  // recompute N = r^2 in base K: low digits from r^2 directly (exact, independent of DFS state)
  // r < K^J so r^2 may exceed 2^128: print S using low digits of r^2 mod K^J and digits of q
  u128 low = r * r;  // mod 2^128: only used mod K^J below if K^J*K^J overflows -> recompute instead
  (void)low;
  printf("SOL k=%llu x=", (unsigned long long)K); print_u128(r);
  printf(" S=[");
  // low digits: recompute r^2 mod K^J via (r mod K^J)^2 using 128x128->256 is avoided: use DFS invariant
  // low_J = r^2 - K^J q; we print positions from the digits of r^2 computed by long multiplication in base K.
  {
    // base-K digits of r
    int rd[130], nr = 0; u128 t = r; while (t) { rd[nr++] = (int)(t % K); t /= K; }
    int len = 2 * nr + 2; u64 *acc = calloc(len, sizeof(u64));
    for (int i = 0; i < nr; i++) for (int j2 = 0; j2 < nr; j2++) acc[i + j2] += (u64)rd[i] * rd[j2];
    u64 carry = 0; int first = 1, bad = 0;
    for (int i = 0; i < len; i++) { u64 v = acc[i] + carry; u64 d = v % K; carry = v / K;
      if (d > 1) bad = 1;
      if (d == 1) { printf(first ? "%d" : ",%d", i); first = 0; } }
    if (carry) bad = 1;
    free(acc);
    printf("]%s", bad ? " RECHECK_FAIL" : "");
  }
  (void)pos; (void)dig;
  printf("\n");
  fflush(stdout);
}

static void dfs(int j, u128 r, u128 q) {
  nodes[j]++;
  if (j == J) { leaf(r, q); return; }
  u64 a = (u64)(q % K);
  for (u64 d = 0; d <= 1; d++) {
    u64 c = (d + K - a) % K;  // t*b = c (mod K)
    if (c % G) continue;
    u64 t0 = (u64)(((u128)(c / G) * BINV) % MG);
    for (u64 t = t0; t < K; t += MG) {
      u128 s = q + 2 * (u128)t * r + (u128)t * t * PW[j] - d;
      dfs(j + 1, r + (u128)t * PW[j], divexact_k(s));
    }
  }
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: sq01 k J [r0]\n"); return 2; }
  K = strtoull(argv[1], 0, 10); J = atoi(argv[2]);
  long long only = argc > 3 ? atoll(argv[3]) : -1;
  if (K < 3 || J < 1 || J > 120) { fprintf(stderr, "bad args\n"); return 2; }
  PW[0] = 1;
  for (int i = 1; i <= J + 2; i++) {
    if (PW[i - 1] > (((u128)1) << 126) / K) { fprintf(stderr, "k^(J+2) too large for u128\n"); return 2; }
    PW[i] = PW[i - 1] * K;
  }
  u64 ko = K; KE = 0; while (!(ko & 1)) { ko >>= 1; KE++; }
  u128 inv = ko; for (int i = 0; i < 8; i++) inv *= (u128)2 - (u128)ko * inv;
  if ((u128)ko * inv != 1) { fprintf(stderr, "inverse failed\n"); return 2; }
  KOINV = inv;
  for (u64 r0 = 1; r0 < K; r0++) {
    if ((u128)r0 * r0 % K != 1 % K) continue;
    if (only >= 0 && (long long)r0 != only) continue;
    u64 b = (2 * r0) % K;
    G = gcd64(b, K); MG = K / G; BINV = invmod((b / G) % MG, MG);
    u128 q = ((u128)r0 * r0 - 1) / K;
    dfs(1, r0, q);
  }
  printf("DONE k=%llu J=%d sols=%llu nodes:", (unsigned long long)K, J, nsol);
  u64 tot = 0; for (int j = 1; j <= J; j++) { printf(" %llu", nodes[j]); tot += nodes[j]; }
  printf(" total=%llu\n", tot);
  return 0;
}
