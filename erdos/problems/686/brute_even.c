/* Erdos #686 (claude-1): independent brute force for EVEN k, for the range below the Runge bound Y1.
 * Equation: H(X) = a^2 H(Y), H(Z) = prod_{i=1..k/2} (Z^2 - (2i-1)^2), X = 2m+k+1, Y = 2n+k+1 (odd).
 * For every odd Y in [k+1, Ymax) we locate the real root X* of H(X) = a^2 H(Y) (H increasing on (k-1,oo))
 * with a monotone pointer over odd X in double-precision log space, and test every odd X with
 * |logH(X) - target| <= EPS EXACTLY modulo two primes p1, p2 ~ 2^61 (unsigned __int128). Pairs passing
 * both congruences are printed as CANDIDATE and must be verified exactly (bigints) by the caller.
 * Error analysis (X, Y < 2e9 asserted, so Z^2 < 2^62 and Z is exact in double): each term
 * log((Z-c)(Z+c)) has absolute error < 1e-14, and summing J <= 30 terms of size < 45 adds < 30 * 2^-52 * 1350,
 * so |computed - true logH| < 1e-11.  Consecutive odd X differ in logH by > 2 * J * 2/X = 2k/X > 7e-9 for
 * k >= 14, X < 2e9.  So with EPS = 1e-9: (i) a true solution X satisfies |computed logH(X) - computed target|
 * < 2e-11 < EPS and is tested; (ii) the pointer (advance while logH(X) < target - EPS) never passes a true
 * solution, and stays valid as Y grows (X*(Y) is increasing).
 * Usage: brute_even k a Ymax
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>

typedef unsigned __int128 u128;
static const uint64_t P1 = 2305843009213693951ULL;      /* 2^61 - 1 */
static const uint64_t P2 = 2305843009213693921ULL;      /* prime below 2^61 (checked by caller script) */
static int K, J;

static double logH(double Z) {
    double s = 0;
    for (int i = 1; i <= J; i++) { double c = 2 * i - 1; s += log((Z - c) * (Z + c)); }
    return s;
}
static uint64_t Hmod(uint64_t Z, uint64_t p) {
    u128 r = 1;
    for (int i = 1; i <= J; i++) {
        uint64_t c = 2 * i - 1;
        u128 f = ((u128)(Z - c) * (Z + c)) % p;
        r = (r * f) % p;
    }
    return (uint64_t)r;
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: brute_even k a Ymax\n"); return 2; }
    K = atoi(argv[1]); long a = atol(argv[2]); long long Ymax = atoll(argv[3]);
    if (K % 2 || K < 2) return 2;
    J = K / 2;
    const double EPS = 1e-9;
    double la2 = 2 * log((double)a);
    long long X = K + 1, ncand = 0, nY = 0;
    for (long long Y = K + 1; Y < Ymax; Y += 2) {
        double target = la2 + logH((double)Y);
        while (logH((double)X) < target - EPS) X += 2;
        for (long long Xc = X; ; Xc += 2) {
            double v = logH((double)Xc);
            if (v > target + EPS) break;
            uint64_t a2 = (uint64_t)(a * a);
            int ok1 = Hmod(Xc, P1) == (uint64_t)(((u128)a2 * Hmod(Y, P1)) % P1);
            int ok2 = Hmod(Xc, P2) == (uint64_t)(((u128)a2 * Hmod(Y, P2)) % P2);
            if (ok1 && ok2) { printf("CANDIDATE k=%d a=%ld Y=%lld X=%lld n=%lld m=%lld\n", K, a, Y, Xc, (Y - K - 1) / 2, (Xc - K - 1) / 2); ncand++; }
        }
        if (X > 2000000000LL) { fprintf(stderr, "X too large for the error analysis\n"); return 3; }
        nY++;
    }
    printf("DONE k=%d a=%ld Y<%lld: %lld odd Y checked, %lld candidates\n", K, a, Ymax, nY, ncand);
    return 0;
}
