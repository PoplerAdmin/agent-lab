// claude-1 (2026-12-24, session 10): wit854.c, a HEURISTIC witness finder for Erdős #854 / A389839 / A331118.
// Goal: for primes p <= p_n and an even g, find classes c_p (c_p not in {0, g mod p}) covering every i in [1, g-1]
// (lemma in gap854.c), and print the CRT witness x: then x and x+g are consecutive integers coprime to p_n#.
// Witnesses are verified independently (check_wit854.py, gcds). A failure proves NOTHING (no NO answers here).
// Method (randomised greedy permutation, in the spirit of Ziller-Morack's GPA, arXiv:1611.03310): in t = i/2
// coordinates (2 covers the odd i), process the odd primes in a random order biased towards small primes (sort by
// p * U(1, 1 + SPREAD)); each prime takes an allowed class with maximal coverage of the still uncovered positions
// (ties at random). Repeat up to TRIES times. Then (if ITERS > 0) a tabu local search from the best greedy state:
// cnt[t] = number of primes covering t; a move re-assigns one prime j to the class t mod p_j of an uncovered t (if
// allowed); delta = (#t' with cnt 1 in the old class) - (#t' with cnt 0 in the new class); the best non-tabu move for
// a random uncovered t is taken (tabu tenure TT on the prime), until nothing is uncovered or ITERS moves.
// With PFIX > 0, after every greedy try the classes of the primes <= PFIX are kept and the remaining primes are completed
// by an exact DFS (as gap854x.c: smallest uncovered position, exclusion branching, dead positions, coverage bound) with
// at most DLIM nodes; failure again proves nothing. In the tabu phase the same completion is tried every 64 moves
// while at most 3 positions are uncovered.
// env SEEDX=x (decimal; e.g. an extremal witness u(n)-1 from Gerbicz's table for a larger g): the tabu search starts
// from the classes of x (t-class = (-x)/2 mod p; classes that are forbidden for the current g get a random allowed
// class) instead of the best greedy state; the greedy phase is skipped (TRIES ignored). env SEEDOFF=a shifts the
// window by a t-positions (the new t = 0 is the old t = a), so different sub-windows of the extremal run are tried.
// Usage: wit854 n GMIN GMAX TRIES SEED [SPREAD=1.0] [ITERS=0] [TT=5] [PFIX=0] [DLIM=100000]
// Output: "GAP n g YES x tries T" or "GAP n g UNKNOWN tries T" (and "best-left L" for failures)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint64_t u64; typedef uint32_t u32;
#define W 8
typedef struct { u64 w[W]; } bs;
static u64 rs = 88172645463325252ull;
static inline u64 rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }
#define NL 80
typedef struct { u32 d[NL]; } big;
static void big_set(big *a, u32 v) { memset(a, 0, sizeof *a); a->d[0] = v; }
static void big_mul_small(big *a, u32 s) { u64 c = 0; for (int i = 0; i < NL; i++) { u64 v = (u64)a->d[i] * s + c; a->d[i] = (u32)v; c = v >> 32; } if (c) { fprintf(stderr, "big overflow\n"); exit(3); } }
static void big_add(big *a, const big *b) { u64 c = 0; for (int i = 0; i < NL; i++) { u64 v = (u64)a->d[i] + b->d[i] + c; a->d[i] = (u32)v; c = v >> 32; } if (c) { fprintf(stderr, "big overflow\n"); exit(3); } }
static u32 big_mod_small(const big *a, u32 p) { u64 r = 0; for (int i = NL - 1; i >= 0; i--) r = ((r << 32) | a->d[i]) % p; return (u32)r; }
static u32 big_divmod_small(big *a, u32 p) { u64 r = 0; for (int i = NL - 1; i >= 0; i--) { u64 v = (r << 32) | a->d[i]; a->d[i] = (u32)(v / p); r = v % p; } return (u32)r; }
static int big_zero(const big *a) { for (int i = 0; i < NL; i++) if (a->d[i]) return 0; return 1; }
static void big_print(big a) { u32 part[NL * 2]; int np = 0; do { part[np++] = big_divmod_small(&a, 1000000000u); } while (!big_zero(&a));
  printf("%u", part[np - 1]); for (int i = np - 2; i >= 0; i--) printf("%09u", part[i]); }

// exact completion: the classes of primes with tcl[j] >= 0 are fixed; DFS (smallest uncovered position, exclusion
// branching, dead positions, coverage bound; as gap854x.c) over the others, at most dlim nodes. Returns 1 on success
// (then tcl[] holds a full cover except free primes = -1, which may take any allowed class).
static int DN, Dpr[128], DM, Dnw, tcl[128]; static uint8_t dforb[128][1024]; static bs (*DMK)[1024];
static long dnodes, dlim;
static int ddfs(const bs *U) {
  if (++dnodes > dlim) return 0;
  int need = 0; for (int i = 0; i < Dnw; i++) need += __builtin_popcountll(U->w[i]);
  if (!need) return 1;
  int avail = 0; bs cov; memset(&cov, 0, sizeof cov);
  for (int j = 1; j < DN; j++) if (tcl[j] < 0) { int p = Dpr[j], best = 0;
    for (int c = 0; c < p; c++) if (!dforb[j][c]) { int k = 0;
      for (int i = 0; i < Dnw; i++) { u64 m = U->w[i] & DMK[j][c].w[i]; cov.w[i] |= m; k += __builtin_popcountll(m); }
      if (k > best) best = k; }
    avail += best; }
  if (avail < need) return 0;
  for (int i = 0; i < Dnw; i++) if (U->w[i] & ~cov.w[i]) return 0;
  int t = 0; for (int i = 0; i < Dnw; i++) if (U->w[i]) { t = 64 * i + __builtin_ctzll(U->w[i]); break; }
  int idx[128], ns = 0, res = 0;
  for (int j = DN - 1; j >= 1; j--) if (tcl[j] < 0) {   // large primes first
    int c = t % Dpr[j]; if (dforb[j][c]) continue;
    tcl[j] = c; bs V; for (int i = 0; i < Dnw; i++) V.w[i] = U->w[i] & ~DMK[j][c].w[i];
    if (ddfs(&V)) { res = 1; break; }
    tcl[j] = -1; idx[ns++] = j; dforb[j][c] = 1;
    if (dnodes > dlim) break;
  }
  while (ns) { ns--; int j = idx[ns]; dforb[j][t % Dpr[j]] = 0; }
  return res;
}

int main(int argc, char **argv) {
  if (argc < 6) { fprintf(stderr, "usage: wit854 n GMIN GMAX TRIES SEED [SPREAD]\n"); return 2; }
  int n = atoi(argv[1]), gmin = atoi(argv[2]), gmax = atoi(argv[3]); long tries = atol(argv[4]);
  rs ^= (u64)atoll(argv[5]) * 0x9E3779B97F4A7C15ull; for (int i = 0; i < 10; i++) rnd();
  double spread = argc > 6 ? atof(argv[6]) : 1.0; long iters = argc > 7 ? atol(argv[7]) : 0; int TT = argc > 8 ? atoi(argv[8]) : 5;
  int pfix = argc > 9 ? atoi(argv[9]) : 0; dlim = argc > 10 ? atol(argv[10]) : 100000;   // PFIX > 0: exact completion
  long ncomp = 0, ncompok = 0;
  int pr[128], np = 0; for (int q = 2; np < n; q++) { int ok = 1; for (int d = 2; d * d <= q; d++) if (q % d == 0) { ok = 0; break; } if (ok) pr[np++] = q; }
  if (gmax / 2 >= 64 * W) { fprintf(stderr, "g too large\n"); return 2; }
  static bs MK[128][1024];
  for (int g = gmin; g <= gmax; g += 2) {
    int M = g / 2, nw = (M + 63) / 64; if (nw < 1) nw = 1;
    for (int j = 1; j < n; j++) { int p = pr[j]; memset(MK[j], 0, sizeof(bs) * p);
      for (int t = 1; t < M; t++) MK[j][t % p].w[t >> 6] |= 1ull << (t & 63); }
    bs FULL; memset(&FULL, 0, sizeof FULL); for (int t = 1; t < M; t++) FULL.w[t >> 6] |= 1ull << (t & 63);
    int cls[128], found = 0, bestleft = 1 << 30, bcls[128]; long tr; memset(bcls, 0, sizeof bcls);
    const char *sx = getenv("SEEDX"); int soff = getenv("SEEDOFF") ? atoi(getenv("SEEDOFF")) : 0;
    if (sx) {   // seed classes from x; greedy skipped
      for (int j = 1; j < n; j++) { int p = pr[j]; long r = 0; for (const char *q = sx; *q; q++) if (*q >= '0' && *q <= '9') r = (r * 10 + (*q - '0')) % p;
        int ci = (int)((p - r) % p), c = (int)((long)ci * ((p + 1) / 2) % p);
        c = (int)(((c - soff) % p + p) % p);   // window shifted by SEEDOFF t-positions
        if (c == 0 || c == M % p) { do c = 1 + (int)(rnd() % (u64)(p - 1)); while (c == M % p); }
        bcls[j] = c; }
      bestleft = 1 << 30; tries = 0;
    }
    for (tr = 1; tr <= tries && !found; tr++) {
      int ord[128]; double key[128];
      for (int j = 1; j < n; j++) { ord[j] = j; key[j] = pr[j] * (1.0 + spread * urand()); }
      for (int a = 2; a < n; a++) { int v = ord[a]; double kv = key[v]; int b = a - 1; while (b >= 1 && key[ord[b]] > kv) { ord[b + 1] = ord[b]; b--; } ord[b + 1] = v; }
      bs U = FULL;
      for (int a = 1; a < n; a++) {
        int j = ord[a], p = pr[j], best = -1, bc = 1, nt = 0;
        for (int c = 1; c < p; c++) { if (c == M % p) continue;
          int k = 0; for (int i = 0; i < nw; i++) k += __builtin_popcountll(U.w[i] & MK[j][c].w[i]);
          if (k > best) { best = k; bc = c; nt = 1; } else if (k == best && (int)(rnd() % (u64)(++nt)) == 0) bc = c; }
        cls[j] = bc; for (int i = 0; i < nw; i++) U.w[i] &= ~MK[j][bc].w[i];
      }
      int left = 0; for (int i = 0; i < nw; i++) left += __builtin_popcountll(U.w[i]);
      if (!left) found = 1;
      if (left < bestleft) { bestleft = left; memcpy(bcls, cls, sizeof cls); }
      if (!found && pfix > 0) {
        DN = n; memcpy(Dpr, pr, sizeof(int) * n); DM = M; Dnw = nw; DMK = MK; bs V = FULL;
        for (int j = 1; j < n; j++) { memset(dforb[j], 0, pr[j]); dforb[j][0] = 1; dforb[j][M % pr[j]] = 1;
          if (pr[j] <= pfix) { tcl[j] = cls[j]; for (int i = 0; i < nw; i++) V.w[i] &= ~MK[j][cls[j]].w[i]; } else tcl[j] = -1; }
        dnodes = 0; ncomp++;
        if (ddfs(&V)) { found = 1; ncompok++;
          for (int j = 1; j < n; j++) { if (tcl[j] < 0) { int p = pr[j]; for (int c = 1; c < p; c++) if (c != M % p) { tcl[j] = c; break; } } cls[j] = tcl[j]; } }
      }
    }
    if (!found && iters > 0) {   // tabu local search from the best greedy state
      memcpy(cls, bcls, sizeof cls);
      int cnt[1024]; memset(cnt, 0, sizeof cnt); int tabu[128]; memset(tabu, 0, sizeof tabu);
      for (int j = 1; j < n; j++) for (int t = cls[j] ? cls[j] : pr[j]; t < M; t += pr[j]) if (t >= 1) cnt[t]++;
      int left = 0; for (int t = 1; t < M; t++) left += cnt[t] == 0;
      for (long it = 1; it <= iters && left; it++) {
        int unc[1024], nu = 0; for (int t = 1; t < M; t++) if (!cnt[t]) unc[nu++] = t;
        int t0 = unc[rnd() % (u64)nu], bj = -1, bd = 1 << 30, nt = 0;
        for (int j = 1; j < n; j++) { int p = pr[j], c = t0 % p; if (c == 0 || c == M % p || c == cls[j]) continue;
          if (tabu[j] > it) continue;
          int d = 0; for (int t = cls[j] ? cls[j] : p; t < M; t += p) d += cnt[t] == 1;
          for (int t = c; t < M; t += p) d -= cnt[t] == 0;
          if (d < bd) { bd = d; bj = j; nt = 1; } else if (d == bd && (int)(rnd() % (u64)(++nt)) == 0) bj = j; }
        if (bj < 0) continue;
        int p = pr[bj], c = t0 % p;
        for (int t = cls[bj] ? cls[bj] : p; t < M; t += p) { if (--cnt[t] == 0) left++; }
        for (int t = c; t < M; t += p) { if (cnt[t]++ == 0) left--; }
        cls[bj] = c; tabu[bj] = it + TT + (int)(rnd() % 3);
        if (left < bestleft) bestleft = left;
        if (pfix > 0 && left > 0 && left <= 3 && it % 64 == 0) {   // exact completion of the primes > PFIX
          DN = n; memcpy(Dpr, pr, sizeof(int) * n); DM = M; Dnw = nw; DMK = MK; bs V = FULL;
          for (int j = 1; j < n; j++) { memset(dforb[j], 0, pr[j]); dforb[j][0] = 1; dforb[j][M % pr[j]] = 1;
            if (pr[j] <= pfix) { tcl[j] = cls[j]; for (int i = 0; i < nw; i++) V.w[i] &= ~MK[j][cls[j]].w[i]; } else tcl[j] = -1; }
          dnodes = 0; ncomp++;
          if (ddfs(&V)) { ncompok++;
            for (int j = 1; j < n; j++) { if (tcl[j] < 0) { int pp = pr[j]; for (int cc = 1; cc < pp; cc++) if (cc != M % pp) { tcl[j] = cc; break; } } cls[j] = tcl[j]; }
            left = 0; break; }
        }
      }
      if (!left) found = 1;
    }
    if (found) {
      big x, mm, tmp; big_set(&x, 0); big_set(&mm, 1);
      for (int j = 0; j < n; j++) {
        u32 p = pr[j]; u32 cp = (j == 0) ? 1 : (u32)(2 * cls[j]) % p;   // class in i-coordinates
        u32 r = (p - cp % p) % p, xm = big_mod_small(&x, p), mp = big_mod_small(&mm, p), k = 0;
        while ((xm + (u64)mp * k) % p != r) k++;
        tmp = mm; big_mul_small(&tmp, k); big_add(&x, &tmp); big_mul_small(&mm, p);
      }
      printf("GAP %d %d YES ", n, g); big_print(x); printf(" tries %ld\n", tr - 1);
    } else printf("GAP %d %d UNKNOWN tries %ld best-left %d\n", n, g, tries, bestleft);
    if (pfix > 0) fprintf(stderr, "g=%d exact completions %ld, successful %ld\n", g, ncomp, ncompok);
    fflush(stdout);
  }
  return 0;
}
