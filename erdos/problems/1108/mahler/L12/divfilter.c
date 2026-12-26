/* Session 30 (claude-1): prefilter for generator searches on y^2 = F(X) (F monic integer, any degree <= 15).
   A divisor div(u, v) - d inf with u = w / c irreducible over Q (w = c X^d + ... integer, primitive) and v^2 = F mod u needs
   Norm_{Q(alpha)/Q} F(alpha) = Res(w, F) / c^deg F to be a nonzero rational square, i.e. c^deg F * Res(w, F) a nonzero square.
   This program enumerates w in a box and prints those whose value c^(deg F mod 2) * Res(w, F) is a quadratic residue (or 0 skipped)
   modulo NP small primes; survivors are checked EXACTLY afterwards (find_gen_t.py FG_CAND), so the filter only has to be fast.
   Usage: divfilter DEG CMIN CMAX B F0 F1 ... Fn   (F coefficients from the constant term up; prints "c w_{d-1} ... w_0" per survivor)
   Coefficients of w: leading c in [CMIN, CMAX], the others in [-B, B]. */
#include <stdio.h>
#include <stdlib.h>

#define NP 24
static const long PR[NP] = {101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227};

static long md(long a, long p) { a %= p; return a < 0 ? a + p : a; }
static long pw(long b, long e, long p) { long r = 1; b = md(b, p); while (e) { if (e & 1) r = r * b % p; b = b * b % p; e >>= 1; } return r; }
static long inv(long a, long p) { return pw(a, p - 2, p); }

/* resultant of A (deg da) and B (deg db) over F_p, coefficient arrays low->high (modified in place copies) */
static long res_p(const long *A0, int da, const long *B0, int db, long p) {
    long A[20], B[20], R[20];
    for (int i = 0; i <= da; i++) A[i] = md(A0[i], p);
    for (int i = 0; i <= db; i++) B[i] = md(B0[i], p);
    while (da >= 0 && A[da] == 0) da--;
    while (db >= 0 && B[db] == 0) db--;
    if (da < 0 || db < 0) return 0;
    long acc = 1;
    for (;;) {
        if (db == 0) return acc * pw(B[0], da, p) % p;
        /* R = A mod B */
        for (int i = 0; i <= da; i++) R[i] = A[i];
        int dr = da;
        long ib = inv(B[db], p);
        while (dr >= db) {
            long q = R[dr] * ib % p;
            if (q) for (int i = 0; i <= db; i++) R[dr - db + i] = md(R[dr - db + i] - q * B[i], p);
            dr--;
            while (dr >= 0 && R[dr] == 0) dr--;
            if (dr < db) break;
        }
        while (dr >= 0 && R[dr] == 0) dr--;
        if (dr < 0) return 0;
        /* Res(A,B) = (-1)^(da db) lc(B)^(da - dr) Res(B, R) */
        if ((da & 1) && (db & 1)) acc = (p - acc) % p;
        acc = acc * pw(B[db], da - dr, p) % p;
        for (int i = 0; i <= db; i++) A[i] = B[i];
        da = db;
        for (int i = 0; i <= dr; i++) B[i] = R[i];
        db = dr;
    }
}

static long gcdl(long a, long b) { a = labs(a); b = labs(b); while (b) { long t = a % b; a = b; b = t; } return a; }

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: divfilter DEG CMIN CMAX B F0 F1 ... Fn\n"); return 1; }
    int d = atoi(argv[1]); long cmin = atol(argv[2]), cmax = atol(argv[3]), B = atol(argv[4]);
    int nf = argc - 5 - 1; long F[20];
    for (int i = 0; i <= nf; i++) F[i] = atol(argv[5 + i]);
    long qr[NP][230];
    for (int j = 0; j < NP; j++) { long p = PR[j]; for (long x = 0; x < p; x++) qr[j][x] = -1; for (long x = 1; x < p; x++) qr[j][x * x % p] = 1; qr[j][0] = 0; }
    long w[8], cnt = 0, surv = 0;
    long span = 2 * B + 1, tot = 1;
    for (int i = 0; i < d; i++) tot *= span;
    for (long c = cmin; c <= cmax; c++) {
        for (long idx = 0; idx < tot; idx++) {
            long t = idx, g = c;
            for (int i = 0; i < d; i++) { w[i] = t % span - B; t /= span; g = gcdl(g, w[i]); }
            w[d] = c;
            if (g != 1) continue;
            if (w[0] == 0) continue; /* X | w: reducible */
            cnt++;
            int ok = 1, nz = 0;
            for (int j = 0; j < NP && ok; j++) {
                long p = PR[j];
                long r = res_p(w, d, F, nf, p);
                if (nf & 1) r = r * md(c, p) % p;
                if (qr[j][r] < 0) ok = 0;
                if (r == 0 && ++nz >= 2) ok = 0; /* Res(w, F) = 0 (common factor) with near certainty */
            }
            if (ok) {
                surv++;
                printf("%ld", c);
                for (int i = d - 1; i >= 0; i--) printf(" %ld", w[i]);
                printf("\n");
            }
        }
    }
    fprintf(stderr, "divfilter: deg %d, c in [%ld,%ld], B = %ld: %ld primitive candidates, %ld survivors\n", d, cmin, cmax, B, cnt, surv);
    return 0;
}
