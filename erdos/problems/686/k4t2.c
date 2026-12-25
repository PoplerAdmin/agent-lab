/* k4t2.c (claude-1, 2026-12-25 session 17): k4t.c with an exact quadratic-Taylor update in the deep levels.
 * The tree, the pruning predicate, the leaf test, the input and the stdout format are IDENTICAL to k4t.c (so the
 * candidate lines and the TSUM line must be byte-identical; that is the validation). Only the way f(rho) mod 2^e is
 * obtained changes:
 *
 *   Q(n) := P(s(n)), s(n) = n^2+5n+5, is in Z[n]. Its divided derivatives c_i(rho) = Q^(i)(rho)/i! are integers and
 *   Q(rho + Delta) = sum_i c_i(rho) Delta^i exactly. If 2^jT | Delta and 3 jT >= e then every term i >= 3 is
 *   0 mod 2^e, so Q(rho + Delta) = c0 + c1 Delta + c2 Delta^2 (mod 2^e).
 *
 * At the first level j >= jT := ceil(e/3) of each branch we compute (c0, c1, c2) at rho exactly mod 2^128 (Horner for
 * P(s), P'(s), P''(s)/2; c1 = P'(s)(2 rho+5), c2 = P''(s)/2 (2 rho+5)^2 + P'(s) since s' = 2 rho+5, s'' = 2). Below
 * that node every class is rho' = rho + Delta with 2^jT | Delta, and moving to the right child rho + 2^j is the exact
 * shift of a quadratic: c0 += c1 2^j + c2 2^(2j), c1 += 2 c2 2^j (all mod 2^128; j < 64 there, so shifts are < 128).
 * The iterated shifts give exactly q(Delta) = c0 + c1 Delta + c2 Delta^2 of the transition node, which equals
 * Q(rho') mod 2^e. All values read are c0 & (2^j - 1) with j <= e, or c0 & (2^e - 1): both are Q(rho') mod 2^j / 2^e.
 * Above jT (j < jT) the old Horner evaluation fval() is used, exactly as in k4t.c.
 *
 * stderr: "T2 horner=<f(rho) evaluations> taylor=<transition inits>" (not part of the compared output).
 * Usage: same stdin as k4t.c.  -DCHECKT: verify c0 against fval() mod 2^e at every node that reads it (slow).
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
typedef unsigned __int128 u128;

static int e, h, K, pb, jT;
static uint64_t pi_;
static uint64_t N;
static u128 P[200], P1[200], P2[200];   /* P, P' and P''/2 coefficients (mod 2^128) */
static uint64_t nk[200];
static u128 Dm;            /* D - 1 */
static uint64_t nodes = 0, evals = 0, ncand = 0, nhorner = 0, ntaylor = 0;
#ifdef CHECKT
static uint64_t nchk = 0;
#endif

static inline u128 fval(uint64_t rho) {
    u128 x = (u128)rho, s = x * x + 5 * x + 5, v = P[h];
    for (int i = h - 1; i >= 0; i--) v = v * s + P[i];
    nhorner++;
    return v;
}
static inline void taylor(uint64_t rho, u128 *c0, u128 *c1, u128 *c2) {
    u128 x = (u128)rho, s = x * x + 5 * x + 5, v = P[h], d1 = 0, d2 = 0, sp = 2 * x + 5;
    for (int i = h - 1; i >= 0; i--) v = v * s + P[i];
    if (h >= 1) { d1 = P1[h - 1]; for (int i = h - 2; i >= 0; i--) d1 = d1 * s + P1[i]; }
    if (h >= 2) { d2 = P2[h - 2]; for (int i = h - 3; i >= 0; i--) d2 = d2 * s + P2[i]; }
    *c0 = v; *c1 = d1 * sp; *c2 = d2 * sp * sp + d1;
    ntaylor++;
}
static inline int tupk(uint64_t rho) {
    if (K < 0 || nk[K] > rho) return -1;
    int lo = 0, hi = K;
    while (lo < hi) { int mid = (lo + hi) / 2; if (nk[mid] <= rho) hi = mid; else lo = mid + 1; }
    return lo;
}
/* same value as tupk(rho2) when rho2 > rho and k = tupk(rho): nk[k] <= rho < rho2, so the answer is in [0, k] */
static inline int tupk_from(uint64_t rho2, int k) {
    if (k < 0) return tupk(rho2);
    int lo = 0, hi = k;
    while (lo < hi) { int mid = (lo + hi) / 2; if (nk[mid] <= rho2) hi = mid; else lo = mid + 1; }
    return lo;
}
/* deep part: j >= jT, (c0, c1, c2) = Taylor data valid for rho (Q(rho + D') = c0 + c1 D' + c2 D'^2 mod 2^e, 2^j | D') */
static void dfs2(uint64_t rho, int j, u128 c0, u128 c1, u128 c2, int k) {
    nodes++;
    if (rho >= N) return;
    int leaf = (j >= 64) || (((u128)1 << j) >= (u128)N);
#ifdef CHECKT
    if ((fval(rho) & Dm) != (c0 & Dm)) { fprintf(stderr, "CHECKT MISMATCH rho=%llu j=%d\n", (unsigned long long)rho, j); exit(9); }
    nchk++;
#endif
    if (k >= 0 && j <= e && (k + 1) < j) {
        evals++;
        u128 mask = ((u128)1 << j) - 1, t = (u128)1 << k;
        u128 x = c0 & mask;
        if (x > t && x < mask + 1 - t) return;
    }
    if (leaf) {
        if (k >= 0) {
            u128 x = c0 & Dm, D = Dm + 1, dl;
            dl = (x == 0) ? D : (x < D - x ? x : D - x);
            if (dl > ((u128)1 << k)) return;
        }
        printf("C %llu\n", (unsigned long long)rho);
        ncand++;
        return;
    }
    dfs2(rho, j + 1, c0, c1, c2, k);
    if (j < 64) {
        uint64_t r2 = rho + ((uint64_t)1 << j);
        u128 c1s = c1 << j, c2s = c2 << j;                      /* j < 64: c2 2^(2j) = (c2 2^j) 2^j */
        dfs2(r2, j + 1, c0 + c1s + (c2s << j), c1 + 2 * c2s, c2, tupk_from(r2, k));
    }
}
static void dfs(uint64_t rho, int j, u128 fv, int hv) {   /* as k4t.c, for j < jT */
    if (j >= jT) {
        u128 c0, c1, c2;
        taylor(rho, &c0, &c1, &c2);
        dfs2(rho, j, c0, c1, c2, tupk(rho));
        return;
    }
    nodes++;
    if (rho >= N) return;
    int k = tupk(rho);
    int leaf = (j >= 64) || (((u128)1 << j) >= (u128)N);
    if (k >= 0 && j <= e && (k + 1) < j) {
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
    dfs(rho, j + 1, fv, hv);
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
    for (int k = 1; k <= K; k++) if (nk[k] > nk[k - 1]) return 5;
    for (int i = 0; i + 1 <= h; i++) P1[i] = (u128)(i + 1) * P[i + 1];
    for (int i = 0; i + 2 <= h; i++) P2[i] = (u128)((i + 2) * (i + 1) / 2) * P[i + 2];
    Dm = ((u128)1 << e) - 1;
    jT = (e + 2) / 3;                                   /* least j with 3j >= e */
    if (getenv("K4T2_JT")) jT = atoi(getenv("K4T2_JT"));  /* testing only: must satisfy 3 jT >= e to be exact */
    dfs(pi_, pb, 0, 0);
    printf("TSUM part=%llu/2^%d e=%d h=%d N=%llu nodes=%llu evals=%llu candidates=%llu\n", (unsigned long long)pi_, pb, e, h, (unsigned long long)N,
           (unsigned long long)nodes, (unsigned long long)evals, (unsigned long long)ncand);
    fprintf(stderr, "T2 jT=%d horner=%llu taylor=%llu", jT, (unsigned long long)nhorner, (unsigned long long)ntaylor);
#ifdef CHECKT
    fprintf(stderr, " checked=%llu", (unsigned long long)nchk);
#endif
    fprintf(stderr, "\n");
    return 0;
}
