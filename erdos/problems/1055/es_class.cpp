// es_class.cpp -- exhaustive enumeration of Erdős–Selfridge prime classes (Erdős problem #1055).
//
// Class (sign s = +1 uses p+1, s = -1 uses p-1):
//   p is in class 1 if p+s has no prime factor >= 5;
//   otherwise class(p) = 1 + max{ class(q) : q prime, q >= 5, q | p+s }.
//
// For a target class R and height X this program computes, for every j = 1..R, the COMPLETE set
//   L_j = { p prime : class(p) = j, p <= Y_j },   Y_R = X,  Y_{j-1} = floor((Y_j + 1) / 2).
// Correctness argument (see NOTES.md): a class-j prime p (j >= 2) has p+s = k*q with q >= 5 prime of
// class j-1 and every prime factor of k in {2,3} or of class <= j-1. Since p is odd, k is even, so
// q <= (p+s)/2 <= Y_{j-1}: q is in L_{j-1}. Conversely every such k*q - s that is prime has class j.
// Whether a prime l <= K_j := max k has class <= j-1 is decided by membership in L_1..L_{j-1};
// this is valid because the program checks K_j <= Y_i for all i < j (completeness of L_i up to Y_i).
//
// Usage: es_class SIGN R X [CKPTDIR]
//   SIGN = +1 or -1, R = target class, X = height (<= 4e18). Writes per-level summary lines to stdout.
//   If CKPTDIR is given, each completed level is saved as CKPTDIR/L<sign>_<R>_<X>_<j>.bin (uint64 LE)
//   and reused on restart.
// Build: g++ -O3 -march=native -o es_class es_class.cpp
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <algorithm>
#include <string>
#include <chrono>
typedef uint64_t u64;
typedef unsigned __int128 u128;

// ---------- deterministic Miller-Rabin for n < 2^64 (Montgomery form) ----------
static inline u64 mont_inv(u64 n) { u64 x = n; for (int i = 0; i < 6; i++) x *= 2 - n * x; return x; }
struct Mont {
  u64 n, ninv, r2, one;
  Mont(u64 n_) : n(n_) {
    ninv = mont_inv(n);  // n*ninv == 1 mod 2^64
    u128 r = ((u128)1 << 64) % n; one = (u64)r;
    r2 = (u64)(((u128)one * one) % n);
  }
  inline u64 redc(u128 t) const {
    u64 m = (u64)t * (0 - ninv);  // m = -t/n mod 2^64
    u128 s = t + (u128)m * n;
    u64 res = (u64)(s >> 64);
    // carry handling: t + m*n may overflow 128 bits only if n >= 2^63; we require n < 2^63.
    return res >= n ? res - n : res;
  }
  inline u64 mul(u64 a, u64 b) const { return redc((u128)a * b); }
  inline u64 to(u64 a) const { return mul(a % n, r2); }
};
static bool sprp(const Mont& M, u64 n, u64 a) {
  a %= n; if (a == 0) return true;
  u64 d = n - 1; int s = 0; while (!(d & 1)) { d >>= 1; s++; }
  u64 x = M.one, b = M.to(a), e = d;
  while (e) { if (e & 1) x = M.mul(x, b); b = M.mul(b, b); e >>= 1; }
  u64 mone = n - M.one;  // Montgomery form of -1
  if (x == M.one || x == mone) return true;
  for (int i = 1; i < s; i++) { x = M.mul(x, x); if (x == mone) return true; if (x == M.one) return false; }
  return false;
}
static const u64 SMALLP[] = {3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97};
static bool is_prime(u64 n) {
  if (n < 2) return false;
  if (n % 2 == 0) return n == 2;
  for (u64 p : SMALLP) { if (n % p == 0) return n == p; }
  if (n < 97 * 97) return true;
  Mont M(n);
  // Sinclair's 7 bases: deterministic for all n < 2^64.
  static const u64 B[] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
  for (u64 a : B) if (!sprp(M, n, a)) return false;
  return true;
}

// ---------- helpers ----------
static int SIGN;
static std::string ckpt_name(const char* dir, int R, u64 X, int j) {
  char buf[512]; snprintf(buf, sizeof buf, "%s/L%c_%d_%llu_%d.bin", dir, SIGN > 0 ? 'p' : 'm', R, (unsigned long long)X, j);
  return buf;
}
static bool load(const std::string& f, std::vector<u64>& v) {
  FILE* fp = fopen(f.c_str(), "rb"); if (!fp) return false;
  fseek(fp, 0, SEEK_END); long sz = ftell(fp); fseek(fp, 0, SEEK_SET);
  if (sz < 8 || sz % 8) { fclose(fp); return false; }
  u64 cnt; if (fread(&cnt, 8, 1, fp) != 1 || (long)(8 * (cnt + 1)) != sz) { fclose(fp); return false; }
  v.resize(cnt); if (cnt && fread(v.data(), 8, cnt, fp) != cnt) { fclose(fp); return false; }
  fclose(fp); return true;
}
static void save(const std::string& f, const std::vector<u64>& v) {
  std::string tmp = f + ".tmp"; FILE* fp = fopen(tmp.c_str(), "wb"); if (!fp) { perror("save"); exit(1); }
  u64 cnt = v.size(); fwrite(&cnt, 8, 1, fp); if (cnt) fwrite(v.data(), 8, cnt, fp);
  if (fclose(fp) != 0) { perror("save close"); exit(1); }
  rename(tmp.c_str(), f.c_str());
}
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

// okE bitmap: bit i set iff k = 2*i (i >= 1) has all prime factors in `allowed` (sorted primes, includes 2,3).
static std::vector<u64> build_ok_even(u64 K, const std::vector<u64>& allowed) {
  u64 nE = K / 2 + 1;  // indices 0..K/2
  std::vector<u64> bits((nE + 63) / 64, 0);
  const u64 SEG = 1 << 20;  // segment over k values (even k only stored via rem array of even numbers)
  std::vector<u64> rem(SEG);
  for (u64 lo = 1; lo < nE; lo += SEG) {  // index i in [lo, hi): k = 2i
    u64 hi = std::min(nE, lo + SEG), len = hi - lo;
    for (u64 t = 0; t < len; t++) { u64 k = 2 * (lo + t); rem[t] = k >> __builtin_ctzll(k); }  // strip 2s
    for (u64 l : allowed) {
      if (l == 2) continue;
      if (l > 2 * (hi - 1)) break;
      // even k = 2i divisible by l (odd) <=> i divisible by l
      u64 first = ((lo + l - 1) / l) * l;
      for (u64 i = first; i < hi; i += l) {
        u64& r = rem[i - lo];
        do { r /= l; } while (r % l == 0);
      }
    }
    for (u64 t = 0; t < len; t++) if (rem[t] == 1) { u64 i = lo + t; bits[i >> 6] |= 1ULL << (i & 63); }
  }
  return bits;
}

int main(int argc, char** argv) {
  if (argc < 4) { fprintf(stderr, "usage: %s SIGN(+1|-1) R X [CKPTDIR]\n", argv[0]); return 2; }
  SIGN = atoi(argv[1]); int R = atoi(argv[2]); u64 X = strtoull(argv[3], 0, 10);
  const char* dir = argc > 4 ? argv[4] : nullptr;
  if ((SIGN != 1 && SIGN != -1) || R < 1 || R > 60 || X < 10 || X > (u64)4e18) { fprintf(stderr, "bad args\n"); return 2; }
  std::vector<u64> Y(R + 1); Y[R] = X; for (int j = R; j > 1; j--) Y[j - 1] = (Y[j] + 1) / 2;
  printf("# es_class sign=%+d R=%d X=%llu\n", SIGN, R, (unsigned long long)X);
  std::vector<std::vector<u64>> L(R + 1);
  double t0 = now();
  for (int j = 1; j <= R; j++) {
    double t1 = now(); u64 tests = 0, Kj = 0;
    bool loaded = dir && load(ckpt_name(dir, R, X, j), L[j]);
    if (!loaded) {
      std::vector<u64>& out = L[j];
      if (j == 1) {
        for (u64 a = 1; a <= Y[1] + 1; a *= 2) {
          for (u64 m = a; m <= Y[1] + 1; m *= 3) {
            u64 p = m - SIGN; tests++;
            if (p >= 2 && p <= Y[1] && is_prime(p)) out.push_back(p);
            if (m > (u64)4e18 / 3) break;
          }
          if (a > (u64)4e18 / 2) break;
        }
        std::sort(out.begin(), out.end());
      } else {
        // q candidates: class j-1 primes >= 5
        std::vector<u64> Q; for (u64 q : L[j - 1]) if (q >= 5) Q.push_back(q);
        if (Q.empty()) { printf("level %d: no class-%d primes >= 5 up to Y=%llu; stopping\n", j, j - 1, (unsigned long long)Y[j - 1]); break; }
        u64 qmin = Q.front();
        Kj = (Y[j] + 1) / qmin;
        for (int i = 1; i < j; i++)
          if (Kj > Y[i]) { fprintf(stderr, "completeness check failed: K_%d=%llu > Y_%d=%llu\n", j, (unsigned long long)Kj, i, (unsigned long long)Y[i]); return 1; }
        // allowed primes for k: 2, 3 and all primes of class <= j-1 up to Kj
        std::vector<u64> allowed = {2, 3};
        for (int i = 1; i < j; i++) for (u64 l : L[i]) if (l >= 5 && l <= Kj) allowed.push_back(l);
        std::sort(allowed.begin(), allowed.end());
        allowed.erase(std::unique(allowed.begin(), allowed.end()), allowed.end());
        std::vector<u64> ok = build_ok_even(Kj, allowed);
        for (u64 q : Q) {
          u64 kmax = SIGN > 0 ? (Y[j] + 1) / q : (Y[j] - 1) / q;
          if (kmax < 2) break;  // Q sorted ascending
          u64 imax = kmax / 2;  // k = 2i, i in [1, imax]
          if (imax > Kj / 2) { fprintf(stderr, "internal error: imax > Kj/2\n"); return 1; }
          for (u64 w = 0; w <= (imax >> 6); w++) {
            u64 b = ok[w];
            if (w == 0) b &= ~1ULL;  // i = 0 excluded
            if ((w << 6) + 63 > imax) { int lim = (int)(imax - (w << 6)); b &= (lim >= 63) ? ~0ULL : ((2ULL << lim) - 1); }
            while (b) {
              int t = __builtin_ctzll(b); b &= b - 1;
              u64 k = 2 * ((w << 6) + t);
              u64 p = k * q - SIGN; tests++;
              if (is_prime(p)) out.push_back(p);
            }
          }
        }
        std::sort(out.begin(), out.end());
        out.erase(std::unique(out.begin(), out.end()), out.end());
      }
      if (dir) save(ckpt_name(dir, R, X, j), L[j]);
    }
    const std::vector<u64>& v = L[j];
    printf("level %2d Y=%llu K=%llu count=%llu min=%llu max=%llu tests=%llu time=%.1fs%s\n", j,
           (unsigned long long)Y[j], (unsigned long long)Kj, (unsigned long long)v.size(),
           (unsigned long long)(v.empty() ? 0 : v.front()), (unsigned long long)(v.empty() ? 0 : v.back()),
           (unsigned long long)tests, now() - t1, loaded ? " (loaded)" : "");
    fflush(stdout);
    if (v.empty()) { printf("no class-%d primes <= %llu\n", j, (unsigned long long)Y[j]); break; }
  }
  printf("# total time %.1fs\n", now() - t0);
  return 0;
}
