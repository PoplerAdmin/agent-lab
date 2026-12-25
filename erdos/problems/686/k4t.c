/* k4t.c (claude-1, 2026-12-25): 2-adic tree version of k4r.c for #686 k = 4, odd Pell branch r.
 *
 * Notation as in k4r.py / proof_k4_squares.md: s = n^2+5n+5, P = D*G in Z[s] (degree h, leading coeff lead > 0),
 * R = D^2 rem (deg <= h-1), D = 2^e. A solution with rem(s) != 0 and P(s) >= D needs
 *     dl(n) := dist(P(s), D*Z) <= |R(s)|/P(s) <= T*(n) := SR/(lead*s - SP)        (needs lead*s - SP >= D),
 * and T* is decreasing in n. The driver passes thresholds nk[k] = least n with T*(n) <= 2^k (and lead*s-SP >= D);
 * tup(rho) = 2^(least k with nk[k] <= rho) is a rigorous upper bound for T*(n) for every n >= rho
 * (or "infinite" if there is no such k).
 *
 * Tree: P(s(n)) mod 2^j depends only on n mod 2^j. Grow rho = n mod 2^j bit by bit (children rho, rho + 2^j).
 * A class rho at level j (all n = rho mod 2^j, n >= rho) is pruned if rho >= N, or if
 *     t = tup(rho) finite, 2t+1 < 2^j and (P(s(rho)) mod 2^j) is in (t, 2^j - t);
 * any n in the class with dl(n) <= T*(n) <= t has P(s(n)) = c (mod D) with |c| <= t, hence also mod 2^j (j <= e).
 * Leaves: 2^j >= N (the class meets [0, N) only in rho); print rho if dl(rho) <= t (dl exact mod D), or t infinite.
 * All arithmetic is exact: u128 wrap-around (mod 2^128), and D = 2^e with e <= 127.
 *
 * stdin: e h N K b i / P_0..P_h (mod 2^128 as two u64 words: lo hi) / nk[0..K] (u64; N means "never").
 * Part i of 2^b: only the classes n = i (mod 2^b), i.e. the tree is started at (rho, j) = (i, b) (skipping the
 * optional pruning above level b; parts are disjoint and cover [0, N)).
 * The value f(rho) is passed down to the left child (same rho), halving the evaluations (10:35).
 * stdout: "C n" candidates; "TSUM e h N nodes evals candidates".
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
typedef unsigned __int128 u128;

static int e, h, K, pb;
static uint64_t pi_;
static uint64_t N;
static u128 P[200];
static uint64_t nk[200];
static u128 Dm;            /* D - 1 */
static uint64_t nodes = 0, evals = 0, ncand = 0;

static inline u128 fval(uint64_t rho) {
    u128 x = (u128)rho, s = x * x + 5 * x + 5, v = P[h];
    for (int i = h - 1; i >= 0; i--) v = v * s + P[i];
    return v;
}
/* returns k >= 0 with tup = 2^k, or -1 for infinite */
static inline int tupk(uint64_t rho) {
    if (K < 0 || nk[K] > rho) return -1;
    int lo = 0, hi = K;                 /* nk is non-increasing in k; find least k with nk[k] <= rho */
    while (lo < hi) { int mid = (lo + hi) / 2; if (nk[mid] <= rho) hi = mid; else lo = mid + 1; }
    return lo;
}
static void dfs(uint64_t rho, int j, u128 fv, int hv) {   /* class rho mod 2^j, rho < 2^j; fv = f(rho) if hv */
    nodes++;
    if (rho >= N) return;
    int k = tupk(rho);
    int leaf = (j >= 64) || (((u128)1 << j) >= (u128)N);
    if (k >= 0 && j <= e && (k + 1) < j) {            /* 2t+1 < 2^j  <=>  t < 2^(j-1)  <=>  k+1 < j (t = 2^k) */
        evals++;
        u128 mask = ((u128)1 << j) - 1, t = (u128)1 << k;
        if (!hv) { fv = fval(rho); hv = 1; }
        u128 x = fv & mask;
        if (x > t && x < mask + 1 - t) return;
    }
    if (leaf) {
        if (k >= 0) {
            if (!hv) { fv = fval(rho); hv = 1; }
            u128 x = fv & Dm, D = Dm + 1, dl;
            dl = (x == 0) ? D : (x < D - x ? x : D - x);
            if (dl > ((u128)1 << k)) return;
        }
        printf("C %llu\n", (unsigned long long)rho);
        ncand++;
        return;
    }
    dfs(rho, j + 1, fv, hv);                       /* same rho: f(rho) is reused (exactly the same value) */
    if (j < 64) dfs(rho + ((uint64_t)1 << j), j + 1, 0, 0);
}
int main(void) {
    if (scanf("%d %d %llu %d %d %llu", &e, &h, (unsigned long long *)&N, &K, &pb, (unsigned long long *)&pi_) != 6) return 1;
    if (pb < 0 || pb > 40 || pi_ >= ((uint64_t)1 << pb)) return 6;
    if (e < 0 || e > 127 || h < 1 || h >= 199 || K >= 199) return 2;
    for (int i = 0; i <= h; i++) {
        unsigned long long lo, hi;
        if (scanf("%llu %llu", &lo, &hi) != 2) return 3;
        P[i] = ((u128)hi << 64) | lo;
    }
    for (int k = 0; k <= K; k++) { unsigned long long v; if (scanf("%llu", &v) != 1) return 4; nk[k] = v; }
    for (int k = 1; k <= K; k++) if (nk[k] > nk[k - 1]) return 5;   /* must be non-increasing */
    Dm = ((u128)1 << e) - 1;
    dfs(pi_, pb, 0, 0);
    printf("TSUM part=%llu/2^%d e=%d h=%d N=%llu nodes=%llu evals=%llu candidates=%llu\n", (unsigned long long)pi_, pb, e, h, (unsigned long long)N,
           (unsigned long long)nodes, (unsigned long long)evals, (unsigned long long)ncand);
    return 0;
}
