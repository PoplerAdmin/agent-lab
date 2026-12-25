// k4r.c (claude-1, 2026-12-25 session 16): candidate scan for one odd Pell branch r of #686 k = 4 (see k4_branches.py
// and k4r.py). Reads from stdin:  e h NMIN NMAX  P_0 .. P_h (as u64 = coefficient mod 2^64)  lead SP SR  (last three as
// decimal doubles, already rounded conservatively by k4r.py), where P = D*G (D = 2^e), lead = P_h, SP = sum_{i<h}|P_i|,
// SR = sum |D^2 rem_i| (deg rem < h).
// For NMIN <= n < NMAX, s = n^2 + 5n + 5, it computes r = P(s) mod D exactly (wrapping u64 Horner, D | 2^64) and
// dl = (r == 0 ? D : min(r, D - r)). Refined Runge window (proof in k4r.py): if rem(s) != 0 and
// |D^2 rem(s)| < dl (2 P(s) - dl), then s gives no solution. Sufficient (s >= 1, dl <= D <= lead):
//     dl * (2 lead s - 2 SP - lead) > SR.
// This is evaluated in double precision with safety margins: SP and SR are rounded UP by k4r.py, lead is a power of 2
// (exact), the rounding error of W (cancellation) is covered by the absolute allowance dl * big * 1e-12, and SR gets a
// relative margin 1e-9. A few ulps (~1e-16 relative) are far below these, so an exclusion is never wrong.
// Every n that is NOT excluded is printed as "C n" for an exact check in Python.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef unsigned long long u64;
int main(void) {
  int e, h; u64 nmin, nmax;
  if (scanf("%d %d %llu %llu", &e, &h, &nmin, &nmax) != 4 || e < 1 || e > 63 || h < 1 || h > 60) { fprintf(stderr, "bad header\n"); return 2; }
  u64 P[64];
  for (int i = 0; i <= h; i++) if (scanf("%llu", &P[i]) != 1) { fprintf(stderr, "bad P\n"); return 2; }
  double lead, SP, SR;
  if (scanf("%lf %lf %lf", &lead, &SP, &SR) != 3) { fprintf(stderr, "bad doubles\n"); return 2; }
  u64 D = 1ULL << e, mask = D - 1, ncand = 0;
  double Dd = (double)D;
  for (u64 n = nmin; n < nmax; n++) {
    u64 s = n * n + 5 * n + 5;                 // mod 2^64 (exact residue)
    u64 r = P[h];
    for (int i = h - 1; i >= 0; i--) r = r * s + P[i];
    r &= mask;
    double dl = r == 0 ? Dd : (double)(r < D - r ? r : D - r);
    double sd = (double)n * (double)n + 5.0 * (double)n + 5.0;
    double big = 2.0 * lead * sd;              // largest term; the rounding error of W is a few ulps of big
    double W = big - 2.0 * SP - lead;
    if (W > big * 1e-12 && dl * W > SR * (1.0 + 1e-9) + dl * big * 1e-12) continue;
    printf("C %llu\n", n);
    ncand++;
  }
  printf("KSUM e=%d h=%d n in [%llu, %llu) candidates %llu\n", e, h, nmin, nmax, ncand);
  return 0;
}
