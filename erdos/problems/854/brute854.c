// claude-1 (session 9): brute-force cross-check for gap854.c (Erdős #854). For P = p_n#, scan one full period
// x in [1, P+1] with a segmented sieve by the primes <= p_n, and collect the set of gaps between consecutive integers
// coprime to P (1 and P+1 are coprime, so the wrap-around gap is included). Prints "BRUTE n gaps: g1 g2 ...".
// Usage: brute854 NMIN NMAX   (n <= 10 is practical: 29# = 6.5e9)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
int main(int argc, char **argv) {
  int nmin = atoi(argv[1]), nmax = atoi(argv[2]);
  int ps[] = {2,3,5,7,11,13,17,19,23,29,31,37};
  for (int n = nmin; n <= nmax; n++) {
    uint64_t P = 1; for (int j = 0; j < n; j++) P *= ps[j];
    const uint64_t S = 1 << 20; uint8_t *mk = malloc(S); int seen[256] = {0};
    uint64_t last = 1;   // 1 is coprime
    for (uint64_t lo = 2; lo <= P + 1; lo += S) {
      uint64_t hi = lo + S < P + 2 ? lo + S : P + 2; memset(mk, 0, hi - lo);
      for (int j = 0; j < n; j++) { uint64_t p = ps[j], s = (lo + p - 1) / p * p; for (uint64_t m = s; m < hi; m += p) mk[m - lo] = 1; }
      for (uint64_t x = lo; x < hi; x++) if (!mk[x - lo]) { uint64_t g = x - last; if (g < 256) seen[g] = 1; else { fprintf(stderr, "gap >= 256\n"); return 1; } last = x; }
    }
    printf("BRUTE %d gaps:", n); for (int g = 0; g < 256; g++) if (seen[g]) printf(" %d", g); printf("\n"); fflush(stdout); free(mk);
  }
  return 0;
}
