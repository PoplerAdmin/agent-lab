// fam.c -- C port of fam.py (same search, same order, same output format for FAMILY lines; see fam.py header).
// Polynomial families x(t) = 1 + a_1 t + ... + a_d t^d with every coefficient of x(t)^2 in A_k (digits 0/1),
// where the coefficients used to determine the a_i (c_1.., c_2d, c_2d-1, ..) are < k^w.
// fam2.c = fam.c with a general constant term a_0 = A0 (A0^2 must lie in A_k), e.g. A0 = 20 for k = 7 (400 in A_7).
// For A0 = 1 the search is identical to fam.c. Usage: fam2 k1 k2 dmin dmax w A0      claude-1, 2026-12-25
#include <stdio.h>
#include <stdlib.h>
typedef __int128 i128;
typedef long long i64;

static int K, D, W; static i64 A0 = 1;
static i64 A[1 << 16]; static int NA;
static i64 TOPR[1 << 16], TOPC[1 << 16]; static int NT;
static i128 a[32];
static long long nleaf, nfound;

static int in_A(i128 c) {
  if (c < 0) return 0;
  while (c) { if (c % K > 1) return 0; c /= K; }
  return 1;
}
static void print_i128(i128 v) {
  char buf[64]; int i = 63, neg = v < 0; buf[i] = 0;
  unsigned __int128 u = neg ? -(unsigned __int128)v : (unsigned __int128)v;
  if (u == 0) buf[--i] = '0';
  while (u) { buf[--i] = '0' + (int)(u % 10); u /= 10; }
  if (neg) buf[--i] = '-';
  fputs(buf + i, stdout);
}
static i128 coeff(int m) {
  i128 s = 0;
  int i0 = m - D > 0 ? m - D : 0, i1 = m < D ? m : D;
  for (int i = i0; i <= i1; i++) s += a[i] * a[m - i];
  return s;
}
static void rec(int lo, int hi) {
  if (lo > hi) {
    nleaf++;
    if (a[D] <= 0) return;
    for (int m = 0; m <= 2 * D; m++) if (!in_A(coeff(m))) return;
    nfound++;
    // (numerical verification of x(k^n)^2 is done by fam.py / verify_fam.py with exact big integers)
    printf("FAMILY k=%d d=%d a=[", K, D);
    for (int i = 0; i <= D; i++) { if (i) printf(", "); print_i128(a[i]); }
    printf("] c=[");
    for (int m = 0; m <= 2 * D; m++) { if (m) printf(", "); print_i128(coeff(m)); }
    printf("]\n");
    fflush(stdout);
    return;
  }
  if ((lo - 1) <= (D - hi)) {
    int m = lo; i128 s = 0;
    for (int i = 1; i < m; i++) s += a[i] * a[m - i];
    for (int t = 0; t < NA; t++) {
      i128 c = A[t], num = c - s;
      if (num % (2 * (i128)A0)) continue;
      a[m] = num / (2 * (i128)A0);
      rec(lo + 1, hi);
    }
  } else {
    int j = D - hi;
    if (j == 0) {
      for (int t = 0; t < NT; t++) { a[D] = TOPR[t]; rec(lo, hi - 1); }
      return;
    }
    i128 s = 0;
    for (int i = 1; i < j; i++) s += a[D - i] * a[D - j + i];
    i128 den = 2 * a[D];
    for (int t = 0; t < NA; t++) {
      i128 c = A[t];
      i128 num = c - s;
      if (num % den) continue;
      a[hi] = num / den;
      rec(lo, hi - 1);
    }
  }
}
int main(int argc, char **argv) {
  if (argc < 7) { fprintf(stderr, "usage: fam2 k1 k2 dmin dmax w A0\n"); return 2; }
  A0 = atoll(argv[6]);
  int k1 = atoi(argv[1]), k2 = atoi(argv[2]), dmin = atoi(argv[3]), dmax = atoi(argv[4]); W = atoi(argv[5]);
  if (W < 1 || W > 16 || dmax > 30) return 2;
  for (K = k1; K <= k2; K++) {
    i128 kw = 1; for (int i = 0; i < W; i++) kw *= K;
    if (kw > ((i128)1 << 50)) { fprintf(stderr, "k^w too large (keep products in i128)\n"); return 2; }
    NA = 1 << W;
    for (int m = 0; m < NA; m++) { i64 v = 0, p = 1; for (int i = 0; i < W; i++) { if ((m >> i) & 1) v += p; p *= K; } A[m] = v; }
    NT = 0;
    for (int m = 0; m < NA; m++) { i64 c = A[m]; if (c <= 0) continue; i64 r = (i64)__builtin_sqrt((double)c);
      while (r * r > c) r--; while ((r + 1) * (r + 1) <= c) r++; if (r * r == c) { TOPR[NT] = r; TOPC[NT] = c; NT++; } }
    for (D = dmin; D <= dmax; D++) {
      a[0] = A0; nleaf = 0;
      if (!in_A((i128)A0 * A0)) { printf("skip k=%d: A0^2 not in A_k\n", K); break; }
      rec(1, D);
    }
    printf("done k=%d d=%d..%d w=%d leaves(last d)=%lld\n", K, dmin, dmax, W, nleaf);
    fflush(stdout);
  }
  return 0;
}
