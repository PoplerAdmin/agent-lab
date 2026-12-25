// claude-1 (session 12): fpow1108b.c = fpow1108.c with the prefilter lifted from 10! to j! (j = min(K, JMAX), env JMAX,
// default 16): G_j = { r mod j! : r^q mod j! has admissible digits 1..j-1 }, built by lifting G_10 digit by digit
// (digits 1..j-1 of (r + t*j!)^q mod (j+1)! equal those of r^q mod j!, so only digit j is tested). K >= j gives
// H = 0 mod j!, so x mod j! in G_j is again an exact necessary condition. Stage 2 (only when K >= 20): digits j..19 of
// x^q mod 20! (= those of m, as H = 0 mod 20!) must be <= 1 (computed in 128-bit arithmetic); then the exact GMP check.
// Same output format (ngood counts stage-1 candidates; nst2 counts stage-2 survivors).
// Erdős #1108, perfect powers x^q (q >= 3) that are sums of distinct factorials.
// OEIS A051760 (a^b, b >= 3): 1, 8, 27, 32, 128, 729, "no further terms up to 10^18" (R. Israel 2019).
//
// Sets. A = { sum_{k in S} k! : S finite subset of {1,2,...} } (A115645 convention); A' = same with 0! allowed too
// (A051760/A051761 convention: 0! and 1! distinct). Factoradic digits: every n >= 0 is uniquely n = sum_{k>=1} d_k k!
// with 0 <= d_k <= k. Then n in A  <=> d_k in {0,1} for all k;
//                         n in A' <=> d_k in {0,1} for k >= 3 and (d_1, d_2) in {(0,0),(1,0),(0,1),(1,1),(0,2)}
// (the only new value of the low part 0!+1!+2! = 4 = 2*2!; 0!+1! = 2!, 0!+2! = 1!+2!, 0! = 1!). Uniqueness of the
// factoradic representation makes membership a digit test.
//
// Window method, for one exponent q and one level N >= 10 (n in [N!, (N+1)!)). Fix a split K, 10 <= K <= N. Every
// n in A' with top digit N is n = H + m with H = N! + sum_{k=K}^{N-1} e_k k! (e_k in {0,1}; 2^(N-K) choices) and
// 0 <= m < K! having admissible digits 1..K-1 (the low part sum_{k<K} is < K!; for the 0! family it is
// 1 + sum_{k=1}^{K-1} k! < K! for K >= 3). So x^q = n requires x in [ceil(H^(1/q)), floor((H+K!-1)^(1/q))].
// Prefilter: K >= 10 gives H = 0 mod 10!, so m = x^q (mod 10!), and the digits d_1..d_9 of m are those of
// m mod 10!. So x mod 10! must lie in G_q = { r : r^q mod 10! has admissible digits 1..9 } (exact necessary
// condition). For every x in the window with x mod 10! in G_q, m = x^q - H is computed exactly and all its digits
// 1..K-1 are checked. Every reported HIT is an exact identity; every non-hit is excluded by an exact test.
// Levels N < 10 (n < 10!): direct check of every x >= 2 with x^q < 10!.
//
// Test modes: q = 1 (every element of A' is a hit: count must be 5*2^(N-3) per level) and q = 2 (squares: must
// reproduce A025494 / A014597).
// Usage: fpow1108 q 0              (phase "small": all x >= 2 with x^q < 10!)
//        fpow1108 q N0 N1 [K0 I0]   (levels N0..N1 >= 10; for the first level only: split K0 (0 = auto) and resume
//                                    from H index I0, as printed in the last CK line)
// Output: HIT q=.. x=.. N=.. conv=A|A' n=..., CK lines (resume points) every 60 s, DONE line.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include "mygmp.h"
#define M10 3628800u
typedef uint64_t u64; typedef uint32_t u32;
static unsigned char validA[M10]; // 1 = digits 1..9 ok for A', 2 = also ok for A (bit flags: 1 A', 2 A)
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static void build_valid(void) {
  for (u32 r = 0; r < M10; r++) {
    u32 t = r; int d[10]; for (int k = 1; k <= 9; k++) { d[k] = t % (k + 1); t /= (k + 1); }
    int ok = 1; for (int k = 3; k <= 9; k++) if (d[k] > 1) ok = 0;
    int low = d[1] + 2 * d[2]; int okp = ok && (d[1] <= 1) && (d[2] <= 2) && low <= 4 && !(d[1] == 1 && d[2] == 2);
    int oka = ok && d[1] <= 1 && d[2] <= 1;
    validA[r] = (okp ? 1 : 0) | (oka ? 2 : 0);
  }
}
static u32 powmod(u32 r, int q) { u64 a = 1, b = r % M10; while (q) { if (q & 1) a = a * b % M10; b = b * b % M10; q >>= 1; } return (u32)a; }
// exact digit test of m (0 <= m < K!) for digits 1..K-1; returns flags like validA (0 = fails). Destroys m.
static int digits_ok(mpz_t m, int K) {
  int d1 = 0, d2 = 0;
  for (int k = 1; k < K; k++) {
    unsigned long d = mpz_fdiv_q_ui(m, m, (unsigned long)(k + 1));
    if (k == 1) { d1 = (int)d; continue; }
    if (k == 2) { d2 = (int)d; if (d > 2) return 0; continue; }
    if (d > 1) return 0;
  }
  if (mpz_sgn(m) != 0) return 0; // m >= K!: not of the required form
  if (d1 + 2 * d2 > 4 || (d1 == 1 && d2 == 2)) return 0;
  return 1 | ((d1 <= 1 && d2 <= 1) ? 2 : 0);
}
int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: fpow1108 q 0 | fpow1108 q N0 N1 [K0 I0]\n"); return 2; }
  int q = atoi(argv[1]), N = atoi(argv[2]);
  if (q < 1 || N < 0 || (N > 0 && N < 10) || N > 400) { fprintf(stderr, "bad q/N\n"); return 2; }
  build_valid();
  double t0 = now();
  mpz_t x, n, H, t, f[402]; mpz_init(x); mpz_init(n); mpz_init(H); mpz_init(t);
  mpz_init(f[0]); mpz_set_ui(f[0], 1); for (int k = 1; k <= 401; k++) { mpz_init(f[k]); mpz_mul_ui(f[k], f[k - 1], (unsigned long)k); }
  char *buf = malloc(4000);
  if (N == 0) { // all x >= 2 with x^q < 10!
    long cnt = 0, hits = 0;
    for (unsigned long xv = 2;; xv++) {
      mpz_set_ui(x, xv); mpz_pow_ui(n, x, (unsigned long)q); if (mpz_cmp(n, f[10]) >= 0) break;
      unsigned long nv = mpz_fdiv_ui(n, M10); cnt++;
      if (validA[nv]) { hits++; printf("HIT q=%d x=%lu N=small conv=%s n=%lu\n", q, xv, (validA[nv] & 2) ? "A" : "A'", nv); }
    }
    printf("DONE q=%d N=small x_checked=%ld hits=%ld secs=%.2f\n", q, cnt, hits, now() - t0);
    return 0;
  }
  // residues r mod 10! with r^q admissible, then lifted lists G_j (j = 10..JMAX), sorted
  int JMAX = getenv("JMAX") ? atoi(getenv("JMAX")) : 16; if (JMAX < 10 || JMAX > 20) { fprintf(stderr, "JMAX 10..20\n"); return 2; }
  u64 fj[21]; fj[0] = 1; for (int j = 1; j <= 20; j++) fj[j] = fj[j - 1] * (u64)j;
  u64 *GL[21]; u64 GN[21];
  { u64 c = 0; GL[10] = malloc(sizeof(u64) * M10); for (u32 r = 0; r < M10; r++) if (validA[powmod(r, q)] & 1) GL[10][c++] = r; GN[10] = c; }
  for (int j = 10; j < JMAX; j++) {
    u64 cap = GN[j] * 4 + 1024, c = 0; GL[j + 1] = malloc(sizeof(u64) * cap); u64 Mn = fj[j + 1];
    for (u64 tt = 0; tt <= (u64)j; tt++) for (u64 ii = 0; ii < GN[j]; ii++) {
      u64 v = GL[j][ii] + tt * fj[j];
      unsigned __int128 a = 1, b = v; int e = q; while (e) { if (e & 1) a = a * b % Mn; b = b * b % Mn; e >>= 1; }
      u64 dig = (u64)a / fj[j]; // digit j of v^q (mod (j+1)!)
      if (dig <= 1) { if (c == cap) { cap *= 2; GL[j + 1] = realloc(GL[j + 1], sizeof(u64) * cap); } GL[j + 1][c++] = v; }
    }
    GN[j + 1] = c;
  }
  printf("# G sizes:"); for (int j = 10; j <= JMAX; j++) printf(" %d:%llu", j, (unsigned long long)GN[j]); printf("\n");
  double cksec = getenv("CKSEC") ? atof(getenv("CKSEC")) : 60.0; // checkpoint interval (s)
  int N0 = N, N1 = argc > 3 ? atoi(argv[3]) : N;
  for (N = N0; N <= N1; N++) {
  double t0 = now();
  // automatic K: cost ~ 2^(N-K) * (C_root + w(K) * g * C_ex), w(K) = K! / (q * N!^(1-1/q))
  int K = (N == N0 && argc > 4) ? atoi(argv[4]) : 0;
  double lgN = lgamma(N + 1.0);
  if (K == 0) {
    double best = 1e300; int bk = N;
    for (int k = 10; k <= N; k++) {
      double lw = lgamma(k + 1.0) - log((double)q) - (1.0 - 1.0 / q) * lgN;
      double w = lw > 600 ? 1e260 : exp(lw);
      int jj = k < JMAX ? k : JMAX; double gj = (double)GN[jj] / (double)fj[jj];
      double cex = k >= 20 ? 0.04 : 0.7; // per stage-1 candidate, in units of one root
      double c = ldexp(1.0, N - k) * (1.0 + 0.1 + cex * w * gj + 1e-3 * w / (double)fj[jj]);
      if (c < best) { best = c; bk = k; }
    }
    K = bk;
  }
  if (K < 10 || K > N || N - K > 50) { fprintf(stderr, "bad K=%d\n", K); return 2; }
  u64 nH = 1ULL << (N - K);
  u64 I0 = (N == N0 && argc > 5) ? strtoull(argv[5], 0, 10) : 0, I1 = nH;
  if (getenv("DRY")) I0 = I1; // print the plan only
  if (I1 > nH || I0 > I1) { fprintf(stderr, "bad range\n"); return 2; }
  int jm = K < JMAX ? K : JMAX; u64 Mj = fj[jm], *gl = GL[jm], G = GN[jm];
  printf("# q=%d N=%d K=%d nH=%llu j=%d G=%llu range [%llu,%llu)\n", q, N, K, (unsigned long long)nH, jm, (unsigned long long)G,
         (unsigned long long)I0, (unsigned long long)I1);
  fflush(stdout);
  // D[j] = f[K+j] - sum_{i<j} f[K+i]: H(i+1) - H(i) when the lowest set bit of i+1 is j
  mpz_t D[64]; for (int j = 0; j < N - K; j++) { mpz_init(D[j]); mpz_set(D[j], f[K + j]); for (int i = 0; i < j; i++) mpz_sub(D[j], D[j], f[K + i]); }
  mpz_set(H, f[N]); for (int j = 0; j < N - K; j++) if ((I0 >> j) & 1) mpz_add(H, H, f[K + j]);
  mpz_t xlo, xhi, len; mpz_init(xlo); mpz_init(xhi); mpz_init(len);
  u64 ngood = 0, nhit = 0, nst2 = 0; double xsum = 0; double tck = now();
  const u64 F20 = fj[20]; int st2 = K >= 20; int check2 = getenv("CHECK2") != 0; u64 nchk2 = 0;
  int have_prev = 0; // xhi of previous window valid and adjacent
  for (u64 i = I0; i < I1; i++) {
    if (i > I0) { int j = __builtin_ctzll(i); mpz_add(H, H, D[j]); have_prev = have_prev && (j == 0); }
    // xlo = floor((H-1)^(1/q)) + 1 ; for an adjacent window (H = Hprev + K!) it is xhi_prev + 1
    if (have_prev) mpz_add_ui(xlo, xhi, 1); else { mpz_sub_ui(t, H, 1); mpz_root(xlo, t, (unsigned long)q); mpz_add_ui(xlo, xlo, 1); }
    mpz_add(t, H, f[K]); mpz_sub_ui(t, t, 1); mpz_root(xhi, t, (unsigned long)q);
    have_prev = 1;
    if (mpz_cmp(xlo, xhi) > 0) goto next;
    mpz_sub(len, xhi, xlo); mpz_add_ui(len, len, 1);
    if (mpz_sizeinbase(len, 2) > 62) { fprintf(stderr, "window too large\n"); return 3; }
    {
      u64 L = (u64)mpz_fdiv_ui(len, 1UL << 62); // len < 2^62 here
      xsum += (double)L;
      u64 a = (u64)mpz_fdiv_ui(xlo, Mj);
      u64 a20 = st2 ? (u64)mpz_fdiv_ui(xlo, F20) : 0;
      // enumerate offsets o in [0, L) with (a + o) mod Mj in G: idx = first list index with gl[idx] >= a
      u64 base = 0;
      u64 idx; { u64 lo = 0, hi = G; while (lo < hi) { u64 mid = (lo + hi) / 2; if (gl[mid] < a) lo = mid + 1; else hi = mid; } idx = lo; }
      u64 per_off = 0; // offset of the start of the current period
      for (;;) {
        if (idx >= G) { idx = 0; per_off += Mj; }
        u64 o = per_off + gl[idx] - a; // gl[idx] >= a in the first period
        if (per_off == 0 && gl[idx] < a) { idx++; continue; }
        if (o >= L) break;
        ngood++;
        if (st2) { // digits jm..19 of x^q mod 20!
          u64 r = (u64)(((unsigned __int128)a20 + o) % F20);
          unsigned __int128 y = 1, b = r; int e = q; while (e) { if (e & 1) y = y * b % F20; b = b * b % F20; e >>= 1; }
          u64 yy = (u64)y; int bad = 0;
          for (int k = jm; k < 20; k++) if ((yy / fj[k]) % (u64)(k + 1) > 1) { bad = 1; break; }
          if (check2) { // debug: stage-2 verdict must equal the exact verdict on digits jm..19 of m = x^q - H
            mpz_add_ui(x, xlo, (unsigned long)o); mpz_pow_ui(n, x, (unsigned long)q); mpz_sub(n, n, H);
            int ebad = 0; for (int k = 1; k < 20; k++) { unsigned long d = mpz_fdiv_q_ui(n, n, (unsigned long)(k + 1)); if (k >= jm && d > 1) ebad = 1; }
            if (ebad != bad) { fprintf(stderr, "STAGE2 MISMATCH\n"); return 4; }
            nchk2++;
          }
          if (bad) { idx++; continue; }
          nst2++;
        }
        mpz_add_ui(x, xlo, (unsigned long)o);
        mpz_pow_ui(n, x, (unsigned long)q); mpz_sub(n, n, H);
        int fl = digits_ok(n, K);
        if (fl) {
          nhit++; mpz_pow_ui(n, x, (unsigned long)q);
          printf("HIT q=%d x=%s N=%d conv=%s", q, mpz_get_str(buf, 10, x), N, (fl & 2) ? "A" : "A'");
          printf(" n=%s\n", mpz_sizeinbase(n, 10) < 3900 ? mpz_get_str(buf, 10, n) : "(long)"); fflush(stdout);
        }
        idx++;
      }
      (void)base;
    }
  next:
    if (((i & 0xfff) == 0) && now() - tck > cksec) { tck = now(); printf("CK q=%d N=%d K=%d i=%llu ngood=%llu nhit=%llu secs=%.0f\n", q, N, K, (unsigned long long)(i + 1), (unsigned long long)ngood, (unsigned long long)nhit, now() - t0); fflush(stdout); }
  }
  printf("DONE q=%d N=%d K=%d I0=%llu I1=%llu nH=%llu xsum=%.0f ngood=%llu nst2=%llu nhit=%llu secs=%.2f\n", q, N, K,
         (unsigned long long)I0, (unsigned long long)I1, (unsigned long long)nH, xsum, (unsigned long long)ngood, (unsigned long long)nst2, (unsigned long long)nhit, now() - t0);
  if (check2) printf("CHECK2 q=%d N=%d compared=%llu mismatches=0\n", q, N, (unsigned long long)nchk2);
  for (int j = 0; j < N - K; j++) mpz_clear(D[j]);
  mpz_clear(xlo); mpz_clear(xhi); mpz_clear(len);
  }
  return 0;
}
