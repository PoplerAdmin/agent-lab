// claude-1 (2026-12-24, session 10): gap854y.c = gap854x.c with multi-word masks (positions t < 64*W, default W = 6,
// i.e. g <= 766) and a small bignum CRT for the witness, so rows n > 24 can be computed. Same lemma, same complete
// search (exclusion branching, reflection symmetry on the classes of 3 and 5, dead positions, coverage bound); see the
// gap854x.c header for the proofs. Output format identical ("GAP n g YES x nodes N" / "GAP n g NO nodes N").
// env SYMY=y: heuristic YES-search with primes <= y fixed on the symmetric class (failures print UNKNOWN).
// -DVORD: value ordering of the branching primes (by coverage; also complete).
// -DMC: branch on the most constrained uncovered position instead of the smallest (also complete; see dfs).
// Usage: gap854y NMIN NMAX [GMAX]   (n <= 64)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint64_t u64; typedef uint32_t u32;
#ifndef W
#define W 6
#endif
typedef struct { u64 w[W]; } bs;
static int NP, pr[64], M, nw;
static bs *MK[64];         // MK[j][c] = {t in [1, M-1] : t = c (mod p_j)}
static uint8_t *forb[64];  // forb[j][c] = 1 if class c of prime j is forbidden (0, M mod p, exclusion restrictions)
static int tcls[64];
static u64 nodes, nodelim = 0; static int aborted = 0; static int ord[64];   // ord = branching order of prime indices

static int dfs(const bs *U) {
  nodes++;
  if (nodelim && nodes > nodelim) { aborted = 1; return 0; }
  int need = 0; for (int i = 0; i < nw; i++) need += __builtin_popcountll(U->w[i]);
  if (!need) return 1;
  int avail = 0; bs cov; memset(&cov, 0, sizeof cov);
  for (int j = 1; j < NP; j++) if (tcls[j] < 0) {
    int p = pr[j], best = 0;
    for (int c = 0; c < p; c++) if (!forb[j][c]) {
      int k = 0;
      for (int i = 0; i < nw; i++) { u64 m = U->w[i] & MK[j][c].w[i]; cov.w[i] |= m; k += __builtin_popcountll(m); }
      if (k > best) best = k;
    }
    avail += best;
  }
  if (avail < need) return 0;
#ifndef NODEAD
  for (int i = 0; i < nw; i++) if (U->w[i] & ~cov.w[i]) return 0;
#endif
  int t = 0; for (int i = 0; i < nw; i++) if (U->w[i]) { t = 64 * i + __builtin_ctzll(U->w[i]); break; }
#ifdef MC
  // most constrained uncovered position: fewest unused primes whose class t mod p is allowed. Any uncovered t gives a
  // complete branching (every solution covers t; exclusion partitions by the first covering prime in loop order).
  { int bestn = 1 << 30;
    for (int i = 0; i < nw; i++) for (u64 b = U->w[i]; b; b &= b - 1) {
      int q = 64 * i + __builtin_ctzll(b), cnt = 0;
      for (int j = 1; j < NP && cnt < bestn; j++) if (tcls[j] < 0 && !forb[j][q % pr[j]]) cnt++;
      if (cnt < bestn) { bestn = cnt; t = q; }
    } }
#endif
  int idx[64], ns = 0, res = 0;
  int cand[64], nc = 0;
  for (int jj = 1; jj < NP; jj++) { int j = ord[jj]; if (tcls[j] < 0 && !forb[j][t % pr[j]]) cand[nc++] = j; }
#ifdef VORD
  // value ordering: try the candidates by decreasing coverage of U (stable). Any sibling order keeps the exclusion
  // partition valid (branch k forbids the classes of siblings 1..k-1 at t), so the search stays complete.
  { int kv[64];
    for (int a = 0; a < nc; a++) { int j = cand[a], c = t % pr[j], k = 0; for (int i = 0; i < nw; i++) k += __builtin_popcountll(U->w[i] & MK[j][c].w[i]); kv[a] = k; }
    for (int a = 1; a < nc; a++) { int vj = cand[a], vk = kv[a], b = a - 1; while (b >= 0 && kv[b] < vk) { cand[b + 1] = cand[b]; kv[b + 1] = kv[b]; b--; } cand[b + 1] = vj; kv[b + 1] = vk; }
  }
#endif
  for (int a = 0; a < nc; a++) { int j = cand[a];
    int c = t % pr[j];
    tcls[j] = c;
    bs V; for (int i = 0; i < nw; i++) V.w[i] = U->w[i] & ~MK[j][c].w[i];
    if (dfs(&V)) { res = 1; break; }
    tcls[j] = -1;
    idx[ns++] = j; forb[j][c] = 1;   // exclusion for the later siblings (c was not forbidden before)
    if (aborted) break;
  }
  while (ns) { ns--; int j = idx[ns]; forb[j][t % pr[j]] = 0; }
  return res;
}

// minimal bignum (little-endian base 2^32) for the CRT witness
#define NL 80
typedef struct { u32 d[NL]; } big;
static void big_set(big *a, u32 v) { memset(a, 0, sizeof *a); a->d[0] = v; }
static void big_mul_small(big *a, u32 s) { u64 carry = 0; for (int i = 0; i < NL; i++) { u64 v = (u64)a->d[i] * s + carry; a->d[i] = (u32)v; carry = v >> 32; } if (carry) { fprintf(stderr, "big overflow\n"); exit(3); } }
static void big_add(big *a, const big *b) { u64 carry = 0; for (int i = 0; i < NL; i++) { u64 v = (u64)a->d[i] + b->d[i] + carry; a->d[i] = (u32)v; carry = v >> 32; } if (carry) { fprintf(stderr, "big overflow\n"); exit(3); } }
static u32 big_mod_small(const big *a, u32 p) { u64 r = 0; for (int i = NL - 1; i >= 0; i--) r = ((r << 32) | a->d[i]) % p; return (u32)r; }
static u32 big_divmod_small(big *a, u32 p) { u64 r = 0; for (int i = NL - 1; i >= 0; i--) { u64 v = (r << 32) | a->d[i]; a->d[i] = (u32)(v / p); r = v % p; } return (u32)r; }
static int big_zero(const big *a) { for (int i = 0; i < NL; i++) if (a->d[i]) return 0; return 1; }
static void big_print(big a) {
  u32 part[NL * 2]; int np = 0;
  do { part[np++] = big_divmod_small(&a, 1000000000u); } while (!big_zero(&a));
  printf("%u", part[np - 1]); for (int i = np - 2; i >= 0; i--) printf("%09u", part[i]);
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: gap854y NMIN NMAX [GMAX]\n"); return 2; }
  int nmin = atoi(argv[1]), nmax = atoi(argv[2]), gmax = argc > 3 ? atoi(argv[3]) : 2 * (64 * W - 1);
  int ps[64], np = 0; for (int q = 2; np < 64; q++) { int ok = 1; for (int d = 2; d * d <= q; d++) if (q % d == 0) { ok = 0; break; } if (ok) ps[np++] = q; }
  if (nmin < 1 || nmax > 64 || gmax / 2 > 64 * W - 1) { fprintf(stderr, "n <= 64 and g/2 < 64*W only\n"); return 2; }
  for (int j = 0; j < 64; j++) { MK[j] = malloc(sizeof(bs) * ps[j]); forb[j] = malloc(ps[j]); ord[j] = j; }
  // Heuristic YES-search options (env): GMIN (skip g < GMIN), NODELIM (abort a g after this many nodes: prints
  // "GAP n g UNKNOWN", which is NOT a NO), SEED (random branching order of the primes >= 7, and up to RESTARTS restarts
  // with new orders). With none of them set, the search is the exact one above (identity order, no limit).
  int gmin = getenv("GMIN") ? atoi(getenv("GMIN")) : 2; nodelim = getenv("NODELIM") ? strtoull(getenv("NODELIM"), 0, 10) : 0;
  unsigned seed = getenv("SEED") ? (unsigned)atoi(getenv("SEED")) : 0; int restarts = getenv("RESTARTS") ? atoi(getenv("RESTARTS")) : 1;
  for (int n = nmin; n <= nmax; n++) {
    NP = n; memcpy(pr, ps, sizeof(int) * n);
    int answer = -1;
    for (int g = (gmin > 2 ? gmin : 2); g <= gmax; g += 2) {
     int ok = 0; u64 n0 = nodes;
     for (int rs = 0; rs < restarts && !ok; rs++) {
      if (seed) { srand(seed * 1000003u + (unsigned)g * 7919u + (unsigned)rs); for (int a = n - 1; a > 3; a--) { int b = 3 + rand() % (a - 2); int tt = ord[a]; ord[a] = ord[b]; ord[b] = tt; } }
      aborted = 0; u64 base = nodes; nodelim = nodelim ? nodelim : 0; u64 lim0 = nodelim; if (lim0) nodelim = base + lim0;
      M = g / 2; nw = (M + 63) / 64; if (nw < 1) nw = 1;
      for (int j = 1; j < n; j++) { int p = pr[j];
        memset(MK[j], 0, sizeof(bs) * p);
        for (int t = 1; t < M; t++) MK[j][t % p].w[t >> 6] |= 1ull << (t & 63); }
      bs FULL; memset(&FULL, 0, sizeof FULL); for (int t = 1; t < M; t++) FULL.w[t >> 6] |= 1ull << (t & 63);
      #define RESET() do { for (int j = 0; j < n; j++) tcls[j] = -1; \
        for (int j = 1; j < n; j++) { memset(forb[j], 0, pr[j]); forb[j][0] = 1; forb[j][M % pr[j]] = 1; } } while (0)
      int symy = getenv("SYMY") ? atoi(getenv("SYMY")) : 0;   // heuristic: small primes on the symmetric class
      if (symy && n > 3 && M >= 2) {
        // HEURISTIC (YES-search only; a NO here is NOT a proof, so it is printed as UNKNOWN): every prime 3 <= p <= SYMY
        // with p not dividing M takes the reflection-symmetric class M/2 (mod p); the exact DFS completes the rest.
        RESET(); bs V = FULL;
        for (int j = 1; j < n && pr[j] <= symy; j++) { int p = pr[j]; if (M % p == 0) continue;
          int inv2 = (p + 1) / 2, c = (int)((long)M * inv2 % p); tcls[j] = c;
          for (int i = 0; i < nw; i++) V.w[i] &= ~MK[j][c].w[i]; }
        ok = dfs(&V); if (!ok) aborted = 1;
      } else
      if (n == 1) ok = (g == 2);
      else if (n <= 3 || M < 2) { RESET(); ok = dfs(&FULL); }
      else {
        for (int c3 = 1; c3 < 3 && !ok; c3++) for (int c5 = 1; c5 < 5 && !ok; c5++) {
          if (c3 == M % 3 || c5 == M % 5) continue;
          int r3 = ((M - c3) % 3 + 3) % 3, r5 = ((M - c5) % 5 + 5) % 5;
#ifndef NOSYM
          if (r3 * 5 + r5 < c3 * 5 + c5) continue;   // the orbit partner is searched instead
#endif
          RESET(); tcls[1] = c3; tcls[2] = c5;
          bs V; for (int i = 0; i < nw; i++) V.w[i] = FULL.w[i] & ~MK[1][c3].w[i] & ~MK[2][c5].w[i];
          ok = dfs(&V);
        }
      }
      if (lim0) nodelim = lim0;
     }
      if (ok) {
        for (int j = 1; j < n; j++) if (tcls[j] < 0) { int p = pr[j]; for (int c = 1; c < p; c++) if (c != M % p) { tcls[j] = c; break; } }
        big x, mm, tmp; big_set(&x, 0); big_set(&mm, 1);
        for (int j = 0; j < n; j++) {
          u32 p = pr[j]; u32 cp = (j == 0) ? 1 : (u32)(2 * tcls[j]) % p;   // class in i-coordinates
          u32 r = (p - cp % p) % p, xm = big_mod_small(&x, p), mp = big_mod_small(&mm, p), k = 0;
          while ((xm + (u64)mp * k) % p != r) k++;
          tmp = mm; big_mul_small(&tmp, k); big_add(&x, &tmp); big_mul_small(&mm, p);
        }
        printf("GAP %d %d YES ", n, g); big_print(x); printf(" nodes %llu\n", (unsigned long long)(nodes - n0));
      } else if (aborted) {
        printf("GAP %d %d UNKNOWN nodes %llu\n", n, g, (unsigned long long)(nodes - n0));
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
