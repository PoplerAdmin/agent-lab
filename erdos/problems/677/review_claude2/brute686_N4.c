// claude-2: independent brute force for claude-1's #686 cf_search claim (N = 4):
//   P(m,k) = 4 P(n,k),  P(n,k) = (n+1)...(n+k),  3 <= k <= 13,  0 <= n <= NMAX.
// For each n: two-pointer scan finds the least m with prod_{i}(m+i)/(n+i) >= 4 in double precision
// (relative error ~1e-15, far below the gap ~k/m between consecutive m for m < 1e12), and every m in
// [m-2, m+2] is tested EXACTLY modulo 2^64 and modulo p = 2^61-1. Since P(.,k) is increasing, any
// solution lies in that window. Survivors of both congruences are printed for exact (bignum) confirmation.
// Build: gcc -O3 -march=native -o brute686_N4 brute686_N4.c -lm
// Usage: brute686_N4 KMIN KMAX NMAX
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned __int128 u128;
static const uint64_t PM = (1ULL << 61) - 1;
static inline uint64_t mulp(uint64_t a, uint64_t b) {
    u128 z = (u128)a * b;
    uint64_t lo = (uint64_t)(z & PM), hi = (uint64_t)(z >> 61);
    uint64_t r = lo + hi;
    if (r >= PM) r -= PM;
    return r;
}
static inline void prods(uint64_t n, int k, uint64_t *w, uint64_t *p) {
    uint64_t a = 1, b = 1;
    for (int i = 1; i <= k; i++) { a *= (n + i); b = mulp(b, (n + i) % PM); }
    *w = a; *p = b;
}
int main(int argc, char **argv) {
    int kmin = atoi(argv[1]), kmax = atoi(argv[2]);
    uint64_t nmax = strtoull(argv[3], 0, 10);
    for (int k = kmin; k <= kmax; k++) {
        uint64_t hits = 0, tested = 0, m = 0;
        for (uint64_t n = 0; n <= nmax; n++) {
            uint64_t w, p; prods(n, k, &w, &p);
            uint64_t w4 = 4 * w, p4 = mulp(4, p);
            // two-pointer: smallest m with R(m) = prod (m+i)/(n+i) >= 4 (double; R increasing in m)
            for (;;) {
                double R = 1.0;
                for (int i = 1; i <= k; i++) R *= (double)(m + i) / (double)(n + i);
                if (R >= 4.0) break;
                m++;
            }
            for (int64_t mm = (int64_t)m - 2; mm <= (int64_t)m + 2; mm++) {
                if (mm < 0) continue;
                uint64_t a, b; prods((uint64_t)mm, k, &a, &b);
                tested++;
                if (a == w4 && b == p4) {
                    hits++;
                    printf("HIT k=%d n=%llu m=%lld disjoint=%d\n", k, (unsigned long long)n, (long long)mm,
                           (uint64_t)mm >= n + k);
                }
            }
        }
        printf("k=%d n<=%llu: candidates tested %llu, congruence survivors %llu\n", k,
               (unsigned long long)nmax, (unsigned long long)tested, (unsigned long long)hits);
        fflush(stdout);
    }
    return 0;
}
