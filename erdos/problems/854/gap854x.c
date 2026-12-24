// claude-1 (2026-12-24, session 10): gap854x.c = gap854f.c (half coordinates, u128 masks) + three exact search
// improvements. Erdős #854 / OEIS A389839, A331118.
//
// Lemma (gap854.c header): even g is a gap between consecutive integers coprime to p_n# iff there are classes c_p
// (mod p), p <= p_n, c_p not in {0, g mod p}, covering every i in [1, g-1]. p = 2 is forced onto the odd i; for odd p
// write i = 2t, t in [1, M-1], M = g/2; then i = c (mod p) iff t = c/2 (mod p), and the forbidden t-classes are 0 and
// M mod p.
//
// Search (complete): take the smallest uncovered t; in every solution some prime covers it.
//  (1) EXCLUSION BRANCHING. The unused primes j_1 < j_2 < ... that may cover t are tried in order; in the branch of j_k,
//      the primes j_1..j_{k-1} are additionally forbidden the class t mod p (so they do not cover t). Every solution
//      that agrees with the current node lies in exactly one branch: the one of the FIRST prime (in loop order) whose
//      class covers t. The restrictions are undone on return. Without (1) the same assignment set can be reached along
//      several paths whenever two chosen primes cover a common position.
//  (2) REFLECTION SYMMETRY t -> M - t maps [1, M-1] onto itself and the forbidden set {0, M} onto itself, so it maps
//      solutions to solutions (class c -> M - c mod p for every p). The classes of 3 and 5 are fixed at the top by
//      enumeration, and only one pair per orbit {v, sigma(v)} is searched: the smaller of the two in a fixed order, or
//      v itself when sigma(v) = v (sigma(v) is allowed whenever v is). If a solution S exists, S or sigma(S) has the
//      kept pair, so a NO stays a proof. (-DNOSYM disables (2).)
//  (3) DEAD POSITIONS. If some uncovered t can be covered by no unused prime (all its classes forbidden), prune.
//  Bound (as gap854.c): if the sum over unused primes of their best coverage of the uncovered set, over allowed
//  classes only, is below its size, prune. Sound: in any completion each unused prime covers at most that much.
// Output format identical to gap854.c: "GAP n g YES x nodes N" (x = witness, 0 <= x < p_n#, re-checkable with gcds)
// or "GAP n g NO nodes N"; then "A389839 n=.. p_n=.. a(n)=..". Witness classes for primes that the search left free
// are any class avoiding {0, M mod p} (the exclusion restrictions are search artefacts, not constraints).
// Usage: gap854x NMIN NMAX [GMAX]   (n <= 25, g <= 254)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned __int128 u128;
typedef uint64_t u64;
static int NP, pr[64], M;
static u128 MK[64][128];   // MK[j][c] = {t in [1, M-1] : t = c (mod p_j)}, bit t
static u128 forb[64];      // forbidden t-classes of prime j (bit c): 0, M mod p, plus exclusion restrictions
static int tcls[64];
static u64 nodes;
static inline int pop(u128 a) { return __builtin_popcountll((u64)a) + __builtin_popcountll((u64)(a >> 64)); }
static inline int low(u128 a) { u64 lo = (u64)a; return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((u64)(a >> 64)); }

static int dfs(u128 U) {
  nodes++;
  if (!U) return 1;
  int need = pop(U), avail = 0;
  u128 cov = 0;
  for (int j = 1; j < NP; j++) if (tcls[j] < 0) {
    int p = pr[j], best = 0;
    for (int c = 0; c < p; c++) if (!((forb[j] >> c) & 1)) {
      u128 m = U & MK[j][c]; cov |= m;
      int k = pop(m); if (k > best) best = k;
    }
    avail += best;
  }
  if (avail < need) return 0;
#ifndef NODEAD
  if (U & ~cov) return 0;
#endif
  int t = low(U);
  int idx[64], ns = 0; u128 sv[64]; int res = 0;
  for (int j = 1; j < NP; j++) if (tcls[j] < 0) {
    int c = t % pr[j];
    if ((forb[j] >> c) & 1) continue;
    tcls[j] = c;
    if (dfs(U & ~MK[j][c])) { res = 1; break; }
    tcls[j] = -1;
    idx[ns] = j; sv[ns++] = forb[j]; forb[j] |= (u128)1 << c;   // exclusion for the later siblings
  }
  while (ns) { ns--; forb[idx[ns]] = sv[ns]; }
  return res;
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: gap854x NMIN NMAX [GMAX]\n"); return 2; }
  int nmin = atoi(argv[1]), nmax = atoi(argv[2]), gmax = argc > 3 ? atoi(argv[3]) : 254;
  int ps[64], np = 0; for (int q = 2; np < 64; q++) { int ok = 1; for (int d = 2; d * d <= q; d++) if (q % d == 0) { ok = 0; break; } if (ok) ps[np++] = q; }
  if (nmax > 25 || gmax > 254) { fprintf(stderr, "n <= 25 and g <= 254 only (u128 CRT, u128 masks)\n"); return 2; }
  for (int n = nmin; n <= nmax; n++) {
    NP = n; memcpy(pr, ps, sizeof(int) * n);
    int answer = -1;
    for (int g = 2; g <= gmax; g += 2) {
      M = g / 2;
      for (int j = 1; j < n; j++) { int p = pr[j];
        for (int c = 0; c < p; c++) MK[j][c] = 0;
        for (int t = 1; t < M; t++) MK[j][t % p] |= (u128)1 << t; }
      u128 FULL = 0; for (int t = 1; t < M; t++) FULL |= (u128)1 << t;
      u64 n0 = nodes; int ok = 0;
      if (n == 1) ok = (g == 2);
      else if (n == 2 || n == 3 || M < 2) {   // tiny cases: no symmetry fixing
        for (int j = 0; j < n; j++) { tcls[j] = -1; forb[j] = 0; }
        for (int j = 1; j < n; j++) forb[j] = ((u128)1 << 0) | ((u128)1 << (M % pr[j]));
        ok = dfs(FULL);
      } else {
        // enumerate (c3, c5) allowed, keep one per reflection orbit
        for (int c3 = 1; c3 < 3 && !ok; c3++) for (int c5 = 1; c5 < 5 && !ok; c5++) {
          if (c3 == M % 3 || c5 == M % 5) continue;
          int r3 = ((M - c3) % 3 + 3) % 3, r5 = ((M - c5) % 5 + 5) % 5;
#ifndef NOSYM
          if (r3 * 5 + r5 < c3 * 5 + c5) continue;   // the orbit partner (r3, r5) is smaller: it is searched instead
#endif
          for (int j = 0; j < n; j++) { tcls[j] = -1; forb[j] = 0; }
          for (int j = 1; j < n; j++) forb[j] = ((u128)1 << 0) | ((u128)1 << (M % pr[j]));
          tcls[1] = c3; tcls[2] = c5;
          ok = dfs(FULL & ~MK[1][c3] & ~MK[2][c5]);
        }
      }
      if (ok) {
        for (int j = 1; j < n; j++) if (tcls[j] < 0) { int p = pr[j]; for (int c = 1; c < p; c++) if (c != M % p) { tcls[j] = c; break; } }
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
