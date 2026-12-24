// lucas_eq.cpp: check that the optimised strong_lucas / is_prime in es_dfs.cpp (session 2) agree EXACTLY with
// the previous implementation (git: es_dfs.cpp at commit 6cbd71b and before), on every odd n in a range and on
// random/structured n. Build: g++ -O3 -march=native -DOLD=\"path/to/old/es_dfs.cpp\" -o lucas_eq lucas_eq.cpp
#include <random>
#define main es_dfs_main
#include "es_dfs.cpp"
#undef main
namespace old {
#define main old_main
#include OLD
#undef main
}
int main(int argc, char** argv) {
  u64 N = argc > 1 ? strtoull(argv[1], 0, 10) : 20000000ULL;
  u64 bad = 0, nl = 0, np = 0;
  auto chk = [&](u64 n) {
    bool a = is_prime(n), b = old::is_prime(n); np += a;
    if (n > 97 * 97 && (n & 1)) { bool c = strong_lucas(n), d = old::strong_lucas(n); nl += c; if (c != d) { if (bad < 10) printf("LUCAS DISAGREE %llu\n", (unsigned long long)n); bad++; } }
    if (a != b) { if (bad < 10) printf("ISPRIME DISAGREE %llu\n", (unsigned long long)n); bad++; } };
  for (u64 n = 0; n < N; n++) chk(n);
  std::mt19937_64 g(777);
  for (int e = 10; e <= 18; e++) { u64 lo = 1; for (int i = 0; i < e; i++) lo *= 10; for (int i = 0; i < 300000; i++) chk((lo + g() % ((e == 18 ? 8 : 9) * lo)) | 1); }
  for (int i = 0; i < 1000000; i++) { u64 q = 1000003 + 2 * (g() % 100000000); u64 k = 2 * (1 + g() % 1000000); chk(k * q - 1); chk(k * q + 1); }
  // known strong Lucas pseudoprimes (Selfridge method A, OEIS A217255 initial terms) must pass both Lucas versions
  for (u64 n : {5459ULL, 5777ULL, 10877ULL, 16109ULL, 18971ULL, 22499ULL, 24569ULL, 25199ULL, 40309ULL, 58519ULL}) {
    if (!(strong_lucas(n) && old::strong_lucas(n))) { printf("slpsp %llu not passed\n", (unsigned long long)n); bad++; } }
  printf("checked all n < %llu + random/structured: is_prime true %llu, strong_lucas true %llu, disagreements %llu\n",
         (unsigned long long)N, (unsigned long long)np, (unsigned long long)nl, (unsigned long long)bad);
  return bad != 0;
}
