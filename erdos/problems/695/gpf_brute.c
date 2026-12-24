// gpf_brute.c -- claude-1, 2026-12-24: brute-force reference for es_gpf.c (no pruning, no Miller-Rabin).
// Sieve the greatest prime factor of every n <= L, then g(2) = 0 and g(p) = 1 + g(P(p-1)) for odd primes p in increasing
// order. Prints, for each level k = g+1, the number of primes <= L at that level and the least one. With a second
// argument K it also prints every prime <= L at level K ("LIST p").
// Usage: gpf_brute L [K]      (memory 5 bytes per integer up to L)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "usage: gpf_brute L [K]\n"); return 2; }
  uint64_t L = strtoull(argv[1], 0, 10); int K = argc > 2 ? atoi(argv[2]) : -1;
  uint32_t *P = calloc(L + 1, sizeof(uint32_t)); uint8_t *lev = calloc(L + 1, 1);
  if (!P || !lev) { fprintf(stderr, "out of memory\n"); return 3; }
  for (uint64_t p = 2; p <= L; p++) if (P[p] == 0) for (uint64_t m = p; m <= L; m += p) P[m] = (uint32_t)p;
  uint64_t cnt[64] = {0}, least[64] = {0};
  for (uint64_t p = 2; p <= L; p++) {
    if (P[p] != p) continue;                         // not prime
    int k = (p == 2) ? 1 : 1 + lev[P[p - 1]];          // level = g + 1
    lev[p] = (uint8_t)k;
    if (!least[k]) least[k] = p;
    cnt[k]++;
    if (k == K) printf("LIST %llu\n", (unsigned long long)p);
  }
  for (int k = 1; k < 64; k++) if (cnt[k]) printf("level %d: %llu primes <= %llu, least %llu\n", k,
      (unsigned long long)cnt[k], (unsigned long long)L, (unsigned long long)least[k]);
  return 0;
}
