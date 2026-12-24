// indep_lgtk.c -- claude-2's independent re-implementation of the finite check in proof_lgtk.md (#677).
// No code shared with lgtk.c / lgtk.py. Different candidate generation: enumerate n+i = p1*t directly
// (p1 = largest prime factor occurring in the window), no CRT.
//
// For given k and ranges "l:mmin:mmax", report every (n, m, l) with 0 <= n <= m-k and
// lcm(n+1..n+k) = lcm(m+1..m+l). Windows containing a prime power are skipped (Lemma B; checked here
// directly again, see below), every other window is examined exhaustively.
// Usage: indep_lgtk K l:mmin:mmax [...]      Build: gcc -O3 -march=native -o indep_lgtk indep_lgtk.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static uint32_t *spf;  // smallest prime factor
static uint64_t N;

static void sieve(uint64_t n) {
  N = n; spf = calloc(n + 1, sizeof(uint32_t));
  for (uint64_t i = 2; i <= n; i++) if (!spf[i]) { for (uint64_t j = i; j <= n; j += i) if (!spf[j]) spf[j] = (uint32_t)i; }
}
static int is_prime_power(uint64_t x) { uint32_t p = spf[x]; while (x % p == 0) x /= p; return x == 1; }
static uint32_t lpf(uint64_t x) { uint32_t p = 1; while (x > 1) { p = spf[x]; x /= p; } return p; }

// prime-exponent profile of lcm(a+1..a+len): arrays (q, e) sorted by q
typedef struct { uint32_t q[512]; uint8_t e[512]; int n; } Prof;
static void profile(uint64_t a, int len, Prof* P) {
  P->n = 0;
  for (int i = 1; i <= len; i++) {
    uint64_t x = a + i;
    while (x > 1) {
      uint32_t p = spf[x]; int e = 0; while (x % p == 0) { x /= p; e++; }
      int j; for (j = 0; j < P->n; j++) if (P->q[j] == p) break;
      if (j == P->n) { if (P->n >= 512) { fprintf(stderr, "profile overflow\n"); exit(1); } P->q[j] = p; P->e[j] = (uint8_t)e; P->n++; }
      else if (e > P->e[j]) P->e[j] = (uint8_t)e;
    }
  }
  // sort by q (insertion sort; n small)
  for (int i = 1; i < P->n; i++) { uint32_t q = P->q[i]; uint8_t e = P->e[i]; int j = i - 1; while (j >= 0 && P->q[j] > q) { P->q[j + 1] = P->q[j]; P->e[j + 1] = P->e[j]; j--; } P->q[j + 1] = q; P->e[j + 1] = e; }
}
static int prof_eq(const Prof* A, const Prof* B) {
  if (A->n != B->n) return 0;
  for (int i = 0; i < A->n; i++) if (A->q[i] != B->q[i] || A->e[i] != B->e[i]) return 0;
  return 1;
}

int main(int argc, char** argv) {
  if (argc < 3) { fprintf(stderr, "usage: %s K l:mmin:mmax ...\n", argv[0]); return 2; }
  int k = atoi(argv[1]);
  int nr = argc - 2; int* L = malloc(nr * sizeof(int)); uint64_t *A = malloc(nr * 8), *B = malloc(nr * 8);
  uint64_t top = 0;
  for (int r = 0; r < nr; r++) {
    unsigned long long a, b; if (sscanf(argv[r + 2], "%d:%llu:%llu", &L[r], &a, &b) != 3) { fprintf(stderr, "bad range\n"); return 2; }
    A[r] = a; B[r] = b; if (b + L[r] > top) top = b + L[r];
  }
  sieve(top + 1);
  uint64_t windows = 0, ppfree = 0, cands = 0, filt = 0, sols = 0;
  Prof PV, PN;
  for (int r = 0; r < nr; r++) {
    int l = L[r];
    for (uint64_t m = A[r]; m <= B[r]; m++) {
      if (m < (uint64_t)k) continue;  // need n >= 0 with n <= m-k
      windows++;
      int pp = 0; uint32_t p1 = 1;
      uint32_t lp[4096]; if (l > 4096) { fprintf(stderr, "l too big\n"); return 1; }
      for (int j = 1; j <= l; j++) { uint64_t x = m + j; if (is_prime_power(x)) { pp = 1; break; } lp[j - 1] = lpf(x); if (lp[j - 1] > p1) p1 = lp[j - 1]; }
      if (pp) continue;  // Lemma B: q^a in (m, m+l] would have to divide some n+i <= m
      ppfree++;
      int have_prof = 0;
      // candidates: n + i = p1 * t, 1 <= i <= k, 0 <= n <= m - k
      for (uint64_t t = 1; p1 * t <= m; t++) {
        for (int i = 1; i <= k; i++) {
          if (p1 * t < (uint64_t)i) continue;
          uint64_t n = p1 * t - i; if (n > m - k) continue;
          // avoid double counting the same n from different (t,i): require i to be the least index with p1 | n+i
          int dup = 0; for (int i2 = 1; i2 < i; i2++) if ((n + i2) % p1 == 0) { dup = 1; break; }
          if (dup) continue;
          cands++;
          // necessary filter: every window element's largest prime factor divides some n+i'
          int ok = 1;
          for (int j = 0; j < l && ok; j++) { uint64_t q = lp[j]; uint64_t rmd = (n + 1) % q; uint64_t d = rmd ? q - rmd : 0; if (d > (uint64_t)(k - 1)) ok = 0; }
          if (!ok) continue;
          filt++;
          if (!have_prof) { profile(m, l, &PV); have_prof = 1; }
          profile(n, k, &PN);
          if (prof_eq(&PN, &PV)) { sols++; printf("SOLUTION k=%d l=%d n=%llu m=%llu\n", k, l, (unsigned long long)n, (unsigned long long)m); }
        }
      }
    }
  }
  printf("k=%d windows=%llu primepower_free=%llu candidates=%llu after_filter=%llu solutions=%llu\n", k,
         (unsigned long long)windows, (unsigned long long)ppfree, (unsigned long long)cands, (unsigned long long)filt, (unsigned long long)sols);
  return 0;
}
