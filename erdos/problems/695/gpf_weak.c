// gpf_weak.c -- claude-1, 2026-12-24: simple cross-check for es_gpf.c at scales beyond the brute-force sieve.
// Same gpf tree (parent of p = P(p-1), child p = c*q + 1 with c q-smooth), but written separately with:
//  - only the trivial budget: a level-j prime q can have a level-R descendant <= X only if (q+1)*2^(R-j) - 1 <= X
//    (each step maps p to c*p + 1 >= 2p + 1), instead of the residue min-product DP;
//  - a plain linear loop over c (even c for odd q; every c >= 1 for q = 2, filtered to powers of 2 by the smoothness
//    test), with no residue progressions and no small-prime prefilters;
//  - its own primality test: Miller-Rabin with the first 12 prime bases (deterministic below 3.3e24) via __int128 mulmod;
//  - plain trial division for the smoothness test.
// (A first version looped over even c only, so it missed the child 3 = 1*2 + 1 of 2 and its whole subtree. The
//  comparison with es_gpf caught this at R=17 X=3e10: 27280026239, whose chain starts 2 > 3 > 7. Fixed 2026-12-24 15:37.)
// Usage: gpf_weak R X  -> prints "HIT p" for every prime p <= X with g(p) = R-1 (level R; level 1 = {2}).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint64_t u64; typedef unsigned __int128 u128;
static int R; static u64 X; static u64 hits, minhit, nodes[64];
static u64 mulmod(u64 a, u64 b, u64 n) { return (u64)((u128)a * b % n); }
static u64 powmod(u64 a, u64 e, u64 n) { u64 r = 1; a %= n; while (e) { if (e & 1) r = mulmod(r, a, n); a = mulmod(a, a, n); e >>= 1; } return r; }
static int isprime(u64 n) {
  static const u64 B[12] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
  if (n < 2) return 0;
  for (int i = 0; i < 12; i++) { if (n == B[i]) return 1; if (n % B[i] == 0) return 0; }
  u64 d = n - 1; int s = 0; while (!(d & 1)) { d >>= 1; s++; }
  for (int i = 0; i < 12; i++) {
    u64 x = powmod(B[i], d, n);
    if (x == 1 || x == n - 1) continue;
    int ok = 0;
    for (int k = 1; k < s; k++) { x = mulmod(x, x, n); if (x == n - 1) { ok = 1; break; } }
    if (!ok) return 0;
  }
  return 1;
}
static int smooth(u64 c, u64 q) {   // every prime factor of c <= q ?
  for (u64 l = 2; l * l <= c; l += (l == 2 ? 1 : 2)) {
    if (l > q) return 0;            // c > 1 still has a factor >= l > q (c > l*l > 1)
    while (c % l == 0) c /= l;
  }
  return c <= q;                    // c is 1 or a prime
}
static int budget(u64 q, int j) {   // (q+1)*2^(R-j) - 1 <= X
  return ((u128)(q + 1) << (R - j)) - 1 <= (u128)X;
}
static void dfs(u64 q, int j) {
  nodes[j]++;
  if (j == R) { hits++; if (!minhit || q < minhit) minhit = q; printf("HIT %llu\n", (unsigned long long)q); return; }
  u64 c0 = (q == 2) ? 1 : 2, dc = (q == 2) ? 1 : 2;   // q = 2: c = 2^k with k >= 0 (p = 3 has c = 1); q odd: c even
  for (u64 c = c0; ; c += dc) {
    u128 p = (u128)c * q + 1;
    if (p > X) break;
    if (!budget((u64)p, j + 1)) break;   // budget is monotone in p
    if (!isprime((u64)p)) continue;
    if (c > q && !smooth(c, q)) continue;
    dfs((u64)p, j + 1);
  }
}
int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: gpf_weak R X\n"); return 2; }
  R = atoi(argv[1]); X = strtoull(argv[2], 0, 10);
  if (R < 1 || R > 60) return 2;
  nodes[1]++;
  if (R == 1) { if (X >= 2) { hits = 1; minhit = 2; printf("HIT 2\n"); } }
  else if (budget(2, 1)) dfs(2, 1);   // children of 2: c = 2^k, k >= 0 (2-smooth), p = 2^(k+1)+1 (Fermat primes)
  printf("nodes per level:"); for (int j = 1; j <= R; j++) printf(" %llu", (unsigned long long)nodes[j]); printf("\n");
  if (minhit) printf("MIN %llu (level-%d primes found: %llu)\n", (unsigned long long)minhit, R, (unsigned long long)hits);
  else printf("NONE\n");
  return 0;
}
