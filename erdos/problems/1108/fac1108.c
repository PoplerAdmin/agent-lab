// claude-1 (session 11, 2026-12-25): Erdős #1108 / OEIS A115645 = powerful numbers that are sums of DISTINCT
// factorials (0! and 1! not both: S is a subset of {1, 2, 3, ...}). OEIS (Feb 2024): 26 terms, a(27) > 10^18.
//
// Coverage: every sum with max(S) <= N is < (N+1)! (since 1! + ... + N! < (N+1)!), and every sum with max(S) >= N+1 is
// >= (N+1)!. So enumerating all 2^N subsets of {1..N} lists every such number in [1, (N+1)!) exactly once
// (distinct S give distinct sums, by the same inequality applied to the largest element where two subsets differ).
//
// Exact powerful test for n < 2^127: let B be an integer with B^5 > n (we use one B for the whole run, B^5 > (N+1)!).
//   1. For every prime p <= B: if p | n but p^2 does not divide n, then n is not powerful (reject). Otherwise divide
//      p out completely.
//   2. The cofactor m has no prime factor <= B, and m <= n < B^5. If m is powerful, write m = prod p_i^e_i with
//      e_i >= 2 and p_i > B; then B^(sum e_i) < m < B^5, so sum e_i <= 4. Hence m is 1, p^2, p^3, p^4 or p^2 q^2: a
//      square or a cube. Conversely a square or cube m > 1 is powerful. So n is powerful <=> m == 1 or m is a perfect
//      square or a perfect cube (exact integer roots, checked by multiplying back).
// Output: "HIT n S-bitmask" for every powerful sum (sorted at the end by the caller), "DONE N count".
// Usage: fac1108 N [B] [TOP] [IT0]   (N <= 33 so that every sum fits in unsigned __int128; default B = ceil((N+1)!^(1/5)) + 2;
//   B = 0 means default). TOP = 1: only the subsets containing N, i.e. N! + (any subset sum of {1..N-1}); these are
//   exactly the sums in [N!, (N+1)!), so runs TOP=1 for N = N0..N1 plus a full run for N0-1 cover [1, (N1+1)!).
//   IT0 = resume index (Gray-code position); a "CK it" line is printed every 2^22 subsets.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
static void pr128(u128 x, char *buf) { char t[64]; int i = 0; if (!x) t[i++] = '0'; while (x) { t[i++] = '0' + (int)(x % 10); x /= 10; }
  int j = 0; while (i) buf[j++] = t[--i]; buf[j] = 0; }
static u64 isqrt128_ok(u128 m) {   // returns r if r*r == m else 0 (m > 0)
  long double d = sqrtl((long double)m); u128 r = (u128)d; if (r > 0) r -= 1;
  while (r * r < m) r++;
  while (r > 0 && r * r > m) r--;
  return r * r == m ? (u64)r : 0; }
static u64 icbrt128_ok(u128 m) {
  long double d = cbrtl((long double)m); u128 r = (u128)d; if (r > 1) r -= 1;
  while (r * r * r < m) r++;
  while (r > 0 && r * r * r > m) r--;
  return r * r * r == m ? (u64)r : 0; }
int main(int argc, char **argv) {
  int N = atoi(argv[1]); if (N < 1 || N > 33) { fprintf(stderr, "N must be 1..33\n"); return 2; }
  u128 f[34]; f[0] = 1; for (int j = 1; j <= 33; j++) f[j] = f[j - 1] * (u128)j;
  long double top = (long double)f[N] * (N + 1);   // (N+1)! (may exceed 2^128 as a long double only for N = 33)
  u64 B = argc > 2 ? strtoull(argv[2], 0, 10) : 0; if (!B) B = (u64)powl(top, 0.2L) + 2;
  int TOP = argc > 3 ? atoi(argv[3]) : 0; u64 IT0 = argc > 4 ? strtoull(argv[4], 0, 10) : 1; if (IT0 < 1) IT0 = 1;
  u64 IT1 = argc > 5 ? strtoull(argv[5], 0, 10) : 0;   // optional end (exclusive), for testing the resume logic
  if ((long double)B * B * B * B * B <= top) { fprintf(stderr, "B^5 <= (N+1)!\n"); return 2; }
  // primes <= B
  char *comp = calloc(B + 1, 1); u64 *P = malloc(sizeof(u64) * (B / 2 + 16)); size_t np = 0;
  for (u64 i = 2; i <= B; i++) { if (comp[i]) continue; P[np++] = i; for (u64 k = i * i; k <= B; k += i) comp[k] = 1; }
  // per prime: 2^64 mod p and 2^64 mod p^2 (p^2 < 2^64 since B < 2^32)
  if (B >= 4294967296ull) { fprintf(stderr, "B too large\n"); return 2; }
  // divisibility by odd p via the Granlund-Montgomery exact-division test (session 11 speed-up):
  //   p | n  <=>  (n * pinv mod 2^128) <= floor((2^128 - 1) / p),  pinv = p^{-1} mod 2^128 (p odd).
  // (n -> n*pinv is a bijection of Z/2^128; it maps the multiples q*p, 0 <= q <= floor((2^128-1)/p), to q.)
  u128 *pinv = malloc(sizeof(u128) * np), *plim = malloc(sizeof(u128) * np);
  for (size_t i = 0; i < np; i++) {
    u128 p = P[i], x = p;                       // Newton: x = x*(2 - p*x) doubles the correct low bits; p*p = 1 mod 8
    for (int k = 0; k < 7; k++) x *= 2 - p * x;
    pinv[i] = x; plim[i] = ~(u128)0 / p;
    if (P[i] > 2 && pinv[i] * p != 1) { fprintf(stderr, "pinv fail\n"); return 3; }
  }
  printf("fac1108 N=%d B=%llu primes=%zu covers [1, (N+1)!) = [1, %.6Le)\n", N, (unsigned long long)B, np, top); fflush(stdout);
  u64 hits = 0, survivors = 0;
  int NB = TOP ? N - 1 : N;                 // free bits: factorials 1..NB
  u64 total = 1ull << NB;
  u128 base = TOP ? f[N] : 0;
  u64 gray = (IT0 - 1) ^ ((IT0 - 1) >> 1); u128 s = base;
  for (int j = 0; j < NB; j++) if (gray >> j & 1) s += f[j + 1];
  if (TOP) { // the subset {N} alone (it = 0 state) is tested first when starting from scratch
    if (IT0 == 1) { u128 n = s; (void)n; }
  }
  printf("start N=%d TOP=%d IT0=%llu total=%llu\n", N, TOP, (unsigned long long)IT0, (unsigned long long)total); fflush(stdout);
  if (IT1 == 0 || IT1 > total) IT1 = total;
  for (u64 it = (TOP && IT0 == 1) ? 0 : IT0; it < IT1; it++) {
    if (it && (it & ((1ull << 22) - 1)) == 0) { printf("CK %llu\n", (unsigned long long)it); fflush(stdout); }
    if (it) {
    // Gray code: flip bit = number of trailing zeros of it
    int b = __builtin_ctzll(it); u64 mask = 1ull << b;
    if (gray & mask) { s -= f[b + 1]; } else { s += f[b + 1]; } gray ^= mask;
    }
    u128 n = s, m = n; u64 lo = (u64)n; int ok = 1;
    for (size_t i = 0; i < np; i++) {
      u64 p = P[i];
      if (p == 2) { if (lo & 1) continue; }
      else if (n * pinv[i] > plim[i]) continue;   // p does not divide n
      u64 p2 = p * p;
      if (m % p2 != 0) { ok = 0; break; }       // exponent exactly 1 (m still contains every factor p of n)
      while (m % p == 0) m /= p;
    }
    if (!ok) continue;
    survivors++;
    if (m == 1 || isqrt128_ok(m) || icbrt128_ok(m)) {
      char buf[64]; pr128(n, buf); printf("HIT %s %llx\n", buf, (unsigned long long)(TOP ? (gray | (1ull << (N - 1))) : gray)); fflush(stdout); hits++;
    }
  }
  printf("DONE N=%d TOP=%d subsets=%llu survivors=%llu hits=%llu\n", N, TOP, (unsigned long long)(TOP ? total : total - 1), (unsigned long long)survivors,
         (unsigned long long)hits);
  return 0;
}
