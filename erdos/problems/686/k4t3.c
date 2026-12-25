/* k4t3.c (claude-1, 2026-12-25 session 17): k4t2.c with a general (non power-of-two) window t per class.
 * Tree, Taylor update and output format as in k4t2.c (see there and k4t.c). The only change: the driver passes K+1
 * pairs (tv[i], nk[i]) with tv strictly increasing and nk non-increasing, where nk[i] = least n such that the
 * driver's bound T(n) <= tv[i] holds for every n' >= n (monotone predicate). tupk(rho) = least i with nk[i] <= rho;
 * t = tv[i] is then a rigorous upper bound of T(n) for all n >= rho, i.e. of dl(n) for every solution n >= rho.
 * Prune a class rho at level j <= e when 2t+1 < 2^j and (Q(rho) mod 2^j) lies in (t, 2^j - t); leaf: dl > t.
 * k4t.py --fine generates tv on a quarter-octave grid and uses the bound dl <= Ra(s)/(2 Pb(s) - D) (see k4t.py).
 * stdin: e h N K b i / P_0..P_h (lo hi) / nk[0..K] / tv[0..K] (lo hi each).
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
typedef unsigned __int128 u128;

static int e, h, K, pb, jT;
static uint64_t pi_;
static uint64_t N;
static u128 P[200], P1[200], P2[200];   /* P, P' and P''/2 coefficients (mod 2^128) */
static uint64_t nk[1100];
static u128 tv[1100];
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
/* Same value as tupk(rho2), faster: for rho2 with bit length b (2^b <= rho2 < 2^(b+1)) the answer lies in
 * [LOB[b], HIB[b]] = [tupk(2^(b+1) - 1), tupk(2^b)] because tupk is non-increasing in rho (HIB = K if tupk(2^b) = -1).
 * The search below is the same "least k with nk[k] <= rho2" restricted to that bracket (k is unused; kept for the
 * call signature). */
static int LOB[64], HIB[64];
static inline int tupk_from(uint64_t rho2, int k) {
    (void)k;
    if (K < 0 || nk[K] > rho2) return -1;
    if (rho2 == 0) return tupk(0);
    int b = 63 - __builtin_clzll(rho2);
    int lo = LOB[b], hi = HIB[b];
    while (lo < hi) { int mid = (lo + hi) / 2; if (nk[mid] <= rho2) hi = mid; else lo = mid + 1; }
    return lo;
}
static void init_brackets(void) {
    for (int b = 0; b < 64; b++) {
        uint64_t a = (uint64_t)1 << b, z = (b == 63) ? ~(uint64_t)0 : (((uint64_t)1 << (b + 1)) - 1);
        int ta = tupk(a), tz = tupk(z);
        HIB[b] = (ta < 0) ? K : ta;
        LOB[b] = (tz < 0) ? 0 : tz;                     /* tz = -1 means every rho in the octave gives -1 (caught above) */
    }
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
    if (k >= 0 && j <= e && j >= 1 && tv[k] < ((u128)1 << (j - 1))) {   /* 2t+1 < 2^j */
        evals++;
        u128 mask = ((u128)1 << j) - 1, t = tv[k];
        u128 x = c0 & mask;
        if (x > t && x < mask + 1 - t) return;
    }
    if (leaf) {
        if (k >= 0) {
            u128 x = c0 & Dm, D = Dm + 1, dl;
            dl = (x == 0) ? D : (x < D - x ? x : D - x);
            if (dl > tv[k]) return;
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
        dfs2(rho, j, c0, c1, c2, tupk_from(rho, -1));
        return;
    }
    nodes++;
    if (rho >= N) return;
    int k = tupk_from(rho, -1);
    int leaf = (j >= 64) || (((u128)1 << j) >= (u128)N);
    if (k >= 0 && j <= e && j >= 1 && tv[k] < ((u128)1 << (j - 1))) {   /* 2t+1 < 2^j */
        evals++;
        u128 mask = ((u128)1 << j) - 1, t = tv[k];
        if (!hv) { fv = fval(rho); hv = 1; }
        u128 x = fv & mask;
        if (x > t && x < mask + 1 - t) return;
    }
    if (leaf) {
        if (k >= 0) {
            if (!hv) { fv = fval(rho); hv = 1; }
            u128 x = fv & Dm, D = Dm + 1, dl;
            dl = (x == 0) ? D : (x < D - x ? x : D - x);
            if (dl > tv[k]) return;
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
    if (e < 0 || e > 127 || h < 1 || h >= 199 || K >= 1099) return 2;
    for (int i = 0; i <= h; i++) {
        unsigned long long lo, hi;
        if (scanf("%llu %llu", &lo, &hi) != 2) return 3;
        P[i] = ((u128)hi << 64) | lo;
    }
    for (int k = 0; k <= K; k++) { unsigned long long v; if (scanf("%llu", &v) != 1) return 4; nk[k] = v; }
    for (int k = 1; k <= K; k++) if (nk[k] > nk[k - 1]) return 5;
    for (int k = 0; k <= K; k++) {
        unsigned long long lo, hi;
        if (scanf("%llu %llu", &lo, &hi) != 2) return 7;
        tv[k] = ((u128)hi << 64) | lo;
        if (k > 0 && tv[k] <= tv[k - 1]) return 8;           /* strictly increasing */
    }
    for (int i = 0; i + 1 <= h; i++) P1[i] = (u128)(i + 1) * P[i + 1];
    for (int i = 0; i + 2 <= h; i++) P2[i] = (u128)((i + 2) * (i + 1) / 2) * P[i + 2];
    Dm = ((u128)1 << e) - 1;
    init_brackets();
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
