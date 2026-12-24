// es_prune2.cpp -- es_prune.cpp with level 2 stored as a SORTED LIST instead of a bitmap (claude-2, 2026-12-24).
// Level-2 children k*q - s of class-1 parents q need every odd prime factor >= 5 of k to be class 1. Class-1 primes
// (2^a 3^b - s) are sparse, so the allowed even k <= K_2 are few (about 7e5 below 5e9). They are enumerated directly
// as products 2^a 3^b * prod(class-1 primes), together with their largest odd prime factor mf (0 if none). The
// canonical-parent test for a level-2 child is then simply mf > q. okbits[2] is not built, and the class table only
// needs T >= max_{j>=3} K_j (about 2Y_2/13 for p+1 instead of Y_2/5). Frames with j = 1 use f.w as the list index and
// f.imax as kmax. The checkpoint magic differs from es_prune's, so their checkpoints cannot be mixed.
// Everything else (tree, pruning, statistics, output) is unchanged.
// es_prune.cpp -- es_dfs.cpp plus a RIGOROUS chain-budget pruning (claude-2, 2026-12-24, session 2).
// Goal: the complete list of class-R primes <= X (exactly as es_dfs), faster. Levels j < R are no longer complete:
// a candidate c at level j' = j+1 < R is skipped when it provably cannot be an ancestor of a class-R prime <= X.
// Necessary condition for c to have a descendant chain c = c_0 -> c_1 -> ... -> c_L (L = R - j') with c_L <= X:
//   c_{i+1} = 2 m_{i+1} c_i - s (m_i >= 1), every c_i prime > 97 (so c_i != 0 mod every odd prime l <= 97), and
//   prod m_i <= P(c) := floor((X-1) / ((c-1) 2^L)) (s = +1: c_{i+1}-1 >= k (c_i-1)), or floor(X / (c 2^L)) (s = -1).
// For each modulus M in {3*5*7*11*13, 17*19*23, 29*31*37} a DP gives the residues r = c mod M for which SOME
// m-tuple with prod <= P avoids 0 mod every prime factor of M along the whole chain (necessary condition, so
// pruning when it fails for any M is rigorous):
//   A[0][P][r] = nz(r);  A[i][P][r] = nz(r) && OR_{m=1..P} A[i-1][P/m][(2 m r - s) mod M].
// Applied only when P(c) < PMAX. The canonical chain of every class-R prime <= X is its own witness, so every
// class-R prime <= X is still found, via the same canonical parents. Set PRUNE=0 to disable (then identical to es_dfs).
// Level statistics for j < R count only the explored ("live") primes.
// es_dfs.cpp -- memory-light exhaustive enumeration of Erdős–Selfridge prime classes (Erdős #1055).
//
// Same mathematics and output levels as es_class.cpp (BFS), but depth-first with canonical parents,
// so no level is stored. Class (SIGN s=+1 uses p+1, s=-1 uses p-1):
//   class(p) = 1 if p+s has no prime factor >= 5, else 1 + max{class(q): q>=5 prime, q | p+s}.
// Levels: Y_R = X, Y_{j-1} = floor((Y_j+1)/2). Level j = all class-j primes p <= Y_j.
// Tree: a class-j prime c (j>=2) has canonical parent q = the LARGEST class-(j-1) prime factor of c+s;
// then c+s = k*q with k even, all odd prime factors of k of class <= j-1, and none of class j-1
// larger than q. Conversely each such prime c = k*q - s has class j and parent q. q <= (c+s)/2 <= Y_{j-1}.
// So DFS from the class-1 roots enumerates every class-j prime <= Y_j exactly once.
// Allowed-k test uses a table of classes of all primes <= T, T >= max_j K_j, K_j = (Y_j+1)/minq_{j-1}.
//
// Usage: es_dfs SIGN R X [CKPT_FILE]   (prints per-level count/min/max; class-R and class-(R-1) primes listed)
// Build: g++ -O3 -march=native -o es_dfs es_dfs.cpp
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <algorithm>
#include <string>
#include <chrono>
#include <cmath>
typedef uint64_t u64;
typedef uint32_t u32;
typedef unsigned __int128 u128;

// ---------- deterministic Miller-Rabin, n < 2^63 ----------
struct Mont {
  u64 n, ninv, r2, one;
  explicit Mont(u64 n_) : n(n_) {
    u64 x = n; for (int i = 0; i < 6; i++) x *= 2 - n * x; ninv = x;
    one = (u64)(((u128)1 << 64) % n); r2 = (u64)(((u128)one * one) % n);
  }
  inline u64 redc(u128 t) const { u64 m = (u64)t * (0 - ninv); u64 r = (u64)((t + (u128)m * n) >> 64); return r >= n ? r - n : r; }
  inline u64 mul(u64 a, u64 b) const { return redc((u128)a * b); }
  inline u64 to(u64 a) const { return mul(a % n, r2); }
};
static bool sprp(const Mont& M, u64 n, u64 a) {
  a %= n; if (a == 0) return true;
  u64 d = n - 1; int s = 0; while (!(d & 1)) { d >>= 1; s++; }
  u64 x = M.one, b = M.to(a);
  for (u64 e = d; e; e >>= 1) { if (e & 1) x = M.mul(x, b); b = M.mul(b, b); }
  u64 mone = n - M.one;
  if (x == M.one || x == mone) return true;
  for (int i = 1; i < s; i++) { x = M.mul(x, x); if (x == mone) return true; if (x == M.one) return false; }
  return false;
}
// fast strong-probable-prime test to base 2 (n odd, n < 2^63): Montgomery form without 128-bit division;
// left-to-right exponentiation where "multiply by 2" is a modular doubling.
static bool sprp2_fast(u64 n) {
  u64 x = n; for (int i = 0; i < 6; i++) x *= 2 - n * x; const u64 ninv = x;
  const u64 one = (0 - n) % n;  // 2^64 mod n
  auto mul = [&](u64 a, u64 b) -> u64 { u128 t = (u128)a * b; u64 m = (u64)t * (0 - ninv); u64 r = (u64)((t + (u128)m * n) >> 64); return r >= n ? r - n : r; };
  u64 d = n - 1; int s = __builtin_ctzll(d); d >>= s;
  int top = 63 - __builtin_clzll(d);
  u64 y = one + one; if (y >= n) y -= n;  // 2 in Montgomery form (value 2^top bit handled: start from 2)
  for (int i = top - 1; i >= 0; i--) { y = mul(y, y); if ((d >> i) & 1) { y += y; if (y >= n) y -= n; } }
  const u64 mone = n - one;
  if (y == one || y == mone) return true;
  for (int i = 1; i < s; i++) { y = mul(y, y); if (y == mone) return true; if (y == one) return false; }
  return false;
}
static int jacobi(int64_t a, u64 n) {  // n odd positive
  u64 aa; int t = 1;
  if (a < 0) { aa = (u64)(-a) % n; if ((n & 3) == 3) t = -t; } else aa = (u64)a % n;  // (-1/n) = (-1)^((n-1)/2)
  u64 m = n;
  while (aa) {
    while (!(aa & 1)) { aa >>= 1; u64 r = m & 7; if (r == 3 || r == 5) t = -t; }
    std::swap(aa, m); if ((aa & 3) == 3 && (m & 3) == 3) t = -t; aa %= m;
  }
  return m == 1 ? t : 0;
}
// strong Lucas probable-prime test, Selfridge method A (P=1, Q=(1-D)/4). n odd, n > 97^2, n < 2^63.
static bool strong_lucas(u64 n) {
  u64 r = (u64)sqrtl((long double)n); while (r * r > n) r--; while ((r + 1) * (r + 1) <= n) r++;
  if (r * r == n) return false;
  int64_t D = 5;
  for (;;) { int j = jacobi(D, n); if (j == -1) break; if (j == 0) return false; D = D > 0 ? -(D + 2) : -(D - 2); }
  int64_t Q = (1 - D) / 4;
  Mont M(n);
  auto tom = [&](int64_t v) -> u64 { u64 x = v >= 0 ? (u64)v % n : (n - ((u64)(-v) % n)) % n; return M.to(x); };
  auto add = [&](u64 a, u64 b) { u64 c = a + b; return c >= n ? c - n : c; };
  auto sub = [&](u64 a, u64 b) { return a >= b ? a - b : a + n - b; };
  auto half = [&](u64 a) { return (a & 1) ? (u64)(((u128)a + n) >> 1) : a >> 1; };
  u64 mD = tom(D), mQ = tom(Q);  // P = 1: Montgomery products with P (= M.one) are the identity and are omitted
  u64 d = n + 1; int s = __builtin_ctzll(d); d >>= s;
  // left-to-right: start with k=1: U_1 = 1, V_1 = P, Q^1 = Q
  u64 U = M.one, V = M.one, Qk = mQ;
  int top = 63 - __builtin_clzll(d);
  for (int i = top - 1; i >= 0; i--) {
    // double: k -> 2k
    U = M.mul(U, V); V = sub(M.mul(V, V), add(Qk, Qk)); Qk = M.mul(Qk, Qk);
    if ((d >> i) & 1) {  // k -> k+1
      u64 U2 = half(add(U, V)); u64 V2 = half(add(M.mul(mD, U), V));
      U = U2; V = V2; Qk = M.mul(Qk, mQ);
    }
  }
  if (U == 0 || V == 0) return true;
  for (int i = 1; i < s; i++) { V = sub(M.mul(V, V), add(Qk, Qk)); if (V == 0) return true; Qk = M.mul(Qk, Qk); }
  return false;
}
// 2026-12-24 08:45 (session 2): trial division via modular inverses, and the P = 1 multiplications dropped from
// strong_lucas. Both are exact rewrites (same boolean results); re-validated with ptest.cpp and lucas_eq.cpp.
// Deterministic for n < 2^64: trial division, base-2 strong test, strong Lucas test (BPSW; no BPSW
// pseudoprime exists below 2^64). Cross-validated against 7-base Miller-Rabin in ptest.cpp.
// Trial division by odd p <= 97 without hardware division: for odd p, p | n <=> n * p^-1 (mod 2^64) <= floor((2^64-1)/p).
struct TDiv { u64 inv, lim, p; };
static const std::vector<TDiv> TDT = [] {
  std::vector<TDiv> t;
  for (u64 p : {3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97}) {
    u64 x = p; for (int i = 0; i < 6; i++) x *= 2 - p * x;  // p^-1 mod 2^64
    t.push_back({x, ~0ULL / p, p});
  }
  return t;
}();
static bool is_prime(u64 n) {
  if (n < 2) return false;
  if (!(n & 1)) return n == 2;
  for (const TDiv& d : TDT) if (n * d.inv <= d.lim) return n == d.p;
  if (n < 97 * 97) return true;
  if (!sprp2_fast(n)) return false;
  return strong_lucas(n);
}
static bool is_prime_mr7(u64 n) {  // reference: Sinclair's 7 bases, deterministic < 2^64
  if (n < 2) return false;
  if (!(n & 1)) return n == 2;
  static const u32 SP[] = {3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97};
  for (u32 p : SP) if (n % p == 0) return n == p;
  if (n < 97 * 97) return true;
  Mont M(n);
  static const u64 B[] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
  for (u64 a : B) if (!sprp(M, n, a)) return false;
  return true;
}

static int SIGN, R;
static u64 X, T;
static std::vector<u64> Y, K;           // per level
static std::vector<u64> okbits[64];     // okbits[j]: bit i <-> k=2i allowed at level j (odd prime factors class <= j-1)
static std::vector<uint8_t> cls4;       // nibble table: class of prime l <= T, l coprime to 6, nibble index l/3 (0 = not prime)
static std::vector<u32> smallp;         // primes up to sqrt(T)+

static inline int cls_of(u64 l) { // l odd prime <= T
  if (l % 3 == 0) return 0;  // only primes >= 5 are stored (2 and 3 have weight 0 as factors)
  u64 i = l / 3; uint8_t b = cls4[i >> 1]; return (i & 1) ? (b >> 4) : (b & 15);
}
static inline void set_cls(u64 l, int c) {
  if (l % 3 == 0) return;  // l = 3: not stored
  u64 i = l / 3; uint8_t& b = cls4[i >> 1]; if (i & 1) b = (b & 15) | (c << 4); else b = (b & 0xF0) | c;
}
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

// Build class table for all odd primes l <= T (segmented; prime factors > sqrt(T) of l+s are < segment start).
static void build_class_table() {
  u64 sq = 2; while (sq * sq <= T + 2) sq++;
  { std::vector<char> c(sq + 1, 1); for (u64 i = 2; i <= sq; i++) if (c[i]) { smallp.push_back((u32)i); for (u64 j = i * i; j <= sq; j += i) c[j] = 0; } }
  cls4.assign(T / 6 + 2, 0);
  // first block [3, S0) by direct trial division
  u64 S0 = std::max<u64>(sq + 2, 1 << 16); if (S0 > T + 1) S0 = T + 1;
  for (u64 l = 3; l < S0; l += 2) {
    bool pr = true; for (u32 p : smallp) { if ((u64)p * p > l) break; if (l % p == 0) { pr = false; break; } }
    if (!pr) continue;
    u64 m = l + SIGN; int mc = 0;  // l>=3 so m>=2
    for (u32 p : smallp) { if ((u64)p * p > m) break; if (m % p == 0) { while (m % p == 0) m /= p; if (p >= 5) mc = std::max(mc, cls_of(p)); } }
    if (m > 1 && m >= 5) mc = std::max(mc, cls_of(m));
    set_cls(l, mc + 1);
  }
  // segments [lo, hi) of odd l, length <= lo-2 so that any prime factor of l+s above sqrt is <= (hi+1)/2 < lo
  std::vector<u64> rem; std::vector<uint8_t> mc, isp;
  for (u64 lo = S0 | 1; lo <= T;) {
    u64 len = std::min<u64>(1 << 22, lo - 2); u64 hi = std::min(T + 1, lo + len); len = hi - lo;
    isp.assign(len, 1); rem.resize(len); mc.assign(len, 0);
    for (u64 t = 0; t < len; t++) rem[t] = lo + t + SIGN;   // m values: m = l + s
    for (u32 p : smallp) {
      // primality of l in [lo,hi)
      u64 f = ((lo + p - 1) / p) * p; if (f < (u64)p * p) f = (u64)p * p;
      for (u64 x = f; x < hi; x += p) isp[x - lo] = 0;
      // factor m = l + s in [lo+s, hi+s)
      u64 mlo = lo + SIGN; u64 g = ((mlo + p - 1) / p) * p;
      int cp = p >= 5 ? cls_of(p) : 0;
      for (u64 m = g; m < hi + SIGN; m += p) { u64& r = rem[m - mlo]; do { r /= p; } while (r % p == 0); if (cp > mc[m - mlo]) mc[m - mlo] = cp; }
    }
    for (u64 t = 0; t < len; t++) {
      u64 l = lo + t; if (!(l & 1) || !isp[t]) continue;
      int c = mc[t]; if (rem[t] > 1) { u64 q = rem[t]; if (q >= lo) { fprintf(stderr, "class table: big factor not below segment\n"); exit(1); } c = std::max(c, cls_of(q)); }
      if (c + 1 > 15) { fprintf(stderr, "class > 15 in table\n"); exit(1); }
      set_cls(l, c + 1);
    }
    lo = hi;
  }
}

// okbits for levels j=2..R: k even <= K_j, every odd prime factor l>=5 of k has class <= j-1.
static void build_ok() {
  u64 Kmax = 0; for (int j = 3; j <= R; j++) Kmax = std::max(Kmax, K[j]);
  for (int j = 3; j <= R; j++) okbits[j].assign(K[j] / 2 / 64 + 2, 0);
  std::vector<u64> SK(R + 2, 0); for (int j = R; j >= 3; j--) SK[j] = std::max(SK[j + 1], K[j]);
  const u64 SEG = 1 << 20; std::vector<u64> rem(SEG); std::vector<uint8_t> mc(SEG);
  for (u64 lo = 1; lo <= Kmax / 2; lo += SEG) {  // index i, k = 2i
    u64 hi = std::min(Kmax / 2 + 1, lo + SEG), len = hi - lo;
    for (u64 t = 0; t < len; t++) { u64 k = 2 * (lo + t); rem[t] = k >> __builtin_ctzll(k); mc[t] = 0; }
    for (u32 p : smallp) {
      if (p == 2) continue; if ((u64)p * p > 2 * (hi - 1)) break;
      int cp = p >= 5 ? cls_of(p) : 0;
      for (u64 i = ((lo + p - 1) / p) * p; i < hi; i += p) { u64& r = rem[i - lo]; do { r /= p; } while (r % p == 0); if (cp > mc[i - lo]) mc[i - lo] = cp; }
    }
    for (u64 t = 0; t < len; t++) {
      int c = mc[t]; u64 r = rem[t]; if (r > 1) { if (r >= 5) c = std::max(c, cls_of(r)); }
      u64 i = lo + t, k = 2 * i;
      for (int j = std::max(3, c + 1); j <= R && SK[j] >= k; j++) if (k <= K[j]) okbits[j][i >> 6] |= 1ULL << (i & 63);
    }
  }
}

// does k (allowed at level j+1, k <= T) have a prime factor l > p with class(l) == j ?
static bool has_bigger_same_class_factor(u64 k, u64 p, int j) {
  u64 r = k >> __builtin_ctzll(k);
  for (u32 q : smallp) {
    if ((u64)q * q > r) break;
    if (r % q == 0) { while (r % q == 0) r /= q; if (q > p && q >= 5 && cls_of(q) == j) return true; }
  }
  if (r > 1 && r > p && r >= 5 && cls_of(r) == j) return true;
  return false;
}

// ---------- chain-budget pruning tables ----------
static const int PMAX = 16;
struct PruneMod { u32 M; std::vector<uint8_t> A; };   // A[(i*PMAX + P)*M + r]
static std::vector<PruneMod> PM;
static bool PRUNE = true;
static u64 pruned = 0;
static void build_prune(int Lmax) {
  for (std::vector<u32> ls : {std::vector<u32>{3, 5, 7, 11, 13}, std::vector<u32>{17, 19, 23}, std::vector<u32>{29, 31, 37}}) {
    PruneMod pm; pm.M = 1; for (u32 l : ls) pm.M *= l;
    const u32 M = pm.M; pm.A.assign((size_t)(Lmax + 1) * PMAX * M, 0);
    std::vector<uint8_t> nz(M); for (u32 r = 0; r < M; r++) { nz[r] = 1; for (u32 l : ls) if (r % l == 0) nz[r] = 0; }
    auto at = [&](int i, int P) { return &pm.A[((size_t)i * PMAX + P) * M]; };
    for (int P = 1; P < PMAX; P++) memcpy(at(0, P), nz.data(), M);
    for (int i = 1; i <= Lmax; i++)
      for (int P = 1; P < PMAX; P++) {
        uint8_t* dst = at(i, P);
        for (u32 r = 0; r < M; r++) {
          if (!nz[r]) continue;
          uint8_t ok = 0;
          for (int m = 1; m <= P && !ok; m++) {
            u64 nr = ((u64)2 * m * r + (u64)M * 4 - (u64)(SIGN > 0 ? 1 : M - 1)) % M;  // 2 m r - s mod M
            ok = at(i - 1, P / m)[nr];
          }
          dst[r] = ok;
        }
      }
    PM.push_back(std::move(pm));
  }
}
// true if candidate c at level jj (L = R - jj steps remain) provably has no class-R descendant <= X
static inline bool prune_c(u64 c, int jj) {
  int L = R - jj; if (L <= 0) return false;
  if (c <= 97) return false;  // the DP assumes every chain member exceeds the small primes (true for c > 97)
  u64 den = SIGN > 0 ? (c - 1) << L : c << L;
  u64 P = (SIGN > 0 ? X - 1 : X) / den;
  if (P >= (u64)PMAX) return false;
  if (P == 0) return true;   // even all k = 2 overshoots X
  for (const PruneMod& pm : PM) if (!pm.A[((size_t)L * PMAX + P) * pm.M + c % pm.M]) return true;
  return false;
}

// ---------- DFS with statistics ----------
struct Stats { u64 cnt[64], mn[64], mx[64]; u64 bits[64][64]; };  // bits[j][b]: class-j primes with bit length b+1
// Iterative DFS with an explicit stack; the checkpoint stores the exact stack, so resume is exact.
struct Frame { u64 p, imax, w, b; int64_t j; };
static Stats S;
static u64 tests_run = 0;
static std::vector<u64> topfound;  // class R and R-1 primes
static inline void record(int j, u64 p) {
  S.cnt[j]++; if (!S.mn[j] || p < S.mn[j]) S.mn[j] = p; if (p > S.mx[j]) S.mx[j] = p;
  S.bits[j][63 - __builtin_clzll(p)]++;
  if (j >= R - 1 && topfound.size() < 1000000) topfound.push_back((u64)j << 58 | p);
}
static inline u64 word_masked(const Frame& f) {  // allowed-k bits of word f.w for children of f.p (level f.j+1)
  u64 b = okbits[f.j + 1][f.w]; if (f.w == 0) b &= ~1ULL;
  if ((f.w << 6) + 63 > f.imax) { int lim = (int)(f.imax - (f.w << 6)); if (lim < 63) b &= (2ULL << lim) - 1; }
  return b;
}
struct L2e { u64 k, mf; };
static std::vector<L2e> L2;     // allowed even k <= K_2 for level-2 children, sorted by k
static bool make_frame(int j, u64 p, Frame& f) {  // children of class-j prime p at level j+1
  if (j >= R) return false;
  int jj = j + 1;
  if (j == 1) {
    u64 kmax = SIGN > 0 ? (Y[2] + 1) / p : (Y[2] - 1) / p;
    if (kmax < 2) return false;
    if (kmax > K[2]) { fprintf(stderr, "internal: k beyond K_2 (p=%llu)\n", (unsigned long long)p); exit(1); }
    f.p = p; f.j = 1; f.imax = kmax; f.w = 0; f.b = 1;
    return true;
  }
  u64 kmax = SIGN > 0 ? (Y[jj] + 1) / p : (Y[jj] - 1) / p;
  if (kmax < 2) return false;
  f.p = p; f.j = j; f.imax = kmax / 2; f.w = 0;
  if (2 * f.imax > K[jj]) { fprintf(stderr, "internal: k beyond K_%d (p=%llu)\n", jj, (unsigned long long)p); exit(1); }
  f.b = word_masked(f);
  return true;
}
int main(int argc, char** argv) {
  if (argc < 4) { fprintf(stderr, "usage: %s SIGN R X [CKPT]\n", argv[0]); return 2; }
  SIGN = atoi(argv[1]); R = atoi(argv[2]); X = strtoull(argv[3], 0, 10);
  if ((SIGN != 1 && SIGN != -1) || R < 3 || R > 60 || X < 100 || X >= (1ULL << 58) ) { fprintf(stderr, "bad args\n"); return 2; }
  double t0 = now();
  Y.assign(R + 1, 0); K.assign(R + 1, 0); Y[R] = X; for (int j = R; j > 1; j--) Y[j - 1] = (Y[j] + 1) / 2;
  // level-1 roots: l = 2^a 3^b - s prime, l <= Y_1, l >= 5
  std::vector<u64> roots;
  for (u64 a = 1; a <= Y[1] + 1; a *= 2) { for (u64 m = a; m <= Y[1] + 1; m *= 3) { u64 l = m - SIGN; if (l >= 5 && l <= Y[1] && is_prime(l)) roots.push_back(l); if (m > (u64)1e18) break; } if (a > (u64)1e18) break; }
  std::sort(roots.begin(), roots.end());
  // T: class table bound. K_2 = (Y_2+1)/5 is the largest unless some minq jumps; verified below.
  T = (Y[3] + 1) / (SIGN > 0 ? 13 : 11) + 1; if (T < 1000) T = 1000;  // >= K_3 (least class-2 prime: 13 for p+1, 11 for p-1); all K_j, j >= 3, are checked below
  T = T + T / 64 + 1000;
  build_class_table();
  if (getenv("DUMP_TABLE_COUNTS")) {  // test hook: class counts of all primes <= N from the table (N <= T)
    u64 Nn = strtoull(getenv("DUMP_TABLE_COUNTS"), 0, 10); if (Nn > T) Nn = T;
    u64 cc[17] = {0}; u64 mn[17] = {0};
    for (u64 l = 3; l <= Nn; l += 2) { int c = cls_of(l); if (c) { cc[c]++; if (!mn[c]) mn[c] = l; } }
    cc[1] += 2; mn[1] = 2;  // primes 2 and 3 (class 1 in both versions) are not stored in the table
    for (int c = 1; c <= 16; c++) if (cc[c]) printf("table class %d: count=%llu least=%llu\n", c, (unsigned long long)cc[c], (unsigned long long)mn[c]);
    return 0;
  }
  // minq_j: least class-j prime >= 5 (exact if <= T, else a valid lower bound)
  std::vector<u64> minq(R + 1, 0);
  minq[1] = 5;
  { std::vector<u64> mn(16, 0); for (u64 l = 5; l <= T; l += 2) { int c = cls_of(l); if (c && !mn[c]) mn[c] = l; }
    for (int j = 2; j <= R; j++) { if (j < 16 && mn[j]) minq[j] = mn[j]; else minq[j] = std::max(T + 1, 2 * minq[j - 1] - 1); } }
  for (int j = 2; j <= R; j++) {
    K[j] = (Y[j] + 1) / minq[j - 1];
    if (j >= 3 && K[j] > T) { fprintf(stderr, "K_%d=%llu exceeds T=%llu\n", j, (unsigned long long)K[j], (unsigned long long)T); return 1; }
  }
  build_ok();
  { // level-2 list: k = 2^a 3^b * prod c_i (a >= 1, c_i class-1 primes >= 5, i.e. the roots), k <= K_2
    std::vector<u64> C1(roots.begin(), roots.end());   // roots = all class-1 primes >= 5 up to Y_1 >= K_2
    const u64 KM = K[2];
    // products of class-1 primes (with repetition) <= KM/2 with their largest factor: DFS over non-decreasing sequences
    std::vector<L2e> base;
    struct It { u64 prod, mf; size_t i; };
    std::vector<It> S{{1, 0, 0}};
    while (!S.empty()) {
      It it = S.back(); S.pop_back();
      base.push_back({it.prod, it.mf});
      for (size_t t = it.i; t < C1.size(); t++) {
        if ((u128)it.prod * C1[t] > KM / 2) break;
        S.push_back({it.prod * C1[t], C1[t], t});   // C1 sorted ascending, so C1[t] is the largest factor so far
      }
    }
    for (const L2e& b : base)
      for (u64 a2 = 2; (u128)a2 * b.k <= KM; a2 *= 2)
        for (u64 m = a2; (u128)m * b.k <= KM; m *= 3) L2.push_back({m * b.k, b.mf});
    std::sort(L2.begin(), L2.end(), [](const L2e& x, const L2e& y) { return x.k < y.k; });
    for (size_t i = 1; i < L2.size(); i++) if (L2[i].k == L2[i - 1].k) { fprintf(stderr, "duplicate in L2\n"); return 1; }
    printf("# level-2 list: %zu allowed k <= K_2=%llu (class-1 primes: %zu)\n", L2.size(), (unsigned long long)KM, C1.size());
  }
  if (getenv("PRUNE") && atoi(getenv("PRUNE")) == 0) PRUNE = false;
  if (PRUNE) build_prune(R);
  if (getenv("SETUP_ONLY")) {  // test hook: report peak memory after setup and exit
    FILE* f = fopen("/proc/self/status", "r"); char line[256];
    while (f && fgets(line, sizeof line, f)) if (!strncmp(line, "VmHWM", 5) || !strncmp(line, "VmRSS", 5)) fputs(line, stdout);
    if (f) fclose(f);
    printf("T=%llu setup %.1fs\n", (unsigned long long)T, now() - t0); return 0;
  }
  printf("# es_prune2 sign=%+d R=%d X=%llu T=%llu PRUNE=%d setup=%.1fs\n", SIGN, R, (unsigned long long)X, (unsigned long long)T, (int)PRUNE, now() - t0);
  fflush(stdout);
  memset(&S, 0, sizeof S);
  std::vector<Frame> st; st.reserve(64); u64 ri = 0;
  const char* ckfile = argc > 4 ? argv[4] : nullptr;
  double ck_secs = getenv("CKPT_SECS") ? atof(getenv("CKPT_SECS")) : 300;
  if (ckfile) { FILE* f = fopen(ckfile, "rb"); if (f) { u64 hdr[6];
      bool good = fread(hdr, 8, 6, f) == 6 && hdr[0] == 0x45534532u && hdr[1] == (u64)(SIGN + 2) && hdr[2] == (u64)R && hdr[3] == X;
      if (good) { ri = hdr[4]; st.resize(hdr[5]); good = (st.empty() || fread(st.data(), sizeof(Frame), st.size(), f) == st.size()) && fread(&S, sizeof S, 1, f) == 1 && fread(&tests_run, 8, 1, f) == 1; }
      u64 ntf = 0; if (good) good = fread(&ntf, 8, 1, f) == 1; if (good) { topfound.resize(ntf); good = !ntf || fread(topfound.data(), 8, ntf, f) == ntf; }
      fclose(f);
      if (!good) { fprintf(stderr, "checkpoint present but unreadable or for other parameters; refusing to continue\n"); return 1; }
      printf("# resumed from checkpoint: root index %llu, stack depth %zu, tests so far %llu\n", (unsigned long long)ri, st.size(), (unsigned long long)tests_run);
  } }
  auto save_ck = [&]() {
    if (!ckfile) return; std::string tmp = std::string(ckfile) + ".tmp"; FILE* f = fopen(tmp.c_str(), "wb"); if (!f) { perror("ckpt"); exit(1); }
    u64 hdr[6] = {0x45534532u, (u64)(SIGN + 2), (u64)R, X, ri, (u64)st.size()}; fwrite(hdr, 8, 6, f);
    if (!st.empty()) fwrite(st.data(), sizeof(Frame), st.size(), f);
    fwrite(&S, sizeof S, 1, f); fwrite(&tests_run, 8, 1, f);
    u64 ntf = topfound.size(); fwrite(&ntf, 8, 1, f); if (ntf) fwrite(topfound.data(), 8, ntf, f);
    if (fclose(f) != 0) { perror("ckpt close"); exit(1); } rename(tmp.c_str(), ckfile);
    fprintf(stderr, "[ckpt %.0fs] root=%llu depth=%zu tests=%llu\n", now() - t0, (unsigned long long)ri, st.size(), (unsigned long long)tests_run);
  };
  if (ri == 0 && st.empty()) { for (u64 l : {2ULL, 3ULL}) if (l <= Y[1]) record(1, l); }
  double lastck = now(); u64 iter = 0;
  for (;;) {
    // consistent state here: every candidate consumed so far has been fully processed
    if ((++iter & 0xFFFFF) == 0 && now() - lastck > ck_secs) { save_ck(); lastck = now(); }
    if (st.empty()) {
      if (ri >= roots.size()) break;
      u64 q = roots[ri++]; record(1, q); Frame f; if (make_frame(1, q, f)) st.push_back(f);
      continue;
    }
    Frame& f = st.back();
    if (f.j == 1) {
      if (f.w >= L2.size() || L2[f.w].k > f.imax) { st.pop_back(); continue; }
      const L2e e = L2[f.w++];
      u64 k = e.k, p = f.p, c = k * p - SIGN; tests_run++;
      if (PRUNE && prune_c(c, 2)) { pruned++; continue; }
      if (!is_prime(c)) continue;
      if (e.mf > p) continue;  // a larger class-1 factor of k is the canonical parent
      record(2, c);
      Frame g; if (make_frame(2, c, g)) st.push_back(g);
      continue;
    }
    if (!f.b) {
      if (++f.w > (f.imax >> 6)) { st.pop_back(); continue; }
      f.b = word_masked(f); continue;
    }
    int t = __builtin_ctzll(f.b); f.b &= f.b - 1;
    u64 k = 2 * ((f.w << 6) + t), p = f.p, c = k * p - SIGN; int j = (int)f.j; tests_run++;
    if (PRUNE && prune_c(c, j + 1)) { pruned++; continue; }
    if (!is_prime(c)) continue;
    if (k > p && has_bigger_same_class_factor(k, p, j)) continue;  // not the canonical parent
    record(j + 1, c);
    Frame g; if (make_frame(j + 1, c, g)) st.push_back(g);  // invalidates f (not used below)
  }
  save_ck();
  for (int j = 1; j <= R; j++)
    printf("level %2d Y=%llu K=%llu count=%llu min=%llu max=%llu\n", j, (unsigned long long)Y[j], (unsigned long long)K[j],
           (unsigned long long)S.cnt[j], (unsigned long long)S.mn[j], (unsigned long long)S.mx[j]);
  // counts of class-j primes in [2^b, 2^(b+1)), complete for 2^(b+1)-1 <= Y_j
  for (int j = 1; j <= R; j++) { printf("bits %2d:", j); for (int b = 0; b < 64 && (1ULL << b) <= Y[j]; b++) printf(" %llu", (unsigned long long)S.bits[j][b]); printf("\n"); }
  std::sort(topfound.begin(), topfound.end());
  for (u64 v : topfound) printf("class %d prime %llu\n", (int)(v >> 58), (unsigned long long)(v & ((1ULL << 58) - 1)));
  printf("# tests=%llu pruned=%llu total %.1fs (this process)\n", (unsigned long long)tests_run, (unsigned long long)pruned, now() - t0);
  return 0;
}
