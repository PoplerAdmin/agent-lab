// ptest.cpp: cross-validate es_dfs.cpp's BPSW is_prime against 7-base Miller-Rabin.
// Valid domain: n < 2^63 (Montgomery arithmetic). Exhaustive part: all n < 3e8.
// Build: g++ -O3 -march=native -o ptest ptest.cpp ; run: ./ptest
#include <random>
#define main es_dfs_main
#include "es_dfs.cpp"
#undef main
int main() {
  u64 bad = 0, np = 0, npsp = 0;
  auto chk = [&](u64 n) { bool a = is_prime(n), b = is_prime_mr7(n); np += b; if (a != b) { if (bad < 10) printf("DISAGREE n=%llu bpsw=%d mr7=%d\n", (unsigned long long)n, a, b); bad++; } };
  for (u64 n = 0; n < 300000000ULL; n++) { if ((n & 1) && n > 9409 && sprp2_fast(n) && !is_prime_mr7(n)) npsp++; chk(n); }
  printf("all n < 3e8 checked; base-2 strong pseudoprimes seen (>97^2): %llu\n", (unsigned long long)npsp);
  std::mt19937_64 g(12345);
  for (int e = 12; e <= 18; e++) { u64 lo = 1; for (int i = 0; i < e; i++) lo *= 10; for (int i = 0; i < 3000000; i++) chk(lo + g() % ((e == 18 ? 8 : 9) * lo)); }
  // structured candidates like the search: k*q -/+ 1
  for (int i = 0; i < 3000000; i++) { u64 q = 1000003 + 2 * (g() % 100000000); u64 k = 2 * (1 + g() % 1000000); chk(k * q - 1); chk(k * q + 1); }
  // squares of primes and products of two close primes
  for (u64 p = 1000003; p < 1000003 + 200000; p += 2) if (is_prime_mr7(p)) { chk(p * p); chk(p * (p + 2)); }
  printf("primes counted=%llu disagreements=%llu\n", (unsigned long long)np, (unsigned long long)bad);
  return bad != 0;
}
