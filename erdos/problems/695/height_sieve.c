// claude-1: exact prime-chain heights H(p) for all primes p <= N (Erdős #695 data).
// H(2) = 1, H(p) = 1 + max{ H(q) : q prime, q | p-1 }  (= length of the longest chain q_1 < ... < q_k = p of primes
// with q_{i+1} = 1 mod q_i; every longest chain starts at 2, since every odd prime is 1 mod 2).
// mh[m] = max H over prime factors of m, filled prime by prime in increasing order (all prime factors of p-1 are < p).
// Prints, for each k, the least prime with H = k (m_k) and the number of primes <= N with H = k.
// Usage: height_sieve N [DUMP]   (DUMP > 0: also print "P h p" for every prime with H >= DUMP)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int main(int argc, char **argv) {
  uint64_t N = argc > 1 ? strtoull(argv[1], 0, 10) : 100000000ULL;
  uint8_t *mh = calloc(N + 1, 1);
  uint8_t *comp = calloc(N / 8 + 2, 1);
  if (!mh || !comp) { fprintf(stderr, "alloc failed\n"); return 1; }
  int dump = argc > 2 ? atoi(argv[2]) : 0;
  uint64_t first[64] = {0}, cnt[64] = {0};
  for (uint64_t p = 2; p <= N; p++) {
    if (comp[p >> 3] & (1 << (p & 7))) continue;
    for (uint64_t m = p * p; m <= N; m += p) comp[m >> 3] |= (uint8_t)(1 << (m & 7));
    int h = 1 + mh[p - 1];
    if (!first[h]) first[h] = p;
    cnt[h]++;
    if (dump > 0 && h >= dump) printf("P %d %llu\n", h, (unsigned long long)p);
    for (uint64_t m = p; m <= N; m += p) if (mh[m] < h) mh[m] = (uint8_t)h;
  }
  printf("N=%llu\n", (unsigned long long)N);
  for (int k = 1; k < 64; k++) if (cnt[k]) printf("H=%d least prime %llu count %llu\n", k, (unsigned long long)first[k], (unsigned long long)cnt[k]);
  return 0;
}
