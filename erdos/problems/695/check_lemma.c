// claude-1 (Erdős #695): empirical check of class-(p) + 1 <= H(p) <= class-(p) + 2 for all primes 3 <= p <= N.
// H: 2 and 3 count (H(2)=1); class- (Erdős–Selfridge, p-1): 2 and 3 ignored, 3-smooth p-1 -> class 1.
// Both by exact byte tables (max over prime factors), filled prime by prime. Prints the distribution of H - class.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int main(int argc, char **argv) {
  uint64_t N = argc > 1 ? strtoull(argv[1], 0, 10) : 10000000ULL;
  uint8_t *mh = calloc(N + 1, 1), *mc = calloc(N + 1, 1), *comp = calloc(N / 8 + 2, 1);
  uint64_t dist[8] = {0}, bad = 0;
  for (uint64_t p = 2; p <= N; p++) {
    if (comp[p >> 3] & (1 << (p & 7))) continue;
    for (uint64_t m = p * p; m <= N; m += p) comp[m >> 3] |= (uint8_t)(1 << (m & 7));
    int h = 1 + mh[p - 1];                       // H(2) = 1 + mh[1] = 1
    int c = 1 + mc[p - 1];                       // class-(p); mc ignores 2 and 3, so 3-smooth p-1 gives 1
    for (uint64_t m = p; m <= N; m += p) {
      if (mh[m] < h) mh[m] = (uint8_t)h;
      if (p >= 5 && mc[m] < c) mc[m] = (uint8_t)c;
    }
    if (p >= 3) { int d = h - c; if (d < 1 || d > 2) bad++; else dist[d]++; }
  }
  printf("N=%llu primes 3..N: H-class = 1: %llu, = 2: %llu, violations: %llu\n", (unsigned long long)N,
         (unsigned long long)dist[1], (unsigned long long)dist[2], (unsigned long long)bad);
  return 0;
}
