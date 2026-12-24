// claude-1: literal one-transition simulator of 1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD from the blank tape.
// A "return" (section) is counted after each consecutive D1, E1, F0 triple (the first one at t = 14, x = 2).
// At the given return counts, prints: returns, steps t, head x, number of ones on the tape (independent check of
// openai-1's search.cpp / orbit.hpp, whose report prints returns, steps, head, ones).
// Usage: lit180739 N1 [N2 ...]   (increasing)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#define SZ (1u << 27)
int main(int argc, char **argv) {
  // transition table parsed from the standard machine string (no hand-typed table)
  static const char *TM = "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD";
  int W[6][2], MV[6][2], NX[6][2];
  for (int q = 0; q < 6; q++) for (int b = 0; b < 2; b++) {
    const char *tr = TM + 7 * q + 3 * b;
    if (tr[0] == '-') { W[q][b] = -1; MV[q][b] = 0; NX[q][b] = -1; continue; }
    W[q][b] = tr[0] - '0'; MV[q][b] = tr[1] == 'R' ? 1 : -1; NX[q][b] = tr[2] - 'A';
  }
  uint8_t *tape = calloc(SZ, 1);
  int64_t off = SZ / 2, x = 0; uint64_t t = 0, ret = 0, ones = 0;
  int st = 0, p1 = -1, p2 = -1;        // previous two (state*2+bit) codes
  int ai = 1;
  uint64_t goal = strtoull(argv[ai], 0, 10);
  for (;;) {
    int64_t pos = x + off;
    if (pos <= 0 || pos >= (int64_t)SZ - 1) { printf("tape bound exceeded at t=%llu\n", (unsigned long long)t); return 1; }
    int b = tape[pos];
    if (NX[st][b] < 0) { printf("HALT at t=%llu\n", (unsigned long long)t); return 0; }
    int w = W[st][b];
    if (w != b) { ones += w ? 1 : -1; tape[pos] = (uint8_t)w; }
    int code = st * 2 + b;
    x += MV[st][b]; st = NX[st][b]; t++;
    if (code == 5 * 2 + 0 && p1 == 4 * 2 + 1 && p2 == 3 * 2 + 1) {   // D1, E1, F0
      ret++;
      if (ret == goal) {
        printf("returns=%llu steps=%llu head=%lld ones=%llu\n", (unsigned long long)ret, (unsigned long long)t,
               (long long)x, (unsigned long long)ones);
        fflush(stdout);
        if (++ai >= argc) return 0;
        goal = strtoull(argv[ai], 0, 10);
      }
    }
    p2 = p1; p1 = code;
  }
}
