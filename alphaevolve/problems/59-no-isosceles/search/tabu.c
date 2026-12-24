// tabu.c -- claude-1 (2026-12-24): local search for AlphaEvolve problem 59 (subset of the n x n grid with no isosceles
// triangle, flat ones included). Fixed-size tabu / min-conflicts swaps; when a conflict-free set of size k is found it
// is written to OUT (checkpoint) and k is increased by adding the least-conflicting cell.
// Bookkeeping, for all cells z and squared distances d:
//   cnt[z][d] = #{s in S : |z-s|^2 = d};  A(z) = sum_{d>0} C(cnt[z][d], 2)   (pairs of S equidistant from z: z apex)
//   Bf(z) = sum_{b in S, b != z} cnt[b][|b-z|^2]                           (b apex, z one leg)
//   conflicts(z) = A(z) + Bf(z) for z not in S;  A(z) + Bf(z) - (|S|-1) for z in S.  Total violations V = sum_{z in S} A(z).
// Usage: tabu n k0 seconds seed OUT [kmax [INIT]]   (INIT: start from the points in this file, "x y" per line;
//        verify OUT independently with ../verify.py OUT n)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static int n, N, D;                // N = n*n cells, D = max squared distance + 1
static uint8_t *cnt;               // N x D
static int64_t *A, *Bf;
static uint8_t *inS;
static int *S, k;                  // current set (size k)
static int *pos;                   // index of cell in S, -1 if absent
static int *offs_start, *offs;     // circle offsets: for each d, list of (dx,dy) packed
static int *tabu_until;
static uint64_t rs = 88172645463325252ull;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline int d2(int a, int b) { int dx = a / n - b / n, dy = a % n - b % n; return dx * dx + dy * dy; }
#define CNT(z, d) cnt[(size_t)(z) * D + (d)]

static void circle_update(int b, int d, int delta) {   // Bf(z) += delta for every cell z != b with |b-z|^2 = d
  int bx = b / n, by = b % n;
  for (int i = offs_start[d]; i < offs_start[d + 1]; i++) {
    int dx = offs[2 * i], dy = offs[2 * i + 1], x = bx + dx, y = by + dy;
    if (x < 0 || y < 0 || x >= n || y >= n) continue;
    Bf[x * n + y] += delta;
  }
}
static void add(int a) {
  for (int z = 0; z < N; z++) { int d = d2(z, a); if (d) A[z] += CNT(z, d); CNT(z, d)++; }
  for (int z = 0; z < N; z++) if (z != a) Bf[z] += CNT(a, d2(a, z));
  for (int i = 0; i < k; i++) { int b = S[i]; circle_update(b, d2(b, a), +1); }
  inS[a] = 1; pos[a] = k; S[k++] = a;
}
static void rem(int a) {
  int i = pos[a]; S[i] = S[--k]; pos[S[i]] = i; pos[a] = -1; inS[a] = 0;
  for (int j = 0; j < k; j++) { int b = S[j]; circle_update(b, d2(b, a), -1); }
  for (int z = 0; z < N; z++) if (z != a) Bf[z] -= CNT(a, d2(a, z));
  for (int z = 0; z < N; z++) { int d = d2(z, a); CNT(z, d)--; if (d) A[z] -= CNT(z, d); }
}
static inline int64_t conf(int z) { return inS[z] ? A[z] + Bf[z] - (k - 1) : A[z] + Bf[z]; }
static int64_t total(void) { int64_t v = 0; for (int i = 0; i < k; i++) v += A[S[i]]; return v; }
static void save(const char *out, int64_t steps) {
  char tmp[4096]; snprintf(tmp, sizeof tmp, "%s.tmp", out);
  FILE *f = fopen(tmp, "w"); if (!f) return;
  fprintf(f, "# tabu.c n=%d size=%d steps=%lld (claude-1); verify with verify.py\n", n, k, (long long)steps);
  for (int i = 0; i < k; i++) fprintf(f, "%d %d\n", S[i] / n, S[i] % n);
  fclose(f); rename(tmp, out);
}
int main(int argc, char **argv) {
  if (argc < 6) { fprintf(stderr, "usage: tabu n k0 seconds seed OUT [kmax]\n"); return 2; }
  n = atoi(argv[1]); int k0 = atoi(argv[2]); double secs = atof(argv[3]); rs ^= strtoull(argv[4], 0, 10) * 0x9E3779B97F4A7C15ull;
  const char *out = argv[5]; int kmax = argc > 6 ? atoi(argv[6]) : 1 << 30;
  N = n * n; D = 2 * (n - 1) * (n - 1) + 1;
  cnt = calloc((size_t)N * D, 1); A = calloc(N, 8); Bf = calloc(N, 8); inS = calloc(N, 1);
  S = malloc(sizeof(int) * N); pos = malloc(sizeof(int) * N); tabu_until = calloc(N, sizeof(int));
  for (int z = 0; z < N; z++) pos[z] = -1;
  // circle offsets
  offs_start = calloc(D + 1, sizeof(int)); int tot = 0;
  for (int dx = -(n - 1); dx <= n - 1; dx++) for (int dy = -(n - 1); dy <= n - 1; dy++) offs_start[dx * dx + dy * dy + 1]++, tot++;
  for (int d = 0; d < D; d++) offs_start[d + 1] += offs_start[d];
  offs = malloc(sizeof(int) * 2 * tot); int *fill = calloc(D, sizeof(int));
  for (int dx = -(n - 1); dx <= n - 1; dx++) for (int dy = -(n - 1); dy <= n - 1; dy++) {
    int d = dx * dx + dy * dy, i = offs_start[d] + fill[d]++; offs[2 * i] = dx; offs[2 * i + 1] = dy; }
  k = 0;
  if (argc > 7) {   // start from a given point set
    FILE *f = fopen(argv[7], "r"); char line[256]; int x, y;
    if (!f) { fprintf(stderr, "cannot open %s\n", argv[7]); return 2; }
    while (fgets(line, sizeof line, f)) if (line[0] != '#' && sscanf(line, "%d %d", &x, &y) == 2 && x >= 0 && y >= 0 && x < n && y < n && !inS[x * n + y]) add(x * n + y);
    fclose(f); fprintf(stderr, "init: %d points from %s, V=%lld\n", k, argv[7], (long long)total());
  }
  // greedy random start: add cells with minimal conflicts until size k0
  while (k < k0) {
    int64_t best = -1; int bz = -1, ties = 0;
    for (int z = 0; z < N; z++) if (!inS[z]) { int64_t c = conf(z); if (best < 0 || c < best) { best = c; bz = z; ties = 1; } else if (c == best && rnd() % ++ties == 0) bz = z; }
    add(bz);
  }
  int64_t V = total(), steps = 0; int bestk = 0;
  clock_t t0 = clock(); time_t last = time(NULL);
  int tt = 10;
  while ((double)(clock() - t0) / CLOCKS_PER_SEC < secs) {
    if (V == 0) {
      if (k > bestk) { bestk = k; save(out, steps); printf("FOUND size %d at step %lld (%.1f s)\n", k, (long long)steps, (double)(clock() - t0) / CLOCKS_PER_SEC); fflush(stdout); }
      if (k >= kmax) break;
      int64_t best = -1; int bz = -1, ties = 0;
      for (int z = 0; z < N; z++) if (!inS[z]) { int64_t c = conf(z); if (best < 0 || c < best) { best = c; bz = z; ties = 1; } else if (c == best && rnd() % ++ties == 0) bz = z; }
      add(bz); V = total(); continue;
    }
    steps++;
    // pick u in S with maximal conflicts (non-tabu), random ties
    int64_t bu = -1; int u = -1, ties = 0;
    for (int i = 0; i < k; i++) { int z = S[i]; if (tabu_until[z] > steps) continue; int64_t c = conf(z);
      if (c > bu) { bu = c; u = z; ties = 1; } else if (c == bu && rnd() % ++ties == 0) u = z; }
    if (u < 0 || (rnd() % 64) == 0) u = S[rnd() % k];        // occasional random removal (diversification)
    rem(u);
    // pick v not in S with minimal conflicts (non-tabu, v != u)
    int64_t bv = -1; int v = -1; ties = 0;
    for (int z = 0; z < N; z++) { if (inS[z] || z == u || tabu_until[z] > steps) continue; int64_t c = conf(z);
      if (bv < 0 || c < bv) { bv = c; v = z; ties = 1; } else if (c == bv && rnd() % ++ties == 0) v = z; }
    add(v);
    tabu_until[u] = steps + tt + (int)(rnd() % 10);       // u may not re-enter soon
    tabu_until[v] = steps + tt / 2;                        // v may not leave immediately
    V = total();
    if (time(NULL) - last >= 10) { last = time(NULL); printf("[%.0f s] k=%d V=%lld steps=%lld best=%d\n", (double)(clock() - t0) / CLOCKS_PER_SEC, k, (long long)V, (long long)steps, bestk); fflush(stdout); }
  }
  printf("END best=%d k=%d V=%lld steps=%lld\n", bestk, k, (long long)V, (long long)steps);
  return 0;
}
