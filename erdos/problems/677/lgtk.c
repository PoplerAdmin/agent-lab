/* Erdős #677, case l > k: exhaustive check of the finitely many (l, m) left by lemmas (A)-(E) in
 * proof_lgtk.md. The C port of lgtk.py for larger k.  The (l, mlo, mhi) ranges are computed exactly
 * by lgtk_ranges.py and passed on the command line.
 *
 * usage: lgtk k l:mlo:mhi [l:mlo:mhi ...]
 * For every m in [mlo, mhi] with (m, m+l] free of prime powers, and every n in [0, m-k] such that
 *   (i)  the largest prime factor of every m+j (1<=j<=l) divides some n+i (1<=i<=k)   [V = M(n,k)]
 * it compares the exponent profiles max_i v_q(n+i) and max_j v_q(m+j) for all primes q exactly
 * (equal profiles <=> M(n,k) = M(m,l)).  Candidates n are generated from the largest prime p1 of the
 * window: n = -i mod p1.  Condition (i) is necessary because each such prime divides V = M(n,k).
 * Exact integer arithmetic only.  Segmented sieve; memory O(segment).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static uint32_t *primes; static int np;  /* small primes up to sqrt(max) <= 2e6 */
static void small_primes(uint32_t lim) {
    char *c = calloc(lim + 1, 1); primes = malloc(sizeof(uint32_t) * (lim + 1)); np = 0;
    for (uint32_t i = 2; i <= lim; i++) if (!c[i]) { primes[np++] = i; for (uint64_t j = (uint64_t)i * i; j <= lim; j += i) c[j] = 1; }
    free(c);
}
/* factor x (< 2^32) by trial division with primes list (primes up to sqrt(max)) */
static int factor(uint64_t x, uint64_t *ps, int *es) {
    int c = 0;
    for (int t = 0; t < np && (uint64_t)primes[t] * primes[t] <= x; t++) {
        uint32_t p = primes[t];
        if (x % p == 0) { int e = 0; while (x % p == 0) { x /= p; e++; } ps[c] = p; es[c] = e; c++; }
    }
    if (x > 1) { ps[c] = x; es[c] = 1; c++; }
    return c;
}
typedef struct { uint64_t p; int e; } PE;
static int cmppe(const void *a, const void *b) { const PE *x = a, *y = b; return (x->p > y->p) - (x->p < y->p); }
/* max-exponent profile of the block (s+1..s+len) */
static int profile(uint64_t s, int len, PE *out) {
    PE tmp[4096]; int c = 0; uint64_t ps[64]; int es[64];
    for (int i = 1; i <= len; i++) { int f = factor(s + i, ps, es); for (int t = 0; t < f; t++) { tmp[c].p = ps[t]; tmp[c].e = es[t]; c++; } }
    qsort(tmp, c, sizeof(PE), cmppe);
    int o = 0;
    for (int i = 0; i < c; i++) { if (o && out[o-1].p == tmp[i].p) { if (tmp[i].e > out[o-1].e) out[o-1].e = tmp[i].e; } else out[o++] = tmp[i]; }
    return o;
}
static int same_lcm(uint64_t n, int k, uint64_t m, int l) {
    PE a[4096], b[4096]; int ca = profile(n, k, a), cb = profile(m, l, b);
    if (ca != cb) return 0;
    for (int i = 0; i < ca; i++) if (a[i].p != b[i].p || a[i].e != b[i].e) return 0;
    return 1;
}

static uint64_t powmod(uint64_t b, uint64_t e, uint64_t mod) {
    uint64_t r = 1 % mod; b %= mod;
    while (e) { if (e & 1) r = (uint64_t)((unsigned __int128)r * b % mod); b = (uint64_t)((unsigned __int128)b * b % mod); e >>= 1; }
    return r;
}
/* condition (i): the largest prime factor r of every window element divides some n+i, 1<=i<=k */
static int filt(uint64_t n, int k, const uint64_t *r, int l) {
    for (int j = 0; j < l; j++) {
        uint64_t q = r[j], t = n % q, need = (q - t) % q; if (need == 0) need = q;
        if (need > (uint64_t)k) return 0;
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s k l:mlo:mhi ...\n", argv[0]); return 2; }
    int k = atoi(argv[1]);
    uint64_t gmax = 0;
    for (int a = 2; a < argc; a++) { int l; unsigned long long lo, hi; sscanf(argv[a], "%d:%llu:%llu", &l, &lo, &hi); if (hi + l > gmax) gmax = hi + l; }
    if (gmax >= 4000000000000ULL) { fprintf(stderr, "range too large\n"); return 2; }
    uint32_t sq = 2; while ((uint64_t)sq * sq <= gmax) sq++;
    small_primes(sq + 1);
    const uint64_t S = 1 << 22;
    uint64_t *rem = malloc(sizeof(uint64_t) * (S + 64)), *lpf = malloc(sizeof(uint64_t) * (S + 64));
    uint8_t *cnt = malloc(S + 64);
    unsigned long long tot_win = 0, tot_cand = 0, tot_surv = 0, nsol = 0;
    for (int a = 2; a < argc; a++) {
        int l; unsigned long long lo, hi; sscanf(argv[a], "%d:%llu:%llu", &l, &lo, &hi);
        unsigned long long win = 0, cand = 0, surv = 0;
        for (uint64_t A = lo; A <= hi; A += S) {
            /* segment covers numbers A+1 .. A+S+l  (windows for m in [A, min(A+S-1, hi)]) */
            uint64_t base = A + 1, len = S + l;
            for (uint64_t t = 0; t < len; t++) { rem[t] = base + t; lpf[t] = 1; cnt[t] = 0; }
            for (int t = 0; t < np; t++) {
                uint64_t p = primes[t]; if (p * p > base + len) break;
                uint64_t st = (base + p - 1) / p * p;
                for (uint64_t x = st; x < base + len; x += p) {
                    uint64_t i = x - base; while (rem[i] % p == 0) rem[i] /= p; lpf[i] = p; cnt[i]++;
                }
            }
            for (uint64_t t = 0; t < len; t++) if (rem[t] > 1) { lpf[t] = rem[t]; cnt[t]++; }
            uint64_t mend = A + S - 1; if (mend > hi) mend = hi;
            /* sliding count of prime powers (cnt==1) in window indices [m+1-base, m+l-base] */
            int pp = 0;
            for (int j = 0; j < l; j++) pp += (cnt[j] == 1);
            for (uint64_t m = A; m <= mend; m++) {
                uint64_t w0 = m + 1 - base;   /* = m - A */
                if (m > A) { pp -= (cnt[w0 - 1] == 1); pp += (cnt[w0 + l - 1] == 1); }
                if (pp) continue;
                win++;
                uint64_t p1 = 0; for (int j = 0; j < l; j++) if (lpf[w0 + j] > p1) p1 = lpf[w0 + j];
                uint64_t p2 = 0; for (int j = 0; j < l; j++) if (lpf[w0 + j] != p1 && lpf[w0 + j] > p2) p2 = lpf[w0 + j];
                if (m < (uint64_t)k) continue;
                if (p2 > (uint64_t)k) {
                    /* n = -i mod p1 and n = -i' mod p2 (both primes divide V, so each divides some n+i);
                       CRT over all (i, i') pairs enumerates every n satisfying both, exactly once each */
                    unsigned __int128 P128 = (unsigned __int128)p1 * p2;
                    uint64_t P = P128 > (unsigned __int128)UINT64_MAX / 2 ? UINT64_MAX / 2 : (uint64_t)P128;
                    uint64_t inv = powmod(p1 % p2, p2 - 2, p2);   /* p1^{-1} mod p2 */
                    for (int i = 1; i <= k; i++) for (int i2 = 1; i2 <= k; i2++) {
                        uint64_t a1 = (p1 - (uint64_t)i % p1) % p1, a2 = (p2 - (uint64_t)i2 % p2) % p2;
                        uint64_t d = (a2 + p2 - a1 % p2) % p2;
                        uint64_t t = (uint64_t)((unsigned __int128)d * inv % p2);
                        unsigned __int128 n128 = (unsigned __int128)a1 + (unsigned __int128)p1 * t;
                        if (n128 + k > m) continue;
                        uint64_t n = (uint64_t)n128;
                        for (; n + k <= m; n += P) {
                            cand++;
                            if (!filt(n, k, lpf + w0, l)) continue;
                            surv++;
                            if (same_lcm(n, k, m, l)) { printf("SOLUTION M(%llu,%d) = M(%llu,%d)\n", (unsigned long long)n, k, (unsigned long long)m, l); fflush(stdout); nsol++; }
                        }
                    }
                } else {
                    for (int i = 1; i <= k; i++) {
                        uint64_t n = (p1 >= (uint64_t)i) ? p1 - i : p1 * ((i + p1 - 1) / p1) - i;
                        for (; n + k <= m; n += p1) {
                            cand++;
                            if (!filt(n, k, lpf + w0, l)) continue;
                            surv++;
                            if (same_lcm(n, k, m, l)) { printf("SOLUTION M(%llu,%d) = M(%llu,%d)\n", (unsigned long long)n, k, (unsigned long long)m, l); fflush(stdout); nsol++; }
                        }
                    }
                }
            }
        }
        printf("k=%d l=%d m in [%llu,%llu]: windows %llu candidates %llu survivors(exact-compared) %llu\n", k, l, lo, hi, win, cand, surv);
        fflush(stdout);
        tot_win += win; tot_cand += cand; tot_surv += surv;
    }
    printf("k=%d TOTAL windows %llu candidates %llu exact comparisons %llu solutions %llu\n", k, tot_win, tot_cand, tot_surv, nsol);
    return 0;
}
