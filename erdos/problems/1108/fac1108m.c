// claude-1 (session 11): fac1108m.c = meet-in-the-middle version of fac1108.c (TOP mode only), same exact test.
// Candidates: n = N! + (subset sum of {1!..(N-1)!}), i.e. all elements of A in [N!, (N+1)!). Split the free factorials
// into low = {1!..L!} (index l, value vl[l] < 2^64) and high = {(L+1)!..(N-1)!} (index h, value VH[h], incl. N!),
// candidate c = h * 2^L + l, n = VH[h] + vl[l], subset mask = l | h << L | 1 << (N-1) (same as fac1108's HIT mask).
// Pass 1 (sieve), for every prime P0 < p <= B: hash the residues vl[l] mod p; for every h, the l with
//   vl[l] = -VH[h] (mod p) are exactly the candidates divisible by p. For each such c: if p^2 does not divide n, then
//   v_p(n) = 1 and c is rejected (bitmap); otherwise the event (c, p) is recorded.
// Pass 2, for every c not rejected: trial division by the primes <= P0 (reject on v_p = 1, else divide out), divide out
//   the recorded primes of c, then n is powerful iff the cofactor is 1, a square or a cube (B^5 > n; lemma in fac1108.c).
// "survivors" = candidates with no prime p <= B of exponent exactly 1, the same set (and count) as in fac1108.c.
// Usage: fac1108m N [B] [L]   (TOP mode; N <= 33; B = 0 -> default ceil((N+1)!^(1/5)) + 2; L default (N-1)/2)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64; typedef uint32_t u32;
static void pr128(u128 x, char *buf) { char t[64]; int i = 0; if (!x) t[i++] = '0'; while (x) { t[i++] = '0' + (int)(x % 10); x /= 10; }
  int j = 0; while (i) buf[j++] = t[--i]; buf[j] = 0; }
static int is_sq(u128 m) { long double d = sqrtl((long double)m); u128 r = (u128)d; if (r > 0) r -= 1;
  while (r * r < m) r++;
  while (r > 0 && r * r > m) r--;
  return r * r == m; }
static int is_cb(u128 m) { long double d = cbrtl((long double)m); u128 r = (u128)d; if (r > 1) r -= 1;
  while (r * r * r < m) r++; while (r > 0 && r * r * r > m) r--; return r * r * r == m; }
typedef struct { u64 c; u32 p; } ev;
static int evcmp(const void *a, const void *b) { const ev *x = a, *y = b; return x->c < y->c ? -1 : x->c > y->c ? 1 : (x->p < y->p ? -1 : x->p > y->p); }
int main(int argc, char **argv) {
  int N = atoi(argv[1]); if (N < 4 || N > 33) { fprintf(stderr, "N must be 4..33\n"); return 2; }
  u128 f[34]; f[0] = 1; for (int j = 1; j <= 33; j++) f[j] = f[j - 1] * (u128)j;
  long double top = (long double)f[N] * (N + 1);
  u64 B = argc > 2 ? strtoull(argv[2], 0, 10) : 0; if (!B) B = (u64)powl(top, 0.2L) + 2;
  if ((long double)B * B * B * B * B <= top) { fprintf(stderr, "B^5 <= (N+1)!\n"); return 2; }
  if (B >= 4294967296ull) { fprintf(stderr, "B too large\n"); return 2; }
  int NB = N - 1, L = argc > 3 ? atoi(argv[3]) : NB / 2; if (L < 1) L = 1; if (L > 19) L = 19; if (L > NB - 1) L = NB - 1;
  int H = NB - L; u64 NL = 1ull << L, NH = 1ull << H, NC = 1ull << NB;
  const u64 P0 = 1000;
  char *comp = calloc(B + 1, 1); u32 *P = malloc(sizeof(u32) * (B / 2 + 16)); size_t np = 0;
  for (u64 i = 2; i <= B; i++) { if (comp[i]) continue; P[np++] = (u32)i; for (u64 k = i * i; k <= B; k += i) comp[k] = 1; }
  free(comp);
  u64 *vl = malloc(sizeof(u64) * NL); u128 *VH = malloc(sizeof(u128) * NH);
  for (u64 l = 0; l < NL; l++) { u64 s = 0; for (int j = 0; j < L; j++) if (l >> j & 1) s += (u64)f[j + 1]; vl[l] = s; }
  for (u64 h = 0; h < NH; h++) { u128 s = f[N]; for (int j = 0; j < H; j++) if (h >> j & 1) s += f[L + 1 + j]; VH[h] = s; }
  uint8_t *rej = calloc(NC / 8 + 1, 1);
  size_t nev = 0, cev = 1 << 16; ev *E = malloc(sizeof(ev) * cev);
  u64 TS = 2 * NL; u32 *hk = malloc(sizeof(u32) * TS), *hv = malloc(sizeof(u32) * TS);
  printf("fac1108m N=%d TOP=1 B=%llu primes=%zu L=%d H=%d covers [N!, (N+1)!)\n", N, (unsigned long long)B, np, L, H); fflush(stdout);
  u64 fh[34];
  for (size_t ip = 0; ip < np; ip++) {
    u64 p = P[ip]; if (p <= P0) continue;
    memset(hk, 0xff, sizeof(u32) * TS);
    for (u64 l = 0; l < NL; l++) { u32 r = (u32)(vl[l] % p); u64 k = ((u64)r * 0x9E3779B97F4A7C15ull) >> 40 & (TS - 1);
      while (hk[k] != 0xffffffffu) k = (k + 1) & (TS - 1); hk[k] = r; hv[k] = (u32)l; }
    for (int j = 0; j < H; j++) fh[j] = (u64)(f[L + 1 + j] % p);
    u64 rh = (u64)(f[N] % p), h = 0;
    for (u64 it = 0; it < NH; it++) {
      if (it) { int b = __builtin_ctzll(it); if (h >> b & 1) { rh = rh + p - fh[b]; } else { rh += fh[b]; } if (rh >= p) rh -= p; h ^= 1ull << b; }
      u32 t = (u32)(rh ? p - rh : 0);
      u64 k = ((u64)t * 0x9E3779B97F4A7C15ull) >> 40 & (TS - 1);
      while (hk[k] != 0xffffffffu) {
        if (hk[k] == t) {
          u64 c = h << L | hv[k];
          if (!(rej[c >> 3] >> (c & 7) & 1)) {
            u128 n = VH[h] + vl[hv[k]];
            if (n % ((u128)p * p) != 0) rej[c >> 3] |= (uint8_t)(1u << (c & 7));
            else { if (nev == cev) { cev *= 2; E = realloc(E, sizeof(ev) * cev); if (!E) { fprintf(stderr, "oom\n"); return 3; } } E[nev].c = c; E[nev].p = (u32)p; nev++; }
          }
        }
        k = (k + 1) & (TS - 1);
      }
    }
  }
  qsort(E, nev, sizeof(ev), evcmp);
  // pass-2 divisibility by small odd p: Granlund-Montgomery exact-division test (as in fac1108.c):
  //   p | m  <=>  m * pinv mod 2^128 <= floor((2^128-1)/p)
  size_t nsm = 0; while (nsm < np && P[nsm] <= P0) nsm++;
  u128 *spinv = malloc(sizeof(u128) * (nsm + 1)), *splim = malloc(sizeof(u128) * (nsm + 1));
  for (size_t i = 0; i < nsm; i++) { u128 q = P[i], x = q; for (int k = 0; k < 7; k++) x *= 2 - q * x;
    spinv[i] = x; splim[i] = ~(u128)0 / q; if (q > 2 && x * q != 1) { fprintf(stderr, "pinv fail\n"); return 3; } }
  u64 survivors = 0, hits = 0; size_t ie = 0;
  for (u64 c = 0; c < NC; c++) {
    while (ie < nev && E[ie].c < c) ie++;
    if (rej[c >> 3] >> (c & 7) & 1) continue;
    u64 h = c >> L, l = c & (NL - 1);
    u128 n = VH[h] + vl[l], m = n; int ok = 1;
    for (size_t ip = 0; ip < nsm; ip++) {
      u64 p = P[ip];
      if (p == 2) { if ((u64)m & 1) continue; } else if (m * spinv[ip] > splim[ip]) continue;
      if (m % ((u128)p * p)) { ok = 0; break; }
      while (m % p == 0) m /= p;
    }
    if (!ok) continue;
    for (size_t j = ie; j < nev && E[j].c == c; j++) while (m % E[j].p == 0) m /= E[j].p;
    survivors++;
    if (m == 1 || is_sq(m) || is_cb(m)) {
      char buf[64]; pr128(n, buf); printf("HIT %s %llx\n", buf, (unsigned long long)(l | h << L | 1ull << (N - 1))); fflush(stdout); hits++;
    }
  }
  printf("DONE N=%d TOP=1 subsets=%llu survivors=%llu hits=%llu events=%zu\n", N, (unsigned long long)NC, (unsigned long long)survivors,
         (unsigned long long)hits, nev);
  return 0;
}
