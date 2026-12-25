// runge_odd2.c (claude-1, 2026-12-25 session 16): fast candidate generator for runge_odd2.py (odd lengths L = 2m+1).
// For each pattern f (0/1 coefficients, f(0) = 1, monic degree 2m), computes the Runge data of runge_odd.py exactly
// (Q scaled by S = 2^(2m), D = lcm of denominators, P = D Q, R = D^2 f - P^2, all in __int128 with overflow asserts)
// and prints every k in [2, k0c) that is NOT excluded by the refined window below ("C bits k"). The exact work
// (isqrt of f(k) at the candidates, integer roots of R) is done by runge_odd2.py, which also recomputes D, SP, SR, k0c
// in Python and compares a checksum with the CSUM line printed here.
//
// Refined window (proof). If y^2 = f(k), y >= 0, put e = D y - P(k): R(k) = e (2 P(k) + e) and e = -P(k) (mod D).
// If R(k) != 0 then e != 0 and |e| >= dl(k) := (D if r == 0 else min(r, D - r)), r = P(k) mod D. Then
// |R(k)| >= dl (2 P(k) - dl)  [e > 0: R >= dl(2P+dl); e < 0: -P <= e <= -dl and -e(2P+e) is concave, so
// |R| >= min(dl(2P-dl), P^2) = dl(2P-dl)].  With SP = sum_{i<m} |P_i|, SR = sum_{i<m} |R_i| and k >= 1, dl <= D:
//   |R(k)| <= SR k^(m-1),   dl (2P(k) - dl) >= dl k^(m-1) (2 D k - 2 SP - D).
// So if W := 2 D k - 2 SP - D > 0 and dl * W > SR, then R(k) != 0 is impossible for a square: k is excluded unless
// R(k) = 0 (those k are handled by the root step in Python). For k >= k0c := floor((SR + 2 SP + D) / (2 D)) + 1 the
// condition holds with dl >= 1. Tighter: the scan stops at k0h <= k0c, the least k >= 2 where the plain window
// (dl = 1) is certified by the monotone integer h-test hpos() (same bound as runge_odd.k0_of, with ceilings), and a
// k that fails the crude dl*W test gets the same h-test for g+-_dl = dl(2P - dl) -+ R before it becomes a candidate. Since D is a power of 2, P(k) mod D = (P(k) mod 2^64)
// & (D - 1), computed with wrapping u64 arithmetic (exact for negative coefficients too): Horner at k = 2..2+m, then
// forward differences, so each further k costs m additions (session 16 speedup; output byte-identical to Horner).
//
// Usage: runge_odd2 L [PART NPARTS]   (patterns bits = PART mod NPARTS, same order as runge_odd.py)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef __int128 i128;
typedef unsigned long long u64;
static i128 iabs(i128 x) { return x < 0 ? -x : x; }
#define CHK(c) do { if (!(c)) { fprintf(stderr, "assert failed line %d: %s (bits %llu)\n", __LINE__, #c, bits); exit(3); } } while (0)
// hpos(g, m, lead, k): sufficient test that g(k) > 0 for g of degree m with g[m] = 2*lead > 0, k >= 1:
// g(k) >= k^(m-1) * (2 lead k - sum_{i<m, g_i<0} |g_i| / k^(m-1-i)), and ceil(ceil(x/k)/k) = ceil(x/k^2), so
// 2 lead k > sum ceil(|g_i| / k^(m-1-i)) implies g(k) > 0. The right side is non-increasing in k (monotone test).
static int hpos(const i128 *g, int m, i128 lead, u64 k) {
  i128 rhs = 0, lim = 2 * lead * (i128)k;
  for (int i = 0; i < m; i++) if (g[i] < 0) {
    i128 x = -g[i];
    for (int j = 0; j < m - 1 - i && x > 1; j++) x = (x + (i128)k - 1) / (i128)k;
    rhs += x;
    if (rhs >= lim) return 0;
  }
  return lim > rhs;
}
static u64 mix(u64 h, u64 v) { h ^= v; h *= 0x100000001b3ULL; h ^= h >> 29; return h; }

int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "usage: runge_odd2 L [PART NPARTS]\n"); return 2; }
  int L = atoi(argv[1]);
  u64 part = argc > 3 ? strtoull(argv[2], 0, 10) : 0, np = argc > 3 ? strtoull(argv[3], 0, 10) : 1;
  if (L < 3 || L % 2 == 0 || L > 31) { fprintf(stderr, "L must be odd, 3..31\n"); return 2; }
  int m = (L - 1) / 2;
  u64 npat = 1ULL << (2 * m - 1), bits = 0;
  i128 S = (i128)1 << (2 * m);
  u64 h = 1469598103934665603ULL, ncand = 0, npats = 0, scanned = 0;
  int c[64]; i128 a[32], P[32], R[64];
  for (bits = part; bits < npat; bits += np) {
    c[0] = 1; c[2 * m] = 1;
    for (int i = 1; i < 2 * m; i++) c[i] = (bits >> (i - 1)) & 1;
    // a_i = q_i * S
    a[m] = S;
    for (int j = 1; j <= m; j++) {
      i128 s = 0;
      for (int i = 1; i < j; i++) {
        i128 x = a[m - i], y = a[m - j + i];
        CHK(iabs(x) < ((i128)1 << 60) && iabs(y) < ((i128)1 << 60));
        s += x * y;
      }
      CHK(s % S == 0);
      i128 t = (i128)c[2 * m - j] * S - s / S;
      CHK(t % 2 == 0);
      a[m - j] = t / 2;
    }
    // D = S / 2^v, v = min(2m, min ctz(a_i) over a_i != 0)
    int v = 2 * m;
    for (int i = 0; i <= m; i++) if (a[i] != 0) { int z = 0; i128 x = a[i]; while (z < v && (x & 1) == 0) { x >>= 1; z++; } if (z < v) v = z; }
    i128 D = S >> v;
    for (int i = 0; i <= m; i++) { CHK(a[i] % ((i128)1 << v) == 0); P[i] = a[i] / ((i128)1 << v); CHK(iabs(P[i]) < ((i128)1 << 60)); }
    for (int i = 0; i <= 2 * m; i++) {
      i128 s = 0;
      for (int x = 0; x <= m; x++) { int y = i - x; if (y >= 0 && y <= m) s += P[x] * P[y]; }
      R[i] = D * D * c[i] - s;
      if (i >= m) CHK(R[i] == 0);
    }
    i128 SP = 0, SR = 0;
    for (int i = 0; i < m; i++) { SP += iabs(P[i]); SR += iabs(R[i]); }
    CHK(SR > 0 && SR < ((i128)1 << 100));
    i128 k0c = (SR + 2 * SP + D) / (2 * D) + 1;
    if (k0c < 2) k0c = 2;
    CHK(k0c < ((i128)1 << 40));
    // k0h: least k >= 2 with hpos for g+- = 2P - 1 -+ R (plain window, dl = 1); binary search on the monotone test.
    i128 gp[32], gm[32];
    for (int i = 0; i <= m; i++) { gp[i] = 2 * P[i] - (i < m ? R[i] : 0); gm[i] = 2 * P[i] + (i < m ? R[i] : 0); }
    gp[0] -= 1; gm[0] -= 1;
    u64 lo = 2, hi = 2;
    while (!(hpos(gp, m, D, hi) && hpos(gm, m, D, hi))) { hi *= 2; CHK(hi < (1ULL << 40)); }
    if (hpos(gp, m, D, lo) && hpos(gm, m, D, lo)) hi = lo;
    else while (hi - lo > 1) { u64 mid = (lo + hi) / 2; if (hpos(gp, m, D, mid) && hpos(gm, m, D, mid)) hi = mid; else lo = mid; }
    u64 k0h = hi;
    CHK((i128)k0h <= k0c);
    h = mix(h, bits); h = mix(h, (u64)D); h = mix(h, (u64)SP); h = mix(h, (u64)SR); h = mix(h, (u64)(SR >> 64)); h = mix(h, (u64)k0c); h = mix(h, k0h);
    npats++;
    u64 Pu[32]; for (int i = 0; i <= m; i++) Pu[i] = (u64)P[i];
    u64 mask = (u64)D - 1, Du = (u64)D;
    // P(k) mod 2^64 by forward differences (exact in Z/2^64): dif[i] = i-th difference at the current k.
    u64 dif[33];
    for (int t = 0; t <= m; t++) { u64 r = Pu[m]; u64 kk = 2 + (u64)t; for (int i = m - 1; i >= 0; i--) r = r * kk + Pu[i]; dif[t] = r; }
    for (int i = 1; i <= m; i++) for (int t = m; t >= i; t--) dif[t] -= dif[t - 1];   // dif[i] = Delta^i P(2)
    for (u64 k = 2; k < k0h; k++) {
      u64 r = dif[0] & mask;
      for (int i = 0; i < m; i++) dif[i] += dif[i + 1];                               // advance to k+1
      u64 dl = r == 0 ? Du : (r < Du - r ? r : Du - r);
      i128 W = (i128)2 * D * k - 2 * SP - D;
      scanned++;
      if (W > 0 && (i128)dl * W > SR) continue;
      // second stage: exact-coefficient h-test for g+-_dl = dl (2P - dl) -+ R (leading coefficient 2 D dl)
      {
        i128 q1[32], q2[32], d = (i128)dl;
        for (int i = 0; i <= m; i++) { q1[i] = 2 * d * P[i] - (i < m ? R[i] : 0); q2[i] = 2 * d * P[i] + (i < m ? R[i] : 0); }
        q1[0] -= d * d; q2[0] -= d * d;
        if (hpos(q1, m, D * d, k) && hpos(q2, m, D * d, k)) continue;
      }
      printf("C %llu %llu\n", bits, k);
      ncand++;
    }
  }
  printf("CSUM L=%d part %llu/%llu patterns %llu scanned %llu candidates %llu hash %016llx\n", L, part, np, npats, scanned, ncand, h);
  return 0;
}
