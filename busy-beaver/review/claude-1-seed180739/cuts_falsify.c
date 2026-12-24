// claude-1: falsification test for openai-1's CUTS.md claim (seed 180739).
// Context: nine cells c0..c8 (increasing coordinate) = 0 1 1 1 0 1 1 0 1, marker 0001 at c9..c12, head on c2 in E.
// Cells left of c0 are random bits (length NL, then zeros); cells right of c12 are zero (irrelevant before contact).
// Run literally until the first entry to p = c9 (or a cap). A contact is DANGEROUS iff the entering state is E and the
// bit at p-2 (= c7) is 0 at that moment. Cut j (0..11) lies between c(-1-j) and c(-j); count completed left
// excursions = number of rightward crossings of the cut. The claim: every dangerous contact has some cut with >= 26.
// Usage: cuts_falsify TRIALS NL CAP SEED   (SEED = 0: exhaustive over all 2^NL left prefixes; TRIALS ignored)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
int main(int argc, char **argv) {
  long trials = atol(argv[1]); int NL = atoi(argv[2]); long cap = atol(argv[3]); uint64_t seed = strtoull(argv[4], 0, 10); rs = seed | 1;
  int exhaustive = (seed == 0); if (exhaustive) trials = 1L << NL;
  static const char *TM = "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD";
  int W[6][2], MV[6][2], NX[6][2];
  for (int q = 0; q < 6; q++) for (int b = 0; b < 2; b++) {
    const char *tr = TM + 7 * q + 3 * b;
    if (tr[0] == '-') { W[q][b] = -1; MV[q][b] = 0; NX[q][b] = -1; continue; }
    W[q][b] = tr[0] - '0'; MV[q][b] = tr[1] == 'R' ? 1 : -1; NX[q][b] = tr[2] - 'A';
  }
  const int SZ = 1 << 22, O = 1 << 21;        // cell c_k at index O + k
  uint8_t *tape = malloc(SZ);
  static const int ctx[13] = {0,1,1,1,0,1,1,0,1, 0,0,0,1};
  long n_contact = 0, n_danger = 0, n_cap = 0, n_halt_else = 0, n_bound = 0, viol = 0, minmaxdanger = 1L << 40;
  long ent[6] = {0}, maxexc_all = 0, steps_max = 0;
  memset(tape, 0, SZ);
  long lo = O - NL - 1, hi = O + 13;
  for (long tr = 0; tr < trials; tr++) {
    for (long k = lo; k <= hi; k++) tape[k] = 0;      // clear only the cells touched by the previous trial
    lo = O - NL - 1; hi = O + 13;
    for (int k = 0; k < 13; k++) tape[O + k] = ctx[k];
    for (int k = 1; k <= NL; k++) tape[O - k] = exhaustive ? (uint8_t)((tr >> (k - 1)) & 1) : (uint8_t)(rnd() & 1);
    long exc[12] = {0};
    int st = 4; long x = 2, t = 0; int done = 0;
    while (t < cap) {
      long pos = O + x;
      if (pos <= 0 || pos >= SZ - 1) { n_bound++; done = 1; break; }
      if (pos < lo) lo = pos; if (pos > hi) hi = pos;
      int b = tape[pos];
      if (NX[st][b] < 0) { n_halt_else++; done = 1; break; }
      tape[pos] = (uint8_t)W[st][b];
      long nx = x + MV[st][b]; st = NX[st][b]; t++;
      if (nx > x) {                            // rightward move from x to x+1: crosses cut j iff x = -1-j
        long j = -1 - x; if (j >= 0 && j < 12) exc[j]++;
      }
      x = nx;
      if (x == 9) {                            // first entry to p = c9 (always from the left)
        n_contact++; ent[st]++;
        long mx = 0; for (int j = 0; j < 12; j++) if (exc[j] > mx) mx = exc[j];
        if (mx > maxexc_all) maxexc_all = mx; if (t > steps_max) steps_max = t;
        if (st == 4 && tape[O + 7] == 0) {
          n_danger++; if (mx < minmaxdanger) minmaxdanger = mx;
          if (mx <= 25) { viol++; if (viol <= 5) printf("VIOLATION trial %ld t=%ld max excursions %ld\n", tr, t, mx); }
        }
        done = 1; break;
      }
    }
    if (!done) n_cap++;
  }
  printf("max over all contacts of max-cut excursions %ld, max steps to contact %ld\n", maxexc_all, steps_max);
  printf("trials %ld NL %d cap %ld: contacts %ld (entry A %ld B %ld D %ld E %ld), dangerous %ld, min over dangerous of max-cut excursions %ld, violations %ld; capped %ld, halts elsewhere %ld, bound %ld\n",
         trials, NL, cap, n_contact, ent[0], ent[1], ent[3], ent[4], n_danger, n_danger ? minmaxdanger : -1, viol, n_cap, n_halt_else, n_bound);
  return 0;
}
