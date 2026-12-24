// claude-1 (2026-12-24, session 9): Erdős #854 / OEIS A389839, A331118.
// Which even g occur as a gap between consecutive integers coprime to P = p_n# (the n-th primorial)?
//
// Lemma (exact reformulation). g occurs iff there are residue classes c_p (mod p), one for every prime p <= p_n, with
// c_p != 0 and c_p != g (mod p), whose union covers every position i in [1, g-1].
// Proof: if x, x+g are coprime to P and x+1..x+g-1 are not, put c_p = -x mod p; position i is covered by p iff
// p | x+i, c_p != 0 since p does not divide x, and c_p != g since p does not divide x+g. Conversely, given such classes,
// CRT gives x mod P with x = -c_p (mod p), and then x, x+g are coprime to P and every x+i (0<i<g) is not. Consecutive
// coprimes x < x+g with no coprime in between is exactly "gap g". (Gaps are taken over all integers; by periodicity
// mod P this is the same set as the gaps of the reduced residue system including the wrap-around.)
// For p = 2 the class is forced: c_2 = 1 (odd positions), as g is even.
//
// Search: depth-first exact-cover search. Take the SMALLEST uncovered position i (-DMC: the most constrained one, i.e.
// fewest admissible unused primes; also complete, but slower here: 1.19M vs 0.52M nodes for n=13, g=76); in every valid assignment some
// prime p covers it, with c_p = i mod p, so branching over the unused primes p with (i mod p) not in {0, g mod p}
// is complete. Primes that are never chosen keep some class avoiding {0, g}, which exists for p >= 3 and can only
// cover more. Pruning: if the sum over unused primes of their best possible coverage of the uncovered set is less
// than its size, no completion exists (sound upper bound).
// Output per (n, g): "GAP n g YES x" with a witness x (0 <= x < P), or "GAP n g NO". A389839(n) = smallest g with NO.
// Usage: gap854 NMIN NMAX [GMAX]   (prints, for each n, all even g up to the first NO, or up to GMAX)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned __int128 u128;
typedef uint64_t u64;
#define W 12   // bitset words: positions < 768
typedef struct { u64 w[W]; } bs;
static int NP; static int pr[200];
static int G; static int nw;
static u64 nodes;
static int cls[200];   // chosen class per prime index, -1 = free

static inline int bs_empty(const bs *a) { for (int i = 0; i < nw; i++) if (a->w[i]) return 0; return 1; }
static inline int bs_pop(const bs *a) { int c = 0; for (int i = 0; i < nw; i++) c += __builtin_popcountll(a->w[i]); return c; }
static inline int bs_low(const bs *a) { for (int i = 0; i < nw; i++) if (a->w[i]) return 64 * i + __builtin_ctzll(a->w[i]); return -1; }
// class masks for the current g: MK[j][c] = positions i in [1, g-1] with i = c (mod p_j); rebuilt per g
static bs *MK[200];
static void build_masks(void) {
  for (int j = 0; j < NP; j++) {
    int p = pr[j]; MK[j] = realloc(MK[j], sizeof(bs) * p); memset(MK[j], 0, sizeof(bs) * p);
    for (int i = 1; i < G; i++) MK[j][i % p].w[i >> 6] |= 1ull << (i & 63);
  }
}
static inline int and_pop(const bs *a, const bs *b) { int c = 0; for (int i = 0; i < nw; i++) c += __builtin_popcountll(a->w[i] & b->w[i]); return c; }

static int dfs(const bs *U) {
  nodes++;
  if (bs_empty(U)) return 1;
  int need = bs_pop(U), avail = 0;
  for (int j = 1; j < NP && avail < need; j++) if (cls[j] < 0) {
    int p = pr[j], best = 0, gp = G % p;
    for (int c = 1; c < p; c++) if (c != gp) { int k = and_pop(U, &MK[j][c]); if (k > best) best = k; }
    avail += best;
  }
  if (avail < need) return 0;
  int i = bs_low(U);
#ifdef MC
  // most-constrained uncovered position (fewest admissible unused primes); complete for the same reason as the
  // smallest position: every valid assignment covers it by one of its admissible primes.
  { int bestn = 1 << 30;
    for (int wd = 0; wd < nw; wd++) for (u64 b = U->w[wd]; b; b &= b - 1) {
      int q = 64 * wd + __builtin_ctzll(b), cnt = 0;
      for (int j = 1; j < NP; j++) if (cls[j] < 0) { int c = q % pr[j]; if (c != 0 && c != G % pr[j]) cnt++; }
      if (cnt < bestn) { bestn = cnt; i = q; if (cnt == 0) return 0; }
    } }
#endif
  for (int j = 1; j < NP; j++) if (cls[j] < 0) {
    int p = pr[j], c = i % p;
    if (c == 0 || c == G % p) continue;
    bs V; for (int wd = 0; wd < nw; wd++) V.w[wd] = U->w[wd] & ~MK[j][c].w[wd];
    cls[j] = c;
    if (dfs(&V)) return 1;
    cls[j] = -1;
  }
  return 0;
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: gap854 NMIN NMAX [GMAX]\n"); return 2; }
  int nmin = atoi(argv[1]), nmax = atoi(argv[2]), gmax = argc > 3 ? atoi(argv[3]) : 1 << 30;
  int ps[200], np = 0; for (int q = 2; np < 200; q++) { int ok = 1; for (int d = 2; d * d <= q; d++) if (q % d == 0) { ok = 0; break; } if (ok) ps[np++] = q; }
  for (int n = nmin; n <= nmax; n++) {
    NP = n; memcpy(pr, ps, sizeof(int) * n);
    u128 P = 1; for (int j = 0; j < n; j++) P *= (u128)pr[j];
    if (n > 25) { fprintf(stderr, "n > 25: P overflows the CRT arithmetic used here\n"); return 2; }
    int answer = -1;
    for (int g = 2; g <= gmax; g += 2) {
      G = g; nw = (g + 63) / 64; if (nw > W) { fprintf(stderr, "g too large\n"); return 2; }
      bs U; memset(&U, 0, sizeof U);
      for (int i = 2; i < g; i += 2) U.w[i >> 6] |= 1ull << (i & 63);   // p = 2 covers the odd positions (forced)
      for (int j = 0; j < n; j++) cls[j] = -1;
      cls[0] = 1; build_masks();
      u64 n0 = nodes; int ok = (n == 1) ? (g == 2) : dfs(&U);   // P = 2: odd numbers, only gap 2
      if (ok) {
        // free primes: any class avoiding {0, g mod p}
        for (int j = 1; j < n; j++) if (cls[j] < 0) { int p = pr[j]; for (int c = 1; c < p; c++) if (c != g % p) { cls[j] = c; break; } }
        // CRT: x = -c_p (mod p)
        u128 x = 0, m = 1;
        for (int j = 0; j < n; j++) {
          int p = pr[j]; int r = ((p - cls[j] % p) % p);
          // find t with x + m t = r (mod p)
          int xm = (int)(x % p), mm = (int)(m % p), t = 0;
          while ((xm + (long)mm * t) % p != r) t++;
          x += m * (u128)t; m *= (u128)p;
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
