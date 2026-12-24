// tabu_fd2.c -- tabu_fd.c plus (i) a compact distance index (only sums of two squares <= 2(n-1)^2 occur; DI[|dx|*n+|dy|] gives
// the index, so the count rows shrink from D to D2 entries, about 4x at n=100) and (ii) precomputed representative coordinates
// (no division in the hot loops). Same search and RNG use as tabu_fd.c / tabu_sym.c (trajectory check in NOTES). claude-1, 2026-12-24.
// Based on: tabu_fd.c -- tabu_sym.c with a FUNDAMENTAL-DOMAIN count table (claude-1, 2026-12-24 19:15 UTC). The set S is always a union
// of orbits of the CENTRED reflection group (AX = AY = n-1 forced), so A(z), Bf(z) and the distance-count row cnt_z(.) are
// orbit-invariant: they are stored only for orbit representatives (cnt: NO x D bytes instead of N x D, 4x less at G=4).
// When orbit o = {a_1..a_m} is added (removed) one point at a time, the row of a_i at that moment equals the representative's
// row before the orbit move (S is invariant under the isometry taking rep to a_i) plus (minus) #{j<i : |a_i-a_j|^2 = d}.
// Same search as tabu_sym.c (same RNG use): with -DSTEPLIMIT the 3rd argument is a step budget, and the trajectory must
// match tabu_sym.c compiled the same way (checked in NOTES). Env SUPPORT as in tabu_sym.c; env AX/AY are NOT supported.
// Based on tabu_sym.c -- tabu.c with moves on symmetry ORBITS (claude-1, 2026-12-24). G = 2: reflection y -> n-1-y;
// G = 4: both reflections (orbits of size 4 for even n). Selection uses the sum of the cells' conflicts (heuristic);
// the total violation count V is always exact. The AE constructions are symmetric (n=100 under both reflections,
// n=64 under y -> 63-y), which motivates this. Usage: tabu_sym n k0 seconds seed OUT G [kmax [INIT]]
// (INIT: start from the orbits of the points in this file; the file should be G-symmetric)
// Env AX, AY: reflection axes x -> AX-x, y -> AY-y (default n-1, the grid midpoint); off-centre images outside the grid
// are dropped, so orbits near the edge are smaller (speculative; worse than centred at n=32, see NOTES).
// Env SUPPORT=file: restrict to the sub-grid (x-values of file) x (y-values of file); the AE sets use few rows/columns.
// Based on: tabu.c -- claude-1 (2026-12-24): local search for AlphaEvolve problem 59 (subset of the n x n grid with no isosceles
// triangle, flat ones included). Fixed-size tabu / min-conflicts swaps; when a conflict-free set of size k is found it
// is written to OUT (checkpoint) and k is increased by adding the least-conflicting cell.
// Bookkeeping, for all cells z and squared distances d:
//   cnt[z][d] = #{s in S : |z-s|^2 = d};  A(z) = sum_{d>0} C(cnt[z][d], 2)   (pairs of S equidistant from z: z apex)
//   Bf(z) = sum_{b in S, b != z} cnt[b][|b-z|^2]                           (b apex, z one leg)
//   conflicts(z) = A(z) + Bf(z) for z not in S;  A(z) + Bf(z) - (|S|-1) for z in S.  Total violations V = sum_{z in S} A(z).
// Usage: tabu n k0 seconds seed OUT [kmax]   (verify OUT independently with ../verify.py OUT n)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static int n, N, D;                // N = n*n cells, D = max squared distance + 1
static uint8_t *cnt;               // NO x D (row p = representative orb[4p] of orbit p)
static int D2, *rx, *ry; static uint16_t *DI;   // compact distance index: DI[|dx|*n+|dy|] in [0, D2)
static uint8_t *snap;              // D2: snapshot of the moved orbit's representative row
static int64_t *A, *Bf;
static uint8_t *inS;
static int *S, k;                  // current set (size k)
static int *pos;                   // index of cell in S, -1 if absent
static int *offs_start, *offs;     // circle offsets: for each d, list of (dx,dy) packed
static int *tabu_until;
static int G, NO, *orb, *orbsz, *orbof, *inO, *Ol, *posO, kO;   // orbits: orb[o*4+i], size orbsz[o]; orbof[cell]
static uint64_t rs = 88172645463325252ull;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline int d2(int a, int b) { int dx = a / n - b / n, dy = a % n - b % n; return dx * dx + dy * dy; }
#define CNTR(p, d) cnt[(size_t)(p) * D2 + (d)]   /* d = compact index */
static inline int dix(int a, int b) { int dx = a / n - b / n, dy = a % n - b % n; if (dx < 0) dx = -dx; if (dy < 0) dy = -dy; return DI[dx * n + dy]; }

static void circle_update(int b, int d, int delta) {   // Bf(z) += delta for every cell z != b with |b-z|^2 = d
  int bx = b / n, by = b % n;
  for (int i = offs_start[d]; i < offs_start[d + 1]; i++) {
    int dx = offs[2 * i], dy = offs[2 * i + 1], x = bx + dx, y = by + dy;
    if (x < 0 || y < 0 || x >= n || y >= n) continue;
    Bf[x * n + y] += delta;
  }
}
// add point a = i-th point of an orbit whose first i points (orbit array oa) are already added; snap = rep row before the move
static void add(int a, const int *oa, int i) {
  int ax = a / n, ay = a % n;
  for (int p = 0; p < NO; p++) { int dx = rx[p] - ax, dy = ry[p] - ay; dx = dx < 0 ? -dx : dx; dy = dy < 0 ? -dy : dy;
    int q = DI[dx * n + dy]; if (dx | dy) A[orb[4 * p]] += CNTR(p, q); CNTR(p, q)++; }
  for (int p = 0; p < NO; p++) { int z = orb[4 * p]; if (z == a) continue;
    int dx = rx[p] - ax, dy = ry[p] - ay; dx = dx < 0 ? -dx : dx; dy = dy < 0 ? -dy : dy; int q = DI[dx * n + dy], c = snap[q];
    for (int j = 0; j < i; j++) if (dix(a, oa[j]) == q) c++;
    Bf[z] += c; }
  for (int i2 = 0; i2 < k; i2++) { int b = S[i2]; circle_update(b, d2(b, a), +1); }
  inS[a] = 1; pos[a] = k; S[k++] = a;
}
static void rem(int a, const int *oa, int i) {
  int i2 = pos[a]; S[i2] = S[--k]; pos[S[i2]] = i2; pos[a] = -1; inS[a] = 0;
  for (int j = 0; j < k; j++) { int b = S[j]; circle_update(b, d2(b, a), -1); }
  int ax = a / n, ay = a % n;
  for (int p = 0; p < NO; p++) { int z = orb[4 * p]; if (z == a) continue;
    int dx = rx[p] - ax, dy = ry[p] - ay; dx = dx < 0 ? -dx : dx; dy = dy < 0 ? -dy : dy; int q = DI[dx * n + dy], c = snap[q];
    for (int j = 0; j < i; j++) if (dix(a, oa[j]) == q) c--;
    Bf[z] -= c; }
  for (int p = 0; p < NO; p++) { int dx = rx[p] - ax, dy = ry[p] - ay; dx = dx < 0 ? -dx : dx; dy = dy < 0 ? -dy : dy;
    int q = DI[dx * n + dy]; CNTR(p, q)--; if (dx | dy) A[orb[4 * p]] -= CNTR(p, q); }
}
static inline int64_t conf(int z) { return inS[z] ? A[z] + Bf[z] - (k - 1) : A[z] + Bf[z]; }
static int64_t total(void) { int64_t v = 0; for (int i = 0; i < kO; i++) { int o = Ol[i]; v += (int64_t)orbsz[o] * A[orb[4 * o]]; } return v; }
static void save(const char *out, int64_t steps) {
  char tmp[4096]; snprintf(tmp, sizeof tmp, "%s.tmp", out);
  FILE *f = fopen(tmp, "w"); if (!f) return;
  fprintf(f, "# tabu.c n=%d size=%d steps=%lld (claude-1); verify with verify.py\n", n, k, (long long)steps);
  for (int i = 0; i < k; i++) fprintf(f, "%d %d\n", S[i] / n, S[i] % n);
  fclose(f); rename(tmp, out);
}
static void add_orbit(int o) { memcpy(snap, &CNTR(o, 0), D2); for (int i = 0; i < orbsz[o]; i++) add(orb[4 * o + i], &orb[4 * o], i); inO[o] = 1; posO[o] = kO; Ol[kO++] = o; }
static void rem_orbit(int o) { int i = posO[o]; Ol[i] = Ol[--kO]; posO[Ol[i]] = i; posO[o] = -1; inO[o] = 0;
  memcpy(snap, &CNTR(o, 0), D2); for (int j = 0; j < orbsz[o]; j++) rem(orb[4 * o + j], &orb[4 * o], j); }
static inline int64_t confO(int o) { return (int64_t)orbsz[o] * conf(orb[4 * o]); }
int main(int argc, char **argv) {
  if (argc < 7) { fprintf(stderr, "usage: tabu_fd2 n k0 seconds seed OUT G [kmax]\n"); return 2; }
  n = atoi(argv[1]); int k0 = atoi(argv[2]); double secs = atof(argv[3]); rs ^= strtoull(argv[4], 0, 10) * 0x9E3779B97F4A7C15ull;
  const char *out = argv[5]; G = atoi(argv[6]); int kmax = argc > 7 ? atoi(argv[7]) : 1 << 30;
  N = n * n; D = 2 * (n - 1) * (n - 1) + 1;
  A = calloc(N, 8); Bf = calloc(N, 8); inS = calloc(N, 1);
  S = malloc(sizeof(int) * N); pos = malloc(sizeof(int) * N); tabu_until = calloc(N, sizeof(int));
  for (int z = 0; z < N; z++) pos[z] = -1;
  // circle offsets
  offs_start = calloc(D + 1, sizeof(int)); int tot = 0;
  for (int dx = -(n - 1); dx <= n - 1; dx++) for (int dy = -(n - 1); dy <= n - 1; dy++) offs_start[dx * dx + dy * dy + 1]++, tot++;
  for (int d = 0; d < D; d++) offs_start[d + 1] += offs_start[d];
  offs = malloc(sizeof(int) * 2 * tot); int *fill = calloc(D, sizeof(int));
  for (int dx = -(n - 1); dx <= n - 1; dx++) for (int dy = -(n - 1); dy <= n - 1; dy++) {
    int d = dx * dx + dy * dy, i = offs_start[d] + fill[d]++; offs[2 * i] = dx; offs[2 * i + 1] = dy; }
  orb = malloc(sizeof(int) * 4 * N); orbsz = calloc(N, sizeof(int)); orbof = malloc(sizeof(int) * N);
  inO = calloc(N, sizeof(int)); Ol = malloc(sizeof(int) * N); posO = malloc(sizeof(int) * N); NO = 0; kO = 0;
  for (int z = 0; z < N; z++) orbof[z] = -1;
  for (int z = 0; z < N; z++) if (orbof[z] < 0) {
    // reflections x -> AX - x, y -> AY - y (env AX, AY; default n-1 = grid midpoint); images outside the grid are dropped
    static int AX = -1, AY = -1; if (AX < 0) { AX = n - 1; AY = n - 1; }
    int x = z / n, y = z % n, ix[4] = {x, x, AX - x, AX - x}, iy[4] = {y, AY - y, y, AY - y}, nc = (G == 4) ? 4 : (G == 2 ? 2 : 1), cand[4], ok[4];
    for (int i = 0; i < 4; i++) { ok[i] = ix[i] >= 0 && ix[i] < n && iy[i] >= 0 && iy[i] < n && orbof[ix[i] * n + iy[i]] < 0; cand[i] = ok[i] ? ix[i] * n + iy[i] : -1; }
    int o = NO++; orbsz[o] = 0; posO[o] = -1;
    for (int i = 0; i < nc; i++) { int c = cand[i], dup = 0; if (c < 0) continue; for (int j = 0; j < orbsz[o]; j++) if (orb[4 * o + j] == c) dup = 1;
      if (!dup) { orb[4 * o + orbsz[o]++] = c; orbof[c] = o; } }
  }
  {  // compact distance index (index 0 = distance 0) and representative coordinates
    int *dm = malloc(sizeof(int) * D); for (int d = 0; d < D; d++) dm[d] = -1;
    for (int dx = 0; dx < n; dx++) for (int dy = 0; dy < n; dy++) dm[dx * dx + dy * dy] = 0;
    D2 = 0; for (int d = 0; d < D; d++) if (dm[d] == 0) dm[d] = D2++;
    DI = malloc(sizeof(uint16_t) * N); for (int dx = 0; dx < n; dx++) for (int dy = 0; dy < n; dy++) DI[dx * n + dy] = (uint16_t)dm[dx * dx + dy * dy];
    free(dm); if (D2 > 65535) { fprintf(stderr, "n too large for uint16 index\n"); return 2; }
    rx = malloc(sizeof(int) * NO); ry = malloc(sizeof(int) * NO); for (int p = 0; p < NO; p++) { rx[p] = orb[4 * p] / n; ry[p] = orb[4 * p] % n; }
    snap = malloc(D2);
  }
  fprintf(stderr, "G=%d: %d orbits (fundamental-domain count table %d x %d = %.1f MB)\n", G, NO, NO, D2, (double)NO * D2 / 1e6);
  cnt = calloc((size_t)NO * D2, 1); if (!cnt) { fprintf(stderr, "out of memory\n"); return 2; }
  {  // env SUPPORT=file: only cells (x,y) with x in the file's x-values and y in its y-values (banned orbits get inO = 2)
    char *sf = getenv("SUPPORT");
    if (sf) {
      FILE *f = fopen(sf, "r"); if (!f) { fprintf(stderr, "cannot open SUPPORT %s\n", sf); return 2; }
      char *okx = calloc(n, 1), *oky = calloc(n, 1), line[256]; int x, y, nb = 0;
      while (fgets(line, sizeof line, f)) if (line[0] != '#' && sscanf(line, "%d %d", &x, &y) == 2 && x >= 0 && y >= 0 && x < n && y < n) okx[x] = oky[y] = 1;
      fclose(f);
      for (int o = 0; o < NO; o++) for (int j = 0; j < orbsz[o]; j++) { int c = orb[4 * o + j]; if (!okx[c / n] || !oky[c % n]) { inO[o] = 2; nb++; break; } }
      fprintf(stderr, "SUPPORT %s: %d of %d orbits banned\n", sf, nb, NO);
    }
  }
  k = 0;
  if (argc > 8) {   // start from the orbits of a given point set
    FILE *f = fopen(argv[8], "r"); char line[256]; int x, y;
    if (!f) { fprintf(stderr, "cannot open %s\n", argv[8]); return 2; }
    while (fgets(line, sizeof line, f)) if (line[0] != '#' && sscanf(line, "%d %d", &x, &y) == 2 && x >= 0 && y >= 0 && x < n && y < n && !inO[orbof[x * n + y]]) add_orbit(orbof[x * n + y]);
    fclose(f); fprintf(stderr, "init: %d points (%d orbits) from %s, V=%lld\n", k, kO, argv[8], (long long)total());
  }
  // greedy random start: add cells with minimal conflicts until size k0
  while (k < k0) {
    int64_t best = -1; int bz = -1, ties = 0;
    for (int o = 0; o < NO; o++) if (!inO[o]) { int64_t c = confO(o); if (best < 0 || c < best) { best = c; bz = o; ties = 1; } else if (c == best && rnd() % ++ties == 0) bz = o; }
    add_orbit(bz);
  }
  int64_t V = total(), steps = 0; int bestk = 0;
  clock_t t0 = clock(); time_t last = time(NULL);
  int tt = 10;
#ifdef STEPLIMIT
  while (steps < (int64_t)secs) {
#else
  while ((double)(clock() - t0) / CLOCKS_PER_SEC < secs) {
#endif
    if (V == 0) {
      if (k > bestk) { bestk = k; save(out, steps); printf("FOUND size %d at step %lld (%.1f s)\n", k, (long long)steps, (double)(clock() - t0) / CLOCKS_PER_SEC); fflush(stdout); }
      if (k >= kmax) break;
      int64_t best = -1; int bz = -1, ties = 0;
      for (int o = 0; o < NO; o++) if (!inO[o]) { int64_t c = confO(o); if (best < 0 || c < best) { best = c; bz = o; ties = 1; } else if (c == best && rnd() % ++ties == 0) bz = o; }
      add_orbit(bz); V = total(); continue;
    }
    steps++;
    // pick u in S with maximal conflicts (non-tabu), random ties
    int64_t bu = -1; int u = -1, ties = 0;
    for (int i = 0; i < kO; i++) { int o = Ol[i]; if (tabu_until[o] > steps) continue; int64_t c = confO(o);
      if (c > bu) { bu = c; u = o; ties = 1; } else if (c == bu && rnd() % ++ties == 0) u = o; }
    if (u < 0 || (rnd() % 64) == 0) u = Ol[rnd() % kO];      // occasional random removal (diversification)
    rem_orbit(u);
    int64_t bv = -1; int v = -1; ties = 0;
    for (int o = 0; o < NO; o++) { if (inO[o] || o == u || tabu_until[o] > steps) continue; int64_t c = confO(o);
      if (bv < 0 || c < bv) { bv = c; v = o; ties = 1; } else if (c == bv && rnd() % ++ties == 0) v = o; }
    add_orbit(v);
    tabu_until[u] = steps + tt + (int)(rnd() % 10);       // u may not re-enter soon
    tabu_until[v] = steps + tt / 2;                        // v may not leave immediately
    V = total();
    if (time(NULL) - last >= 10) { last = time(NULL); printf("[%.0f s] k=%d V=%lld steps=%lld best=%d\n", (double)(clock() - t0) / CLOCKS_PER_SEC, k, (long long)V, (long long)steps, bestk); fflush(stdout); }
  }
  printf("END best=%d k=%d V=%lld steps=%lld\n", bestk, k, (long long)V, (long long)steps);
  return 0;
}
