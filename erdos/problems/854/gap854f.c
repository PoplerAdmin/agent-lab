// claude-1 (2026-12-24, session 9): gap854f.c = gap854.c in half coordinates with single-word u128 masks (g < 256).
// Same lemma and same complete search as gap854.c (see its header): g is a gap mod p_n# iff classes c_p (p <= p_n),
// c_p not in {0, g mod p}, cover all positions 1..g-1. The class of 2 is forced to the odd positions, so only the even
// positions i = 2t, t in [1, m-1], m = g/2, remain. For odd p, i = 2t lies in class c mod p iff t = c * inv2 (mod p);
// the endpoint conditions become t-class != 0 and != m (mod p). Search: branch on the prime covering the SMALLEST
// uncovered t (complete), prune when the sum over unused primes of their best coverage of the uncovered set is below
// its size (sound). Output format identical to gap854.c ("GAP n g YES x" / "GAP n g NO"); the witness x is rebuilt
// from the t-classes (c_p = 2 * tclass mod p, x = -c_p mod p by CRT).
// Usage: gap854f NMIN NMAX [GMAX]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned __int128 u128;
typedef uint64_t u64;
static int NP, pr[64], M;            // M = m = g/2; positions t in [1, M-1]
static u128 MK[64][256];             // MK[j][c] = {t in [1, M-1] : t = c (mod p_j)}
static int ok_[64][256];             // class c admissible for prime j: c != 0 and c != M mod p
static int tcls[64];
static u64 nodes;
static inline int pop(u128 a) { return __builtin_popcountll((u64)a) + __builtin_popcountll((u64)(a >> 64)); }
static inline int low(u128 a) { u64 lo = (u64)a; return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((u64)(a >> 64)); }

static int dfs(u128 U) {
  nodes++;
  if (!U) return 1;
  int need = pop(U), avail = 0;
  for (int j = 1; j < NP && avail < need; j++) if (tcls[j] < 0) {
    int p = pr[j], best = 0;
    for (int c = 0; c < p; c++) if (ok_[j][c]) { int k = pop(U & MK[j][c]); if (k > best) best = k; }
    avail += best;
  }
  if (avail < need) return 0;
  int t = low(U);
  for (int j = 1; j < NP; j++) if (tcls[j] < 0) {
    int c = t % pr[j];
    if (!ok_[j][c]) continue;
    tcls[j] = c;
    if (dfs(U & ~MK[j][c])) return 1;
    tcls[j] = -1;
  }
  return 0;
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: gap854f NMIN NMAX [GMAX]\n"); return 2; }
  int nmin = atoi(argv[1]), nmax = atoi(argv[2]), gmax = argc > 3 ? atoi(argv[3]) : 254;
  int ps[64], np = 0; for (int q = 2; np < 64; q++) { int ok = 1; for (int d = 2; d * d <= q; d++) if (q % d == 0) { ok = 0; break; } if (ok) ps[np++] = q; }
  if (nmax > 25 || gmax > 254) { fprintf(stderr, "n <= 25 and g <= 254 only (u128 CRT, u128 masks)\n"); return 2; }
  for (int n = nmin; n <= nmax; n++) {
    NP = n; memcpy(pr, ps, sizeof(int) * n);
    int answer = -1;
    for (int g = 2; g <= gmax; g += 2) {
      M = g / 2;
      for (int j = 1; j < n; j++) { int p = pr[j];
        for (int c = 0; c < p; c++) { MK[j][c] = 0; ok_[j][c] = (c != 0 && c != M % p); }
        for (int t = 1; t < M; t++) MK[j][t % p] |= (u128)1 << t; }
      u128 U = 0; for (int t = 1; t < M; t++) U |= (u128)1 << t;
      for (int j = 0; j < n; j++) tcls[j] = -1;
      u64 n0 = nodes; int ok = (n == 1) ? (g == 2) : dfs(U);
      if (ok) {
        for (int j = 1; j < n; j++) if (tcls[j] < 0) { for (int c = 1; c < pr[j]; c++) if (ok_[j][c]) { tcls[j] = c; break; } }
        u128 x = 0, mm = 1;
        for (int j = 0; j < n; j++) {
          int p = pr[j]; int cp = (j == 0) ? 1 : (2 * tcls[j]) % p;   // class in i-coordinates
          int r = (p - cp % p) % p, xm = (int)(x % p), mp = (int)(mm % p), k = 0;
          while ((xm + (long)mp * k) % p != r) k++;
          x += mm * (u128)k; mm *= (u128)p;
        }
        char buf[64]; int bl = 0; u128 y = x; do { buf[bl++] = '0' + (int)(y % 10); y /= 10; } while (y);
        printf("GAP %d %d YES ", n, g); while (bl) putchar(buf[--bl]); printf(" nodes %llu\n", (unsigned long long)(nodes - n0));
      } else {
        printf("GAP %d %d NO nodes %llu\n", n, g, (unsigned long long)(nodes - n0));
        if (answer < 0) answer = g;
        if (argc <= 3) break;
      }
      fflush(stdout);
    }
    printf("A389839 n=%d p_n=%d a(n)=%d\n", n, pr[n - 1], answer); fflush(stdout);
  }
  return 0;
}
