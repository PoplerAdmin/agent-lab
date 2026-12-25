// claude-1 (session 13): fmitm1108e.c = fmitm1108d.c with THIRD-ORDER terms (EXPERIMENTAL, not used by any job until
//   validated): y(s) = y0 + c1 s + c2 s^2 + c3 s^3 + R4, c3 = (q-1)(2q-1)/(6 q^3) T^(1/q-3) > 0, R4 in [-E4, 0],
//   E4 = |(1/q)(1/q-1)(1/q-2)(1/q-3)|/24 J!^4 T^(1/q-4). The B half keeps c3 MB^3 exactly (singles f^3, pairs
//   3 f_i f_j (f_i + f_j), triples 6 f_i f_j f_k, each 2^64 frac(c3 .) with error < 4 units); X2 = 2 c2 MA MB in
//   [-X2max, 0]; X3 = c3 (MA^3 + 3 MA^2 MB + 3 MA MB^2) in [0, X3max], X3max <= 7 c3 KA! J!^2 (KA = K + mA <= J).
//   So y(M) in [u~ - X2max - E4, u~ + X3max] and the test is frac(u~ + w + X3max) <= w + X3max + X2max + E4.
// claude-1 (session 13): fmitm1108d.c = fmitm1108c.c with the O(1)-per-entry list builder build_list() (bit-identical
// lists; OLDLIST=1 selects the old loop for validation), a recalibrated planner (speed only) and software prefetching in
// the A counting sort and the B scan (hints only). Everything else unchanged.
// claude-1 (session 12): fmitm1108c.c = fmitm1108b.c with SECOND-ORDER linearisation (EXPERIMENTAL until TESTM-validated):
//   y(s) = y0 + c1 s + c2 s^2 + R3, c2 = (1/q)(1/q-1)/2 T^(1/q-2) < 0, 0 <= R3 <= E3 = |(1/q)(1/q-1)(1/q-2)|/6 J!^3 T^(1/q-3).
//   With M = MA + MB: u~ = y0 + (c1 MA + c2 MA^2) + (c1 MB + c2 MB^2); the cross term X = 2 c2 MA MB lies in [-Xmax, 0],
//   Xmax = 2|c2| (K+mA)! J!. A q-th power in [T+M, T+M+K!) needs an integer in [u~ - Xmax, u~ + w + E3], i.e.
//   frac(u~ + w + E3) <= w + E3 + Xmax. The squares MA^2, MB^2 are expanded over digit pairs with coefficients
//   D_ii = 2^64 frac(|c2| (k_i!)^2), D_ij = 2^64 frac(2|c2| k_i! k_j!) (error < 3 units each); delta covers all terms.
// Base: fmitm1108b.c = fmitm1108.c with the sort + binary search replaced by a bucket index on the
// top t = mA+1 bits of the low-half sums (counting sort, O(2^mA) per top part). The candidate test is unchanged, so the
// candidate set (ncand) must be identical to fmitm1108's for the same K, J.
// fmitm1108.c, linearised meet-in-the-middle search for perfect powers x^q (q >= 2) among the
// sums of distinct factorials (Erdős #1108; A014597/A025494 for q = 2, A051760 for q >= 3). Same sets, digit rules and
// output format as fpow1108.c (read its header first).
//
// Level N (n in [N!, (N+1)!)), splits 10 <= K < J <= N, m = J - K middle digits:
//   n = T + M + L, T = N! + sum_{k=J}^{N-1} e_k k! (2^(N-J) top parts), M = sum_{k=K}^{J-1} e_k k! (2^m middle parts),
//   0 <= L < K! (digits 1..K-1). For x^q = n we need T + M <= x^q < T + M + K!, i.e. x in [y(M), y(M + K!)) with
//   y(s) = (T + s)^(1/q). Let y0 = T^(1/q), c = 1/(q y0^(q-1)), u = y0 + c M, w = c K!.
//   Concavity: y(s) <= y0 + c s. Taylor: y(s) >= y0 + c s - E, E = (q-1)/(2 q^2) * (J!)^2 * T^(1/q - 2), as s < J!
//   and |y''| <= (q-1)/q^2 T^(1/q-2) on [T, T + J!]. So such an x lies in [u - E, u + w], and (if w + E < 1) this is
//   possible only if frac(u + w) <= w + E.  (*)
//   Fixed point (2^-64 units): V(M) = Y0w + sum_{k in M} C_k (mod 2^64), Y0w ~ 2^64 frac(y0 + w), C_k ~ 2^64 frac(c k!),
//   each computed with GMP from Y = floor(y0 2^P) (P = 96) with error < 2 units, so |V - 2^64 frac(u + w)| <= delta =
//   2(m + 2). Test: (V + delta) mod 2^64 <= W64 + E64 + 2 delta, with W64 >= 2^64 w and E64 >= 2^64 E (upper bounds).
//   This is a necessary condition for the window [T + M, T + M + K!) to contain a q-th power. Meet in the middle: split
//   the middle digits into halves A (low) and B (high), sort the A sums, and for each B sum scan the A interval.
//   Every surviving M (candidate) is then checked EXACTLY as in fpow1108: x range by mpz_root, digits of x^q - H.
//   Error analysis of C_k: Y/2^P in (y0 - 2^-P, y0], so the computed c' satisfies 0 <= c' - c <= c (q-1) 2^-P / y0
//   (to first order) and 2^64 (c' - c) k! <= 2^64 (q-1)/q k!/T 2^-P < 2^(64-P) since k! < T; floor adds < 1.
// Test mode TESTM=1: for every top part also enumerate all 2^m middle parts exactly and verify that every window that
// contains a q-th power is a candidate (prints TESTM line; exits 5 on a violation).
// Usage: fmitm1108d q N0 N1 [K J I0 [MA]]   (apply to level N0 only: resume from top index I0; K = 0 -> auto; MA = 0 -> m/2)
// Output: "# plan" lines, HIT lines (as fpow1108), CK lines every CKSEC (default 60) s, DONE lines.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include "mygmp.h"
typedef uint64_t u64; typedef uint32_t u32; typedef unsigned __int128 u128;
#define P 96
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static u64 low64(mpz_srcptr z) { return z->_mp_size > 0 ? (u64)z->_mp_d[0] : 0; } // z >= 0 assumed
static int digits_ok(mpz_t m, int K) { // as in fpow1108.c: A' rule on digits 1..K-1, m < K!; flags 1 = A', 2 = A
  int d1 = 0, d2 = 0;
  for (int k = 1; k < K; k++) {
    unsigned long d = mpz_fdiv_q_ui(m, m, (unsigned long)(k + 1));
    if (k == 1) { d1 = (int)d; continue; }
    if (k == 2) { d2 = (int)d; if (d > 2) return 0; continue; }
    if (d > 1) return 0;
  }
  if (mpz_sgn(m) != 0) return 0;
  if (d1 + 2 * d2 > 4 || (d1 == 1 && d2 == 2)) return 0;
  return 1 | ((d1 <= 1 && d2 <= 1) ? 2 : 0);
}
typedef struct { u64 v; u32 msk; } ent;
// fmitm1108d: list builder with O(1) work per entry. V(s) = sum_{i in s} C[off+i] - sum_{i<=j in s} DD[off+i][off+j]
// (mod 2^64), s < 2^len. Split s = lo + 2^L hi (L = len/2). With b = lowest bit of hi, r = hi minus that bit and
// R_b[lo] = sum_{i in lo} DD[off+i][off+L+b]:  V(lo, hi) = V(lo, r) + (V(0, hi) - V(0, r)) - R_b[lo]  (exact identity
// mod 2^64: the pairs of (lo, hi) are those of (lo, r), plus those of hi not in r, plus the pairs {i in lo, L+b}).
// The same DD values are added as in fmitm1108c's loop, only in another order, so the lists are bit-identical.
static u64 VLo[1 << 11], VHi[1 << 11], RT[11][1 << 11];
static void sub_sums(u64 *V, const u64 *C, u64 (*DD)[44], int o, int n) { // V over subsets of digits o..o+n-1
  V[0] = 0;
  for (u64 s = 1; s < (1ULL << n); s++) { int b = __builtin_ctzll(s); u64 r = s & (s - 1);
    u64 v = V[r] + C[o + b] - DD[o + b][o + b]; for (u64 rr = r; rr; rr &= rr - 1) v -= DD[o + b][o + __builtin_ctzll(rr)];
    V[s] = v; }
}
// fmitm1108e: B-half builder with triple terms TT[i][j][k] (i < j < k, indices relative to the half, ADDED to V).
// V(lo, hi) = V(lo, r) + (V(0, hi) - V(0, r)) - RT_b[lo] + WS_{b,r}[lo], RT_b[lo] = sum_{i in lo} DD[i][L+b]
// - sum_{i<j in lo} TT[i][j][L+b], WS_{b,r}[lo] = sum_{j in lo} sum_{k in r} TT[j][L+b][L+k] (k > b: b is the lowest bit).
static void sub_sums3(u64 *V, const u64 *C, u64 (*DD)[44], u64 (*TT)[22][22], int off, int base, int n) {
  V[0] = 0;
  for (u64 s = 1; s < (1ULL << n); s++) { int b = __builtin_ctzll(s); u64 r = s & (s - 1); int gb = base + b;
    u64 v = V[r] + C[off + gb] - DD[off + gb][off + gb];
    for (u64 rr = r; rr; rr &= rr - 1) { int j = base + __builtin_ctzll(rr); v -= DD[off + gb][off + j];
      for (u64 r2 = rr & (rr - 1); r2; r2 &= r2 - 1) v += TT[gb][j][base + __builtin_ctzll(r2)]; }
    V[s] = v; }
}
static u64 WS[1 << 11], WJ[11];
static void build_list3(ent *out, const u64 *C, u64 (*DD)[44], u64 (*TT)[22][22], int off, int len) {
  int L = len / 2, H = len - L; u64 nL = 1ULL << L, nH = 1ULL << H;
  if (L > 11 || H > 11) { fprintf(stderr, "build_list3: len too large\n"); exit(6); }
  sub_sums3(VLo, C, DD, TT, off, 0, L); sub_sums3(VHi, C, DD, TT, off, L, H);
  for (int t = 0; t < H; t++) { RT[t][0] = 0;
    for (u64 lo = 1; lo < nL; lo++) { int b = __builtin_ctzll(lo); u64 r = lo & (lo - 1);
      u64 v = RT[t][r] + DD[off + b][off + L + t];
      for (u64 rr = r; rr; rr &= rr - 1) v -= TT[b][__builtin_ctzll(rr)][L + t];
      RT[t][lo] = v; } }
  for (u64 lo = 0; lo < nL; lo++) { out[lo].v = VLo[lo]; out[lo].msk = (u32)lo; }
  for (u64 hi = 1; hi < nH; hi++) {
    int b = __builtin_ctzll(hi); u64 r = hi & (hi - 1); u64 dh = VHi[hi] - VHi[r];
    for (int j = 0; j < L; j++) { u64 w = 0; for (u64 rr = r; rr; rr &= rr - 1) w += TT[j][L + b][L + __builtin_ctzll(rr)]; WJ[j] = w; }
    WS[0] = 0; for (u64 lo = 1; lo < nL; lo++) WS[lo] = WS[lo & (lo - 1)] + WJ[__builtin_ctzll(lo)];
    ent *o = out + (hi << L), *pr = out + (r << L); const u64 *R = RT[b];
    for (u64 lo = 0; lo < nL; lo++) { o[lo].v = pr[lo].v + dh - R[lo] + WS[lo]; o[lo].msk = (u32)(lo | (hi << L)); }
  }
}
static void build_list(ent *out, const u64 *C, u64 (*DD)[44], int off, int len) {
  int L = len / 2, H = len - L; u64 nL = 1ULL << L, nH = 1ULL << H;
  if (L > 11 || H > 11) { fprintf(stderr, "build_list: len too large\n"); exit(6); }
  sub_sums(VLo, C, DD, off, L); sub_sums(VHi, C, DD, off + L, H);
  for (int t = 0; t < H; t++) { RT[t][0] = 0; for (u64 lo = 1; lo < nL; lo++) RT[t][lo] = RT[t][lo & (lo - 1)] + DD[off + __builtin_ctzll(lo)][off + L + t]; }
  for (u64 lo = 0; lo < nL; lo++) { out[lo].v = VLo[lo]; out[lo].msk = (u32)lo; }
  for (u64 hi = 1; hi < nH; hi++) {
    int b = __builtin_ctzll(hi); u64 r = hi & (hi - 1); u64 dh = VHi[hi] - VHi[r];
    ent *o = out + (hi << L), *pr = out + (r << L); const u64 *R = RT[b];
    for (u64 lo = 0; lo < nL; lo++) { o[lo].v = pr[lo].v + dh - R[lo]; o[lo].msk = (u32)(lo | (hi << L)); }
  }
}
static int entcmp(const void *a, const void *b) { u64 x = ((const ent *)a)->v, y = ((const ent *)b)->v; return x < y ? -1 : x > y; }
static double lg2fac(int n) { return lgamma(n + 1.0) / log(2.0); }
// log2 of upper bounds used by the planner and the run (doubles; W64/E64 get safety factors later)
static double log2_w(int q, int K, double lgT) { return lg2fac(K) - log2((double)q) - (1.0 - 1.0 / q) * lgT; }
static double log2_E(int q, int J, double lgT) { // cubic remainder bound E3
  double a = fabs((1.0 / q) * (1.0 / q - 1.0) * (1.0 / q - 2.0)) / 6.0; return log2(a) + 3 * lg2fac(J) + (1.0 / q - 3.0) * lgT; }
static double log2_E4(int q, int J, double lgT) { // quartic remainder bound E4
  double a = fabs((1.0 / q) * (1.0 / q - 1.0) * (1.0 / q - 2.0) * (1.0 / q - 3.0)) / 24.0; return log2(a) + 4 * lg2fac(J) + (1.0 / q - 4.0) * lgT; }
static double log2_X3(int q, int KA, int J, double lgT) { // 7 c3 KA! J!^2
  double a = 7.0 * (q - 1.0) * (2.0 * q - 1.0) / (6.0 * q * q * q); return log2(a) + lg2fac(KA) + 2 * lg2fac(J) + (1.0 / q - 3.0) * lgT; }
static double log2_X(int q, int KA, int J, double lgT) { // cross term bound 2|c2| KA! J!, KA = K + mA
  return log2((q - 1.0) / ((double)q * q)) + lg2fac(KA) + lg2fac(J) + (1.0 / q - 2.0) * lgT; }
int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: fmitm1108 q N0 N1 [K J I0]\n"); return 2; }
  int q = atoi(argv[1]), N0 = atoi(argv[2]), N1 = atoi(argv[3]);
  if (q < 2 || N0 < 11 || N1 > 400 || N0 > N1) { fprintf(stderr, "bad args (q >= 2, N0 >= 11)\n"); return 2; }
  int testm = getenv("TESTM") != 0; double cksec = getenv("CKSEC") ? atof(getenv("CKSEC")) : 60.0;
  mpz_t f[402], T, H, t, Y, Den, Z, x, n, xlo, xhi;
  mpz_init(f[0]); mpz_set_ui(f[0], 1); for (int k = 1; k <= 401; k++) { mpz_init(f[k]); mpz_mul_ui(f[k], f[k - 1], (unsigned long)k); }
  mpz_init(T); mpz_init(H); mpz_init(t); mpz_init(Y); mpz_init(Den); mpz_init(Z); mpz_init(x); mpz_init(n); mpz_init(xlo); mpz_init(xhi);
  char *buf = malloc(8000);
  for (int N = N0; N <= N1; N++) {
    double t0 = now(), lgT = lg2fac(N); // log2 of the smallest T (T >= N!); bounds below use T >= N!
    int K = 0, J = 0, MA = 0; u64 I0 = 0;
    if (N == N0 && argc > 6) { K = atoi(argv[4]); J = atoi(argv[5]); I0 = strtoull(argv[6], 0, 10); if (argc > 7) MA = atoi(argv[7]); }
    if (K == 0) { // planner (measured 2026-12-25, fmitm1108b): per top part ~6 + 0.4 m + 0.012 (2^mA + 2^mB) us,
      // per candidate ~1.2 us; candidates per top ~ 2^m (w + 2^(ceil(log2 E) + 1)). Affects speed only, not soundness.
      // fmitm1108d (session 13, measured at N = 107, q = 2): per top part ~1000 + 0.046 2^mA + 0.015 2^mB us
      // (A: sort + bucket index, cache-bound; B: build + scan), per candidate ~1.2 us. mA in {floor(m/2)-1, floor(m/2)}.
      double best = 1e300;
      for (int k = 10; k < N; k++) for (int j = k + 1; j <= N && j - k <= 40; j++) for (int da = 0; da <= 3; da++) {
        int m = j - k, ma = m / 2 - da, mb = m - ma; if (ma < 1 || ma > 22 || mb > 22) continue;
        double lw = log2_w(q, k, lgT), le = log2_E4(q, j, lgT), lx = log2_X(q, k + ma, j, lgT), l3 = log2_X3(q, k + ma, j, lgT);
        if (lw > -3 || le > -3 || lx > -3 || l3 > -3) continue; // keep w + E4 + X2 + X3 well below 1
        double cand = ldexp(1.0, m) * (exp2(lw) + exp2(ceil(le) + 1.0) + exp2(ceil(lx) + 1.0) + exp2(ceil(l3) + 1.0) + (4.0 * m * m * m + 64) / 18446744073709551616.0);
        double per = 1000 + 0.15 * (ma * ma + mb * mb) + 0.5 * mb * mb * mb / 6.0 + 0.046 * ldexp(1.0, ma) + 0.015 * ldexp(1.0, mb) + 1.2 * cand;
        double c = ldexp(1.0, N - j) * per;
        if (c < best) { best = c; K = k; J = j; MA = ma; }
      }
      if (K == 0) { fprintf(stderr, "N=%d: no admissible (K,J); use fpow1108\n", N); return 3; }
    }
    int m = J - K, mA = MA > 0 ? MA : m / 2, mB = m - mA;
    if (K < 10 || J <= K || J > N || m > 44 || N - J > 50 || mA < 1 || mA > 22 || mB < 1 || mB > 22) { fprintf(stderr, "bad K/J/mA\n"); return 2; }
    u64 nT = 1ULL << (N - J);
    double lw = log2_w(q, K, lgT), le = log2_E4(q, J, lgT), lx = log2_X(q, K + mA, J, lgT), l3 = log2_X3(q, K + mA, J, lgT);
    if (lw > -2 || le > -2 || lx > -2 || l3 > -2) { fprintf(stderr, "w, E4, X2 or X3 too large\n"); return 2; }
    // upper bounds in 2^-64 units, with a factor-2 safety margin on the double estimates (valid for every T >= N!)
    u64 E64 = (u64)ldexp(1.0, 64 + (int)ceil(le) + 1) + 2, X64 = (u64)ldexp(1.0, 64 + (int)ceil(lx) + 1) + 2;
    u64 X364 = (u64)ldexp(1.0, 64 + (int)ceil(l3) + 1) + 2; // E64 now bounds E4 (lower side), X364 bounds X3 (upper side)
    u64 nc3 = (u64)mB + (u64)mB * (mB - 1) / 2 + (u64)mB * (mB - 1) * (mB - 2) / 6; // cubic terms of the B half
    u64 delta = 2 * (u64)(m + 2) + 3 * (u64)(m * (m + 1) / 2) + 4 * nc3 + 8;
    // pair products PX[i][j] = k_i! k_j! (x2 for i < j), digits K..J-1, within A and within B only
    mpz_t PX[44][44]; for (int i2 = 0; i2 < m; i2++) for (int j2 = i2; j2 < m; j2++) { int sameA = (i2 < mA) == (j2 < mA); if (!sameA) continue;
      mpz_init(PX[i2][j2]); mpz_mul(PX[i2][j2], f[K + i2], f[K + j2]); if (j2 > i2) mpz_mul_ui(PX[i2][j2], PX[i2][j2], 2); }
    unsigned long S2 = (unsigned long)(2 * mpz_sizeinbase(f[J], 2) + 80);
    mpz_t G2, R2, Den2; mpz_init(G2); mpz_init(R2); mpz_init(Den2);
    // cubic: R3 = floor((q-1)(2q-1) 2^(64+(3q-1)P+S3) / (6 q^3 Y^(3q-1))) ~ 2^(64+S3) c3; coefficient products over B digits
    unsigned long S3 = (unsigned long)(3 * mpz_sizeinbase(f[J], 2) + 80);
    mpz_t G3, R3, Den3; mpz_init(G3); mpz_init(R3); mpz_init(Den3);
    mpz_set_ui(G3, (unsigned long)((q - 1) * (2 * q - 1))); mpz_mul_2exp(G3, G3, (unsigned long)(64 + (3 * q - 1) * P) + S3);
    static mpz_t P3[22][22], P3T[22][22][22]; // P3[i][i] = f^3, P3[i][j] = 3 f_i f_j (f_i + f_j) (i < j), P3T[i][j][k] = 6 f_i f_j f_k
    for (int i2 = 0; i2 < mB; i2++) for (int j2 = i2; j2 < mB; j2++) { mpz_init(P3[i2][j2]); mpz_srcptr fi = f[K + mA + i2], fj = f[K + mA + j2];
      if (i2 == j2) { mpz_pow_ui(P3[i2][j2], fi, 3); } else { mpz_add(Z, fi, fj); mpz_mul(Z, Z, fi); mpz_mul(Z, Z, fj); mpz_mul_ui(P3[i2][j2], Z, 3); }
      for (int k2 = j2 + 1; k2 < mB; k2++) if (j2 > i2) { mpz_init(P3T[i2][j2][k2]); mpz_mul(Z, fi, fj); mpz_mul(Z, Z, f[K + mA + k2]); mpz_mul_ui(P3T[i2][j2][k2], Z, 6); } }
    mpz_set_ui(G2, (unsigned long)(q - 1)); mpz_mul_2exp(G2, G2, (unsigned long)(64 + (2 * q - 1) * P) + S2);
    u64 DD[44][44]; static u64 TT[22][22][22];
    printf("# q=%d N=%d K=%d J=%d mA=%d m=%d nT=%llu log2(w)=%.1f log2(E4)=%.1f log2(X)=%.1f log2(X3)=%.1f I0=%llu\n", q, N, K, J, mA, m, (unsigned long long)nT, lw, le, lx, l3, (unsigned long long)I0);
    fflush(stdout);
    ent *A = malloc(sizeof(ent) * (1ULL << mA)), *B = malloc(sizeof(ent) * (1ULL << mB)), *AS = malloc(sizeof(ent) * (1ULL << mA));
    u32 *bstart = malloc(sizeof(u32) * ((2ULL << mA) + 2)), *bfill = malloc(sizeof(u32) * ((2ULL << mA) + 2));
    unsigned char *cbit = testm ? calloc((1ULL << m) / 8 + 1, 1) : 0;
    u64 C[64];
    mpz_t Dl[64]; for (int j = 0; j < N - J; j++) { mpz_init(Dl[j]); mpz_set(Dl[j], f[J + j]); for (int i = 0; i < j; i++) mpz_sub(Dl[j], Dl[j], f[J + i]); }
    mpz_set(T, f[N]); for (int j = 0; j < N - J; j++) if ((I0 >> j) & 1) mpz_add(T, T, f[J + j]);
    u64 ncand = 0, nx = 0, nhit = 0, ntrue = 0; double tck = now();
    for (u64 i = I0; i < nT; i++) {
      if (i > I0) mpz_add(T, T, Dl[__builtin_ctzll(i)]);
      // Y = floor(T^(1/q) 2^P); Den = q Y^(q-1)
      mpz_mul_2exp(t, T, (unsigned long)(q * P)); mpz_root(Y, t, (unsigned long)q);
      mpz_pow_ui(Den, Y, (unsigned long)(q - 1)); mpz_mul_ui(Den, Den, (unsigned long)q);
      // C_k = floor(k! 2^(64 + (q-1)P) / Den) mod 2^64 ; W64 = full value for k = K (must be < 2^62)
      for (int k = K; k <= J; k++) {
        mpz_mul_2exp(t, f[k], (unsigned long)(64 + (q - 1) * P)); mpz_fdiv_q(Z, t, Den);
        if (k == K && mpz_sizeinbase(Z, 2) > 62) { fprintf(stderr, "w >= 2^-2 at runtime\n"); return 4; }
        C[k - K] = low64(Z);
      }
      u64 W64 = C[0] + 2; // 2^64 w (+ error)
      mpz_fdiv_q_2exp(Z, Y, P - 64); u64 Y0w = low64(Z) + C[0]; // 2^64 frac(y0) + 2^64 w (mod 2^64)
      // |c2| pair coefficients: R2 = floor((q-1) 2^(64+(2q-1)P+S2) / (2 q^2 Y^(2q-1))), D = floor(PX R2 / 2^S2) mod 2^64
      mpz_pow_ui(Den2, Y, (unsigned long)(2 * q - 1)); mpz_mul_ui(Den2, Den2, (unsigned long)(2 * q * q)); mpz_fdiv_q(R2, G2, Den2);
      for (int i2 = 0; i2 < m; i2++) for (int j2 = i2; j2 < m; j2++) { if ((i2 < mA) != (j2 < mA)) continue;
        mpz_mul(Z, PX[i2][j2], R2); mpz_fdiv_q_2exp(Z, Z, S2); DD[i2][j2] = low64(Z); }
      // cubic coefficients of the B half: singles and pairs folded into DD (V subtracts DD), triples in TT (added)
      mpz_pow_ui(Den3, Y, (unsigned long)(3 * q - 1)); mpz_mul_ui(Den3, Den3, (unsigned long)(6 * q * q * q)); mpz_fdiv_q(R3, G3, Den3);
      for (int i2 = 0; i2 < mB; i2++) for (int j2 = i2; j2 < mB; j2++) {
        mpz_mul(Z, P3[i2][j2], R3); mpz_fdiv_q_2exp(Z, Z, S3); DD[mA + i2][mA + j2] -= low64(Z);
        for (int k2 = j2 + 1; k2 < mB; k2++) if (j2 > i2) { mpz_mul(Z, P3T[i2][j2][k2], R3); mpz_fdiv_q_2exp(Z, Z, S3); TT[i2][j2][k2] = low64(Z); } }
      Y0w += X364; // V = 2^64 (u~ + w + X3max)
      u64 width = W64 + X364 + X64 + E64 + 2 * delta;
      // lists: A over digits K..K+mA-1 (C[0..mA-1]), B over K+mA..J-1 (C[mA..m-1]); Gray-code-free direct sums
      if (getenv("OLDLIST")) { fprintf(stderr, "OLDLIST is not supported in fmitm1108e\n"); return 2; }
      if (0) { // (old reference path of fmitm1108d; not valid with cubic terms)
      A[0].v = 0; A[0].msk = 0; for (u64 s = 1; s < (1ULL << mA); s++) { int b = __builtin_ctzll(s); u64 r = s & (s - 1);
        u64 v = A[r].v + C[b] - DD[b][b]; for (u64 rr = r; rr; rr &= rr - 1) { int j2 = __builtin_ctzll(rr); v -= DD[b][j2]; }
        A[s].v = v; A[s].msk = (u32)s; }
      B[0].v = 0; B[0].msk = 0; for (u64 s = 1; s < (1ULL << mB); s++) { int b = __builtin_ctzll(s); u64 r = s & (s - 1);
        u64 v = B[r].v + C[mA + b] - DD[mA + b][mA + b]; for (u64 rr = r; rr; rr &= rr - 1) { int j2 = __builtin_ctzll(rr); v -= DD[mA + b][mA + j2]; }
        B[s].v = v; B[s].msk = (u32)s; }
      } else { build_list(A, C, DD, 0, mA); build_list3(B, C, DD, TT, mA, mB);
        if (getenv("CHECKLIST")) { // validation: recompute both lists with the reference loop, compare every entry
          static u64 nchk = 0;
          for (int h = 0; h < 2; h++) { int o = h ? mA : 0, n = h ? mB : mA; ent *X = h ? B : A; u64 ref = 0;
            static u64 RV[1 << 22]; RV[0] = 0;
            for (u64 s = 1; s < (1ULL << n); s++) { int b = __builtin_ctzll(s); u64 r = s & (s - 1);
              u64 v = RV[r] + C[o + b] - DD[o + b][o + b]; for (u64 rr = r; rr; rr &= rr - 1) v -= DD[o + b][o + __builtin_ctzll(rr)];
              if (h) for (u64 rr = r; rr; rr &= rr - 1) for (u64 r2 = rr & (rr - 1); r2; r2 &= r2 - 1) v += TT[b][__builtin_ctzll(rr)][__builtin_ctzll(r2)];
              RV[s] = v; }
            for (u64 s = 0; s < (1ULL << n); s++) { ref++; if (X[s].v != RV[s] || X[s].msk != (u32)s) { printf("CHECKLIST MISMATCH N=%d i=%llu half=%d s=%llu\n", N, (unsigned long long)i, h, (unsigned long long)s); exit(7); } }
            nchk += ref; }
          if (i + 1 == nT) printf("CHECKLIST OK q=%d N=%d K=%d J=%d entries_compared=%llu\n", q, N, K, J, (unsigned long long)nchk);
        }
      }
      u64 nA = 1ULL << mA; int tb = mA + 1; u64 nb = 1ULL << tb;
      // counting sort of A by the top tb bits -> AS (bucket order), start[b] .. start[b+1]
      memset(bstart, 0, sizeof(u32) * (nb + 1));
      // software prefetch (hints only; every index read below is in range, PRFM never faults): ~1.4x at N = 109
      for (u64 s2 = 0; s2 < nA; s2++) { __builtin_prefetch(&bstart[(A[(s2 + 16) & (nA - 1)].v >> (64 - tb)) + 1], 1); bstart[(A[s2].v >> (64 - tb)) + 1]++; }
      for (u64 b2 = 0; b2 < nb; b2++) bstart[b2 + 1] += bstart[b2];
      memcpy(bfill, bstart, sizeof(u32) * nb);
      for (u64 s2 = 0; s2 < nA; s2++) { u64 k2 = A[(s2 + 16) & (nA - 1)].v >> (64 - tb); __builtin_prefetch(&bfill[k2], 1); __builtin_prefetch(&AS[bfill[A[(s2 + 8) & (nA - 1)].v >> (64 - tb)]], 1); AS[bfill[A[s2].v >> (64 - tb)]++] = A[s2]; }
      const u64 PD1 = 16, PD2 = 8; u64 nBm = (1ULL << mB) - 1;
      for (u64 s = 0; s < (1ULL << mB); s++) {
        { u64 l1 = (u64)0 - delta - Y0w - B[(s + PD1) & nBm].v; __builtin_prefetch(&bstart[l1 >> (64 - tb)]);
          u64 l2 = (u64)0 - delta - Y0w - B[(s + PD2) & nBm].v; __builtin_prefetch(&AS[bstart[l2 >> (64 - tb)]]); }
        u64 lo = (u64)0 - delta - Y0w - B[s].v; // need (SA - lo) mod 2^64 <= width
        u64 bl = lo >> (64 - tb), bh = (lo + width) >> (64 - tb); // cyclic bucket range bl..bh
        u64 nbv = ((bh - bl) & (nb - 1)) + 1;
        for (u64 bi = 0; bi < nbv; bi++) {
          u64 bk = (bl + bi) & (nb - 1);
          for (u32 e = bstart[bk]; e < bstart[bk + 1]; e++) {
          u64 idx = e; ent *Ae = AS;
          if (Ae[idx].v - lo > width) continue;
          // candidate middle part
          ncand++;
          u64 msk = (u64)Ae[idx].msk | ((u64)B[s].msk << mA);
          if (testm) cbit[msk >> 3] |= (unsigned char)(1 << (msk & 7));
          mpz_set(H, T); for (int b = 0; b < m; b++) if ((msk >> b) & 1) mpz_add(H, H, f[K + b]);
          mpz_sub_ui(t, H, 1); mpz_root(xlo, t, (unsigned long)q); mpz_add_ui(xlo, xlo, 1);
          mpz_add(t, H, f[K]); mpz_sub_ui(t, t, 1); mpz_root(xhi, t, (unsigned long)q);
          for (mpz_set(x, xlo); mpz_cmp(x, xhi) <= 0; mpz_add_ui(x, x, 1)) {
            nx++; mpz_pow_ui(n, x, (unsigned long)q); mpz_sub(n, n, H);
            int fl = digits_ok(n, K);
            if (fl) { nhit++; mpz_pow_ui(n, x, (unsigned long)q);
              printf("HIT q=%d x=%s N=%d conv=%s", q, mpz_get_str(buf, 10, x), N, (fl & 2) ? "A" : "A'");
              printf(" n=%s\n", mpz_sizeinbase(n, 10) < 7000 ? mpz_get_str(buf, 10, n) : "(long)"); fflush(stdout); }
          }
          }
        }
      }
      if (testm) { // every window with a q-th power must be a candidate
        for (u64 msk = 0; msk < (1ULL << m); msk++) {
          mpz_set(H, T); for (int b = 0; b < m; b++) if ((msk >> b) & 1) mpz_add(H, H, f[K + b]);
          mpz_sub_ui(t, H, 1); mpz_root(xlo, t, (unsigned long)q); mpz_add_ui(xlo, xlo, 1);
          mpz_add(t, H, f[K]); mpz_sub_ui(t, t, 1); mpz_root(xhi, t, (unsigned long)q);
          if (mpz_cmp(xlo, xhi) <= 0) { ntrue++; if (!((cbit[msk >> 3] >> (msk & 7)) & 1)) { printf("TESTM VIOLATION q=%d N=%d i=%llu msk=%llu\n", q, N, (unsigned long long)i, (unsigned long long)msk); return 5; } }
        }
        memset(cbit, 0, (1ULL << m) / 8 + 1);
      }
      if (((i & 0xff) == 0) && now() - tck > cksec) { tck = now(); printf("CK q=%d N=%d K=%d J=%d mA=%d i=%llu ncand=%llu nhit=%llu secs=%.0f\n", q, N, K, J, mA, (unsigned long long)(i + 1), (unsigned long long)ncand, (unsigned long long)nhit, now() - t0); fflush(stdout); }
    }
    if (testm) printf("TESTM q=%d N=%d windows_with_power=%llu all_candidates=yes ncand=%llu\n", q, N, (unsigned long long)ntrue, (unsigned long long)ncand);
    printf("DONE q=%d N=%d K=%d J=%d mA=%d I0=%llu nT=%llu ncand=%llu nx=%llu nhit=%llu secs=%.2f\n", q, N, K, J, mA, (unsigned long long)I0, (unsigned long long)nT,
           (unsigned long long)ncand, (unsigned long long)nx, (unsigned long long)nhit, now() - t0);
    fflush(stdout);
    for (int i2 = 0; i2 < m; i2++) for (int j2 = i2; j2 < m; j2++) if ((i2 < mA) == (j2 < mA)) mpz_clear(PX[i2][j2]);
    mpz_clear(G2); mpz_clear(R2); mpz_clear(Den2); mpz_clear(G3); mpz_clear(R3); mpz_clear(Den3);
    for (int i2 = 0; i2 < mB; i2++) for (int j2 = i2; j2 < mB; j2++) { mpz_clear(P3[i2][j2]); if (j2 > i2) for (int k2 = j2 + 1; k2 < mB; k2++) mpz_clear(P3T[i2][j2][k2]); }
    for (int j = 0; j < N - J; j++) mpz_clear(Dl[j]);
    free(A); free(B); free(cbit); free(AS); free(bstart); free(bfill);
  }
  return 0;
}
