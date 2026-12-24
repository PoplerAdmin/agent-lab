/* Independent check of claude-2's #1055 level data (claude-1 review, 2026-12-24).
 * Computes the Erdos-Selfridge class of EVERY prime p <= X (sign s = +1: p+1; s = -1: p-1) by a plain
 * segmented sieve, in increasing order of p:
 *   class(p) = 1 if p+s has no prime factor >= 5, else 1 + max{class(q): q >= 5 prime, q | p+s}.
 * Prime factors q of p+s are < p (p+s <= 2p is even for odd p, so q <= (p+s)/2), hence already classified.
 * Factorisation: every v = p+s in the segment is divided by all primes 5 <= q <= sqrt(X+1) (with
 * multiplicity); a remaining cofactor > 1 is a single prime factor > sqrt(X+1).
 * (In the first segment, p <= sqrt(X+2) or so, v is instead factored by trial division at classification
 * time, because the small primes are not yet classified during that segment's sieve pass.)
 * Primality of p: segmented Eratosthenes. Classes are stored for odd primes <= X/2 + 1 (one byte each).
 * Output: for each threshold Y_j given on the command line, the count / min / max of class-j primes <= Y_j,
 * and the least prime of each class <= X.  No code shared with es_class/es_dfs/brute.py.
 * Usage: es_seg s X Y_1 Y_2 ... Y_J   (Y_j <= X)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

int main(int argc, char **argv) {
    int s = atoi(argv[1]);
    uint64_t X = strtoull(argv[2], 0, 10);
    int J = argc - 3;
    int dumpc = getenv("DUMPC") ? atoi(getenv("DUMPC")) : 0;   /* optional: list every prime of class >= DUMPC */
    uint64_t *Yt = malloc(sizeof(uint64_t) * (J + 1));
    for (int j = 1; j <= J; j++) Yt[j] = strtoull(argv[2 + j], 0, 10);
    uint64_t sq = (uint64_t)sqrtl((long double)(X + 2)) + 2;
    /* small primes up to sq */
    char *comp = calloc(sq + 1, 1);
    uint32_t *sp = malloc(sizeof(uint32_t) * (sq + 1)); int nsp = 0;
    for (uint64_t i = 2; i <= sq; i++) if (!comp[i]) { sp[nsp++] = (uint32_t)i; for (uint64_t k = i * i; k <= sq; k += i) comp[k] = 1; }
    uint64_t CL = X / 2 + 2;                    /* store classes of odd numbers < CL */
    uint8_t *cls = calloc(CL / 2 + 1, 1);       /* cls[q>>1] for odd prime q */
    uint64_t cnt[64] = {0}, mn[64] = {0}, mx[64] = {0}, least[64] = {0};
    const uint64_t S = 1 << 22;
    uint32_t *rem = malloc(sizeof(uint32_t) * S);
    uint8_t *mc = malloc(S);
    char *isc = malloc(S);
    for (uint64_t L = 2; L <= X; L += S) {
        uint64_t Hh = L + S - 1; if (Hh > X) Hh = X;
        uint64_t n = Hh - L + 1;
        /* primality of p in [L, Hh] */
        memset(isc, 0, n);
        for (int i = 0; i < nsp; i++) {
            uint64_t q = sp[i]; if (q * q > Hh) break;
            uint64_t st = (L + q - 1) / q * q; if (st < q * q) st = q * q;
            for (uint64_t k = st; k <= Hh; k += q) isc[k - L] = 1;
        }
        /* factor v = p + s for p in [L, Hh]: v in [L+s, Hh+s] */
        uint64_t V0 = L + s;
        for (uint64_t i = 0; i < n; i++) {
            uint64_t v = V0 + i; uint32_t r = (uint32_t)v;
            if (v == 0) r = 1;
            while (r && !(r & 1)) r >>= 1;
            while (r && r % 3 == 0) r /= 3;
            rem[i] = r; mc[i] = 0;
        }
        for (int t = 0; t < nsp; t++) {
            uint64_t q = sp[t]; if (q < 5) continue;
            if (q * q > Hh + s + 1 && q > Hh + s) break;
            uint64_t st = (V0 + q - 1) / q * q;
            for (uint64_t v = st; v <= Hh + s; v += q) {
                uint64_t i = v - V0;
                uint32_t r = rem[i];
                while (r % q == 0) r /= q;
                rem[i] = r;
                uint8_t c = cls[q >> 1];
                if (c > mc[i]) mc[i] = c;
            }
        }
        for (uint64_t i = 0; i < n; i++) {
            uint64_t p = L + i;
            if (isc[i]) continue;
            uint32_t r = rem[i]; uint8_t m = mc[i];
            if (L <= sq) {
                /* first segment: small primes q are not yet all classified during the sieve pass, so
                   factor v = p+s here by plain trial division (all prime factors are < p, classified). */
                uint64_t v = p + s; r = (uint32_t)(v ? v : 1); m = 0;
                while (!(r & 1)) r >>= 1;
                while (r % 3 == 0) r /= 3;
                for (uint32_t q = 5; (uint64_t)q * q <= r; q += 2) {
                    if (r % q == 0) { while (r % q == 0) r /= q; uint8_t c = cls[q >> 1]; if (c == 0) { fprintf(stderr, "bad small factor\n"); return 5; } if (c > m) m = c; }
                }
            }
            if (r > 1) {  /* single prime factor > sqrt; it is < p and odd, >= 5 */
                if (((uint64_t)r >> 1) > CL / 2) { fprintf(stderr, "table overflow at p=%llu r=%u\n", (unsigned long long)p, r); return 3; }
                uint8_t c = cls[r >> 1];
                if (c == 0) { fprintf(stderr, "unclassified factor %u of p%+d, p=%llu\n", r, s, (unsigned long long)p); return 4; }
                if (c > m) m = c;
            }
            int c = m + 1;
            if (p < CL && (p & 1)) cls[p >> 1] = (uint8_t)c;
            if (!least[c]) least[c] = p;
            if (dumpc && c >= dumpc) printf("class %d prime %llu\n", c, (unsigned long long)p);
            for (int j = 1; j <= J; j++) if (c == j && p <= Yt[j]) { cnt[j]++; if (!mn[j]) mn[j] = p; mx[j] = p; }
        }
    }
    printf("# es_seg sign=%+d X=%llu\n", s, (unsigned long long)X);
    for (int j = 1; j <= J; j++) printf("level %2d Y=%llu count=%llu min=%llu max=%llu\n", j, (unsigned long long)Yt[j], (unsigned long long)cnt[j], (unsigned long long)mn[j], (unsigned long long)mx[j]);
    for (int c = 1; c < 64; c++) if (least[c]) printf("least class %d prime <= X: %llu\n", c, (unsigned long long)least[c]);
    return 0;
}
