/* Erdős #677, general form: list ALL solutions of
 *     M(n,k) = M(m,l),   M(n,k) := lcm(n+1,...,n+k),   m >= n+k,  k,l >= 2,
 * whose common value is <= B.  (k=1 or l=1 cannot occur: M(n,1)=n+1 < M(m,l) for m>=n+1.)
 *
 * Method (exact unsigned 128-bit integer arithmetic throughout; B <= 1e33 keeps 6B+1 < 2^127):
 *   Enumerate every pair (n,k) with k >= 3 and M(n,k) <= B.  For k >= 3 the loop over n stops once
 *   the rigorous lower bound P(n,k)/(k-1)! > B, where P(n,k) = (n+1)...(n+k).  The bound holds because
 *   P(n,k)/M(n,k) = prod_p p^{sum_j (c_j-1)^+} (c_j = #multiples of p^j in the window) divides (k-1)!.
 *   For each such value V, find every m with M(m,l) = V for l = 2, 3, 4 by exact inversion:
 *     l=2: V = x(x+1)            <=> 4V+1 = s^2,                        m = x-1
 *     l=3: M(m,3) = P/g, g in {1,2}: y^3 - y = gV with y = m+2          (P(m,3) = y^3 - y)
 *     l=4: M(m,4) = P/g, g in {2,6}: P(m,4)+1 = u^2, u = m^2+5m+5         (P(m,4) = u^2 - 1)
 *   each candidate m is confirmed by recomputing M(m,l) directly.
 *   Pairs with both k,l >= 5 are found by sorting all stored (V,n,k), k >= 5, and scanning equal V.
 *   Every unordered pair {(n,k),(m,l)} has min(k,l) in {2,3,4} (found by inversion from the other
 *   side, whose length is >= 3) or both >= 5 (found by the sort).  k=2 vs l=2 is impossible.
 * Output: one line per solution "SOL a ka b kb V" with b >= a+ka (duplicates possible; sort -u).
 * Usage: lcmcoll B_exponent_or_value   e.g. lcmcoll 1e24
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

typedef unsigned __int128 u128;
static u128 B;

static void put128(FILE *f, u128 x) {
    char buf[64]; int i = 63; buf[i] = 0;
    if (x == 0) { fputs("0", f); return; }
    while (x) { buf[--i] = '0' + (int)(x % 10); x /= 10; }
    fputs(buf + i, f);
}
static u128 gcd128(u128 a, u128 b) { while (b) { u128 t = a % b; a = b; b = t; } return a; }

/* M(n,k) exactly, or 0 if it exceeds B (lcm of a prefix divides lcm of the whole window). */
static u128 M(uint64_t n, int k) {
    u128 L = 1;
    for (int i = 1; i <= k; i++) {
        u128 x = (u128)(n + i);
        u128 g = gcd128(L, x);
        u128 q = L / g;
        if (q > B / x) return 0;
        L = q * x;
    }
    return L;
}
/* floor sqrt for u128 */
static u128 isqrt128(u128 v) {
    if (v == 0) return 0;
    u128 r = (u128)sqrt((double)v);
    while (r * r > v) r--;
    while ((r + 1) * (r + 1) <= v) r++;
    return r;
}
static u128 icbrt128(u128 v) {
    u128 r = (u128)cbrt((double)v);
    while (r > 0 && r * r * r > v) r--;
    while ((r + 1) * (r + 1) * (r + 1) <= v) r++;
    return r;
}

static unsigned long long nsol = 0;
static void report(uint64_t a, int ka, uint64_t b, int kb, u128 V) {
    /* canonical: second block starts at or after the end of the first */
    if (b >= a + (uint64_t)ka) { printf("SOL %llu %d %llu %d ", (unsigned long long)a, ka, (unsigned long long)b, kb); put128(stdout, V); printf("\n"); fflush(stdout); nsol++; }
    else if (a >= b + (uint64_t)kb) { printf("SOL %llu %d %llu %d ", (unsigned long long)b, kb, (unsigned long long)a, ka); put128(stdout, V); printf("\n"); fflush(stdout); nsol++; }
    /* overlapping pairs are not solutions of the problem; ignore */
}

/* test value V = M(n,k) against l = 2,3,4 */
static void test_small_l(uint64_t n, int k, u128 V) {
    /* l = 2 */
    {
        u128 t = 4 * V + 1, s = isqrt128(t);
        if (s * s == t) {
            u128 x = (s - 1) / 2;           /* V = x(x+1) */
            if (x >= 1) { uint64_t m = (uint64_t)(x - 1); if (!(m == n && k == 2) && M(m, 2) == V) report(n, k, m, 2, V); }
        }
    }
    /* l = 3 */
    for (int g = 1; g <= 2; g++) {
        u128 T = V * (u128)g;
        u128 y = icbrt128(T);
        for (int d = 0; d <= 1; d++) {
            u128 yy = y + d;
            if (yy >= 2 && yy * yy * yy - yy == T) {
                uint64_t m = (uint64_t)(yy - 2);
                if (!(m == n && k == 3) && M(m, 3) == V) report(n, k, m, 3, V);
            }
        }
    }
    /* l = 4 */
    {
        static const int gs[2] = {2, 6};
        for (int gi = 0; gi < 2; gi++) {
            u128 T = V * (u128)gs[gi] + 1, u = isqrt128(T);
            if (u * u != T) continue;
            u128 D = 4 * u + 5, s = isqrt128(D);           /* m^2+5m+5 = u  <=>  (2m+5)^2 = 4u+5 */
            if (s * s != D || s < 5 || ((s - 5) & 1)) continue;
            uint64_t m = (uint64_t)((s - 5) / 2);
            if (!(m == n && k == 4) && M(m, 4) == V) report(n, k, m, 4, V);
        }
    }
}

typedef struct { u128 v; uint64_t n; int k; } Ent;
static int cmpent(const void *a, const void *b) {
    const Ent *x = a, *y = b;
    if (x->v < y->v) return -1;
    if (x->v > y->v) return 1;
    if (x->k != y->k) return x->k - y->k;
    return (x->n > y->n) - (x->n < y->n);
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s B\n", argv[0]); return 2; }
    double Bd = strtod(argv[1], NULL);
    if (!(Bd >= 10 && Bd <= 1e33)) { fprintf(stderr, "B out of range [10,1e33]\n"); return 2; }
    B = 0;
    if (strncmp(argv[1], "1e", 2) == 0) { int e = atoi(argv[1] + 2); B = 1; for (int i = 0; i < e; i++) B *= 10; }
    else { for (const char *p = argv[1]; *p; p++) { if (*p < '0' || *p > '9') { fprintf(stderr, "use an integer or 1eNN\n"); return 2; } B = B * 10 + (*p - '0'); } }
    fprintf(stderr, "B = "); put128(stderr, B); fprintf(stderr, "\n");

    /* ---- k = 3: closed form M(n,3) = P/2 (n odd) or P (n even) ---- */
    unsigned long long cnt3 = 0;
    for (uint64_t n = 0;; n++) {
        u128 P = (u128)(n + 1) * (n + 2) * (n + 3);
        if (P / 2 > B) break;
        u128 V = (n & 1) ? P / 2 : P;
        if (V > B) continue;
        cnt3++;
        test_small_l(n, 3, V);
        if ((n & ((1ULL << 30) - 1)) == 0 && n) { fprintf(stderr, "k=3 progress n=%llu\n", (unsigned long long)n); fflush(stdout); }
    }
    fprintf(stderr, "k=3: %llu values <= B\n", cnt3);

    /* ---- k = 4 (inversion only) and k >= 5 (inversion + stored for sort) ---- */
    size_t cap = 1 << 20, ne = 0; Ent *E = malloc(cap * sizeof(Ent));
    u128 Lk = 12;   /* lcm(1..k); lcm(1..k) divides M(n,k) for every n, so stop once it exceeds B */
    for (int k = 4;; k++) {
        { u128 g = gcd128(Lk, (u128)k), q = Lk / g; if (q > B / k) break; Lk = q * k; }
        double lf = lgamma((double)k);   /* log (k-1)! */
        double lB = log(Bd);
        unsigned long long cntk = 0;
        for (uint64_t n = 0;; n++) {
            /* rigorous stop: P(n,k)/(k-1)! > B  (margin 1e-6 >> double rounding error) */
            double lp = 0; for (int i = 1; i <= k; i++) lp += log((double)(n + i));
            if (lp - lf > lB + 1e-6) break;
            u128 V = M(n, k);
            if (V == 0) continue;
            cntk++;
            test_small_l(n, k, V);
            if (k >= 5) {
                if (ne == cap) { cap *= 2; E = realloc(E, cap * sizeof(Ent)); if (!E) { fprintf(stderr, "oom\n"); return 1; } }
                E[ne].v = V; E[ne].n = n; E[ne].k = k; ne++;
            }
        }
        fprintf(stderr, "k=%d: %llu values <= B\n", k, cntk);
    }
    qsort(E, ne, sizeof(Ent), cmpent);
    for (size_t i = 0; i < ne;) {
        size_t j = i; while (j < ne && E[j].v == E[i].v) j++;
        for (size_t a = i; a < j; a++) for (size_t b = a + 1; b < j; b++) report(E[a].n, E[a].k, E[b].n, E[b].k, E[a].v);
        i = j;
    }
    fprintf(stderr, "stored k>=5 entries: %zu; solution lines: %llu\n", ne, nsol);
    printf("DONE B=%s\n", argv[1]);
    return 0;
}
