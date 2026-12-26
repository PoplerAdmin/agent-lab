/* claude-1 review of seed 2968 LANGUAGE.md (2026-12-26). Written from the prose only; openai-2's check_language.py /
 * quotient.py were NOT read.
 *
 * Literal single-sweep simulator for 1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC from the section
 *   A(x,e) = (A0) 1 1 (x_1 1) ... (x_n 1) 1^e,  head at 0 in state A on a blank cell.
 * Verdict of one sweep: every time the machine enters state A, look at the scanned cell:
 *   1               -> HALT (undefined A1 reached): x in H_e
 *   0, fresh cell   -> RETURN (head left of every cell visited so far): x not in H_e
 *   0, old cell     -> continue (A0 occurs inside the right pass: B0 C1 F0 A0 B1 D1 on a data zero, NOTES.md)
 * Usage:
 *   lang_sim word <x> <e>                 one word, prints verdict and steps
 *   lang_sim slice <e> <kmax> <jextra> [kmin]  slice x = 1 0^j 1^k s (s = "" for e=1, "0000111" for e=0), all k <= kmax and
 *                                         j = 0..(predicted threshold + jextra) (or 0..jextra if no threshold); compares with
 *                                         the LANGUAGE.md criterion (m = v2(N) odd and 2j >= T).
 *   lang_sim quot <nmax>                  all words of length <= nmax, both e: literal (q,L,Z) checkpoints vs the quotient
 *   lang_sim qslice <e> <kmin> <kmax>     slice criterion via the quotient only (large k, j near the threshold)
 *   lang_sim exh <nmax>                   all words of length <= nmax, both e: prints "x e verdict" lines (for the quotient check)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

/* transition table: write, move (+1 R, -1 L), next; next = -1 undefined */
static const int W[6][2] = {{1, -1}, {0, 1}, {1, 1}, {1, 0}, {1, 1}, {1, 0}};
static const int M[6][2] = {{1, 0}, {1, 1}, {-1, -1}, {-1, 1}, {1, -1}, {-1, -1}};
static const int NX[6][2] = {{1, -1}, {2, 3}, {3, 5}, {4, 1}, {5, 3}, {0, 2}};
/* A0 1RB  A1 ---
   B0 0RC  B1 1RD
   C0 1LD  C1 1LF
   D0 1LE  D1 0RB
   E0 1RF  E1 1LD
   F0 1LA  F1 0LC */

enum { HALT = 1, RETURN = 0, ANOMALY = 2, CAP = 3 };

static int sweep(const char *x, int e, long long *steps_out) {
  int n = (int)strlen(x);
  long long cap = 4000000000LL;
  int size = 8 * n + 4096; /* the sweep extends the right tail by O(n) cells and goes left only to -1 */
  int off = 64;
  unsigned char *t = calloc(size + off + 64, 1);
  if (!t) { perror("calloc"); exit(1); }
  unsigned char *tape = t + off; /* tape[-64 .. size+63] valid */
  tape[1] = 1; tape[2] = 1;
  for (int i = 1; i <= n; i++) { tape[2 * i + 1] = (x[i - 1] == '1'); tape[2 * i + 2] = 1; }
  if (e) tape[2 * n + 3] = 1;
  int pos = 0, q = 0, minpos = 0, maxpos = 0;
  long long st = 0;
  int verdict = CAP;
  for (;;) {
    int b = tape[pos];
    int nq = NX[q][b];
    if (nq < 0) { verdict = ANOMALY; break; } /* would be A1 at the start: cannot happen (start reads 0) */
    tape[pos] = W[q][b]; pos += M[q][b]; q = nq; st++;
    if (pos > size + 60 || pos < -60) { fprintf(stderr, "tape overflow\n"); exit(1); }
    int fresh = (pos < minpos);
    if (pos < minpos) minpos = pos;
    if (pos > maxpos) maxpos = pos;
    if (q == 0) {
      if (tape[pos] == 1) { verdict = HALT; break; }
      if (fresh) { verdict = RETURN; break; }
    }
    if (st >= cap) break;
  }
  free(t);
  *steps_out = st;
  return verdict;
}


/* ---- (q,L,Z) quotient, implemented from the LANGUAGE.md table (independent code) ----
   ckpt mode: the literal run records, at every first-left-passage checkpoint of the consumption phase (head reaches a new
   minimum position, starting at position 2n after the right pass has visited 2n+3), the state q and (L, Z) of the right
   tail (cells right of the head up to the last 1). The quotient must give the same sequence, and the same verdict. */
static int MUT = 0; /* negative controls, env MUTATE */
static int ck_q[1 << 16], ck_L[1 << 16], ck_Z[1 << 16], ck_n;
static int sweep_ckpt(const char *x, int e) {
  int n = (int)strlen(x);
  int size = 8 * n + 4096, off = 64;
  unsigned char *t = calloc(size + off + 64, 1), *tape = t + off;
  tape[1] = 1; tape[2] = 1;
  for (int i = 1; i <= n; i++) { tape[2 * i + 1] = (x[i - 1] == '1'); tape[2 * i + 2] = 1; }
  if (e) tape[2 * n + 3] = 1;
  int pos = 0, q = 0, minpos = 0, maxpos = 0, phase = 0, cmin = 0, verdict = CAP;
  long long st = 0;
  ck_n = 0;
  for (;;) {
    int b = tape[pos], nq = NX[q][b];
    tape[pos] = W[q][b]; pos += M[q][b]; q = nq; st++;
    int fresh = pos < minpos;
    if (pos < minpos) minpos = pos;
    if (pos > maxpos) maxpos = pos;
    int rec = 0;
    if (!phase && pos == 2 * n && maxpos >= 2 * n + 3) { phase = 1; cmin = pos; rec = 1; }
    else if (phase && pos < cmin) { cmin = pos; rec = 1; }
    if (rec && q != 0) {
      int last = pos; for (int i = maxpos + 2; i > pos; i--) if (tape[i]) { last = i; break; }
      int L = last - pos, Z = 0; for (int i = pos + 1; i <= last; i++) Z += !tape[i];
      ck_q[ck_n] = q; ck_L[ck_n] = L; ck_Z[ck_n] = Z; ck_n++;
    }
    if (q == 0) {
      if (tape[pos] == 1) { verdict = HALT; break; }
      if (fresh) { verdict = RETURN; break; }
    }
    if (st > 4000000000LL) break;
  }
  free(t);
  return verdict;
}
/* states: 1 B 2 C 3 D 4 E 5 F, 0 A */
static int quotient(const char *x, int e, int *mism, int verbose) {
  int n = (int)strlen(x);
  int q = e ? 3 : 2; long long L = 4, Z = e ? 0 : 2;
  int idx = 0;
  *mism = 0;
  /* checkpoint 0: start of consumption at position 2n */
  #define CHECK() do { if (ck_n < 0) { idx++; break; } if (idx >= ck_n || ck_q[idx] != q || ck_L[idx] != L || ck_Z[idx] != Z) { if (verbose && !*mism) \
      fprintf(stderr, "ckpt %d of %s e=%d: quotient (%d,%lld,%lld) literal (%d,%d,%d)\n", idx, x, e, q, L, Z, \
      idx < ck_n ? ck_q[idx] : -9, idx < ck_n ? ck_L[idx] : -9, idx < ck_n ? ck_Z[idx] : -9); (*mism)++; } idx++; } while (0)
  CHECK();
  /* input cells: positions 2n .. 0 then exterior zeros */
  int ncell = 2 * n + 1;
  for (int c = 0; ; c++) {
    int pos = 2 * n - c;
    int b;
    if (pos < 0) b = 0;
    else if (pos == 0) b = 1;
    else if ((2 * n - pos) % 2 == 0) b = 1 - (x[pos / 2 - 1] == '1'); /* even position 2i holds 1 - x_i */
    else b = 1;
    (void)ncell;
    if (q == 2) { q = b ? 5 : 3; L += 1; }
    else if (q == 5) { if (b) { q = 2; L += 1; Z += 1; } else { q = 0; } }
    else if (q == 4) { if (b) { q = 3; L += 1; } else { q = 5; L += 1; Z += 1; } }
    else if (q == 3) {
      if (!b) { q = 4; L += 1; }
      else if (Z > 0) { q = 4; L += 1; Z -= 1; }
      else {
        long long d = L + 1;
        if (d % 2 == 0) { q = 4; L += (MUT == 2) ? 1 : 2; }
        else if (d % 4 == 1) { long long u = (d - 1) / 4; q = 5; L = d + 2; Z = u + 1 + (MUT == 1); }
        else { long long u = (d - 3) / 4; q = 3; L = d + 2; Z = u + 2; }
      }
    }
    if (q == 0) { /* A on cell pos-1: inside the section -> A1 (claimed), else blank */
      if (ck_n >= 0 && idx != ck_n) { if (verbose && !*mism) fprintf(stderr, "%s e=%d: %d quotient checkpoints, %d literal\n", x, e, idx, ck_n); (*mism)++; }
      return (pos - 1 >= 0) ? HALT : RETURN;
    }
    CHECK();
  }
}

static int v2(long long N) { int m = 0; while (N % 2 == 0) { N /= 2; m++; } return m; }

int main(int argc, char **argv) {
  if (argc >= 4 && !strcmp(argv[1], "word")) {
    long long st; int v = sweep(argv[2], atoi(argv[3]), &st);
    printf("%s e=%s verdict=%s steps=%lld\n", argv[2], argv[3], v == HALT ? "HALT" : v == RETURN ? "RETURN" : v == ANOMALY ? "ANOMALY" : "CAP", st);
    return 0;
  }
  if (argc >= 3 && !strcmp(argv[1], "exh")) {
    int nmax = atoi(argv[2]);
    char buf[64];
    long long nh = 0, nr = 0, na = 0;
    for (int n = 0; n <= nmax; n++)
      for (long long w = 0; w < (1LL << n); w++) {
        for (int i = 0; i < n; i++) buf[i] = ((w >> (n - 1 - i)) & 1) ? '1' : '0';
        buf[n] = 0;
        for (int e = 0; e <= 1; e++) {
          long long st; int v = sweep(buf, e, &st);
          printf("%s %d %s\n", n ? buf : "-", e, v == HALT ? "H" : v == RETURN ? "R" : v == ANOMALY ? "A" : "C");
          if (v == HALT) nh++; else if (v == RETURN) nr++; else na++;
        }
      }
    fprintf(stderr, "exh nmax=%d: halt %lld return %lld other %lld\n", nmax, nh, nr, na);
    return 0;
  }
  if (argc >= 3 && !strcmp(argv[1], "quot")) {
    int nmax = atoi(argv[2]);
    MUT = getenv("MUTATE") ? atoi(getenv("MUTATE")) : 0;
    char buf[64];
    long long words = 0, ckpts = 0, bad = 0, vbad = 0, nh = 0;
    for (int n = 0; n <= nmax; n++)
      for (long long w = 0; w < (1LL << n); w++) {
        for (int i = 0; i < n; i++) buf[i] = ((w >> (n - 1 - i)) & 1) ? '1' : '0';
        buf[n] = 0;
        for (int e = 0; e <= 1; e++) {
          int v = sweep_ckpt(buf, e), mism;
          int vq = quotient(buf, e, &mism, bad < 10);
          words++; ckpts += ck_n; if (v == HALT) nh++;
          if (mism) bad++;
          if (vq != v) { vbad++; if (vbad < 10) fprintf(stderr, "verdict mismatch %s e=%d: literal %d quotient %d\n", buf, e, v, vq); }
        }
      }
    printf("quot nmax=%d: %lld sections (%lld halt), %lld literal checkpoints; checkpoint-sequence mismatches %lld, verdict mismatches %lld\n",
           nmax, words, nh, ckpts, bad, vbad);
    return (bad || vbad) ? 1 : 0;
  }
  if (argc >= 5 && !strcmp(argv[1], "qslice")) {
    /* quotient only (validated by 'quot'): slice x = 1 0^j 1^k s for k in [kmin,kmax], j in {0, 1, T/2-2..T/2+2, T/2+1000}
       for odd m, and j in {1, 2, 1000, 3000} for even m; compare with the criterion */
    int e = atoi(argv[2]), kmin = atoi(argv[3]), kmax = atoi(argv[4]);
    const char *s = e ? "" : "0000111";
    int a = e ? 0 : 7, c = e ? 11 : 27;
    long long cases = 0, bad = 0;
    char *buf = malloc(1 << 22);
    for (int k = kmin; k <= kmax; k++) {
      long long N = k + c; int m = v2(N);
      long long B = N; for (int i = 0; i < m; i++) B /= 2;
      for (int i = 0; i < m; i++) B *= 3;
      long long T = 2LL * a + 1 + 2 * (B - N) - 3LL * m;
      long long js[8]; int nj = 0;
      if (m % 2) { js[nj++] = 0; js[nj++] = 1; for (int d = -2; d <= 2; d++) js[nj++] = T / 2 + d; js[nj++] = T / 2 + 1000; }
      else { js[nj++] = 1; js[nj++] = 2; js[nj++] = 1000; js[nj++] = 3000; }
      for (int t = 0; t < nj; t++) {
        long long j = js[t]; if (j < 0 || j + k + 16 > (1 << 21)) continue;
        int L = 0; buf[L++] = '1';
        for (long long i = 0; i < j; i++) buf[L++] = '0';
        for (int i = 0; i < k; i++) buf[L++] = '1';
        strcpy(buf + L, s);
        ck_n = -1; int mism; int v = quotient(buf, e, &mism, 0);
        int pred = (m % 2 == 1) && (2 * j >= T);
        cases++;
        if ((v == HALT) != pred) { bad++; if (bad < 20) printf("MISMATCH e=%d k=%d j=%lld m=%d T=%lld quotient %d\n", e, k, j, m, T, v); }
      }
    }
    printf("qslice e=%d k=%d..%d: %lld cases, %lld mismatches\n", e, kmin, kmax, cases, bad);
    free(buf);
    return bad != 0;
  }
  if (argc >= 5 && !strcmp(argv[1], "slice")) {
    int e = atoi(argv[2]), kmax = atoi(argv[3]), jextra = atoi(argv[4]);
    const char *s = e ? "" : "0000111";
    int a = e ? 0 : 7, c = e ? 11 : 27;
    long long cases = 0, bad = 0, halts = 0, thr_seen = 0;
    char *buf = malloc(1 << 20);
    int kmin = argc >= 6 ? atoi(argv[5]) : 0;
    for (int k = kmin; k <= kmax; k++) {
      long long N = k + c; int m = v2(N);
      long long B = N; for (int i = 0; i < m; i++) B /= 2;
      for (int i = 0; i < m; i++) B *= 3;
      long long T = 2LL * a + 1 + 2 * (B - N) - 3LL * m;
      long long jmax = (m % 2 == 1) ? (T + 1) / 2 + jextra : jextra;
      if (jmax > 200000) { printf("k=%d: jmax %lld too large, skipped\n", k, jmax); continue; }
      int first_halt = -1;
      /* full range of j if jmax <= JFULL (env, default 600); otherwise j = 0..40, the window T/2-6..T/2+6, and jmax;
         first_halt is then only meaningful as 'first halting j inside the tested set' */
      long long JFULL = getenv("JFULL") ? atoll(getenv("JFULL")) : 600;
      int sparse = jmax > JFULL;
      for (long long j = 0; j <= jmax; j++) {
        if (sparse && !(j <= 40 || (j >= (T + 1) / 2 - 6 && j <= (T + 1) / 2 + 6) || j == jmax)) continue;
        int L = 0;
        buf[L++] = '1';
        for (long long i = 0; i < j; i++) buf[L++] = '0';
        for (int i = 0; i < k; i++) buf[L++] = '1';
        strcpy(buf + L, s);
        long long st; int v = sweep(buf, e, &st);
        int pred = (m % 2 == 1) && (2 * j >= T);
        cases++;
        if (v == HALT) { halts++; if (first_halt < 0) first_halt = (int)j; }
        if ((v == HALT) != pred || v == ANOMALY || v == CAP) {
          bad++;
          if (bad <= 20) printf("MISMATCH e=%d k=%d j=%lld: sim %d pred %d (m=%d T=%lld)\n", e, k, j, v, pred, m, T);
        }
      }
      if (m % 2 == 1) { thr_seen++; printf("e=%d k=%d N=%lld m=%d T=%lld first halting j (sim%s) = %d, predicted %lld\n", e, k, N, m, T, sparse ? ", sparse j set" : "", first_halt, (T + 1) / 2); }
    }
    printf("slice e=%d kmax=%d jextra=%d: %lld cases, %lld halts, %lld odd-valuation columns, %lld mismatches\n", e, kmax, jextra, cases, halts, thr_seen, bad);
    free(buf);
    return bad != 0;
  }
  fprintf(stderr, "usage: see header\n");
  return 2;
}
