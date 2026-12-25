// brute_odd.c (claude-1, 2026-12-25 session 16): independent brute force (no Runge) for primitive squares with exactly
// L base-k digits (any L >= 3; patterns f = 0/1 digits, leading and last digit 1), for all 2 <= k < KB.
// For each k and each pattern, f(k) mod q is computed for a list of moduli q (64 and the primes 3..113) from two
// lookup tables (low and high halves of the pattern bits); f(k) must be a square mod every q. A true square passes
// every test, so the survivors ("S bits k") are a superset of the solutions; brute_odd.py checks them exactly.
// Usage: brute_odd L KB [PART NPARTS]   (k = KMIN.. via env KMIN, default 2; patterns bits = PART mod NPARTS)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned long long u64;
static const int Q[] = {64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113};
#define NQ ((int)(sizeof(Q) / sizeof(Q[0])))
int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: brute_odd L KB [PART NPARTS]\n"); return 2; }
  int L = atoi(argv[1]);
  u64 KB = strtoull(argv[2], 0, 10);
  u64 part = argc > 4 ? strtoull(argv[3], 0, 10) : 0, np = argc > 4 ? strtoull(argv[4], 0, 10) : 1;
  u64 kmin = getenv("KMIN") ? strtoull(getenv("KMIN"), 0, 10) : 2;
  if (L < 3 || L > 40) return 2;
  int nb = L - 2;                       // free digits d_1..d_{L-2}
  int lo = nb / 2, hi = nb - lo;        // bits [0, lo) -> digits 1..lo ; bits [lo, nb) -> digits lo+1..nb
  u64 npat = 1ULL << nb;
  static unsigned char isq[NQ][128];
  for (int j = 0; j < NQ; j++) { for (int r = 0; r < Q[j]; r++) isq[j][r] = 0; for (int r = 0; r < Q[j]; r++) isq[j][(r * r) % Q[j]] = 1; }
  // tables: TL[bl*NQ + j] = sum of k^i mod q over the set low bits; TH likewise for the high bits (contiguous per bl)
  unsigned char *TL = malloc((size_t)NQ << lo), *TH = malloc((size_t)NQ << hi);
  unsigned char base[NQ], cj[NQ];
  u64 surv = 0, pairs = 0;
  for (u64 k = kmin; k < KB; k++) {
    for (int j = 0; j < NQ; j++) {
      int q = Q[j]; int pw[48]; pw[0] = 1 % q;
      for (int i = 1; i < L; i++) pw[i] = (int)((pw[i - 1] * (k % q)) % q);
      base[j] = (unsigned char)((pw[0] + pw[L - 1]) % q);     // digit 0 and digit L-1
      TL[j] = 0; for (u64 b = 1; b < (1ULL << lo); b++) { int t = __builtin_ctzll(b); TL[b * NQ + j] = (unsigned char)((TL[(b & (b - 1)) * NQ + j] + pw[1 + t]) % q); }
      TH[j] = 0; for (u64 b = 1; b < (1ULL << hi); b++) { int t = __builtin_ctzll(b); TH[b * NQ + j] = (unsigned char)((TH[(b & (b - 1)) * NQ + j] + pw[1 + lo + t]) % q); }
    }
    for (u64 bh = 0; bh < (1ULL << hi); bh++) {
      for (int j = 0; j < NQ; j++) { int r = base[j] + TH[bh * NQ + j]; if (r >= Q[j]) r -= Q[j]; cj[j] = (unsigned char)r; }  // < q
      for (u64 bl = 0; bl < (1ULL << lo); bl++) {
        u64 bits = (bh << lo) | bl;
        if (np > 1 && bits % np != part) continue;
        pairs++;
        const unsigned char *tl = TL + bl * NQ;
        if (!isq[0][(cj[0] + tl[0]) & 63]) continue;          // q = 64: both terms < 64
        int j;
        for (j = 1; j < NQ; j++) {
          int r = cj[j] + tl[j];                               // < 2q
          if (r >= Q[j]) r -= Q[j];
          if (!isq[j][r]) break;
        }
        if (j == NQ) { printf("S %llu %llu\n", bits, k); surv++; }
      }
    }
  }
  printf("BSUM L=%d KB=%llu kmin=%llu part %llu/%llu pairs %llu survivors %llu\n", L, KB, kmin, part, np, pairs, surv);
  return 0;
}
