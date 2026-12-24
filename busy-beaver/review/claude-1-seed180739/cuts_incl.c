// claude-1: C port of check_inclusion() from check_cuts_indep.py (same state space and encoding, so the product
// state counts must equal the Python ones exactly). Input: the text dump written by `check_cuts_indep.py --dump`
// (ban words + DFAs). Usage: cuts_incl DUMPFILE [j ...]   (default: all j = 0..ndfa-2)
// Check (3): a cell (start bit 0/1) with left word u (F-avoiding, <= CAP) producing a complete right word w
// (F-avoiding, <= CAP) accepted by DFA_j  ==>  DFA_{j+1} accepts u.  Prints PASS/FAIL per inclusion.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static const char *TM = "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD";
static int W[6][2], MV[6][2], NX[6][2];
static int ENT[6] = {-1, 0, 1, 2, 3, 4};        // state -> BCDEF index
static int RET[6] = {0, 1, -1, 2, 3, -1};       // state -> ABDE index
static const int RETS[4] = {0, 1, 3, 4};
static uint8_t ban1[20], ban2[20][20], ban3[20][20][20];
static int CAP = 25, ndfa;
static int *tabs[64], nst[64]; static uint8_t *accs[64];
static inline int letter(int e, int r) { return 4 * ENT[e] + RET[r]; }
static inline int f_ok(int h, int l) {
  if (ban1[l]) return 0;
  if (h == 0) return 1;
  if (h <= 20) return !ban2[h - 1][l];
  int l1 = (h - 21) / 20, l2 = (h - 21) % 20;
  return !ban2[l2][l] && !ban3[l1][l2][l];
}
static inline int push(int h, int l) {
  if (h == 0) return 1 + l;
  if (h <= 20) return 21 + 20 * (h - 1) + l;
  return 21 + 20 * ((h - 21) % 20) + l;
}
// encoding identical to the Python enc(): a, rh(421), nr(26), ph(2), se+1(7), cur+1(7), bit(2), b+1(8192), lh(421), nl(26)
static inline uint64_t enc(int a, int rh, int nr, int ph, int se, int cur, int bit, int b, int lh, int nl) {
  uint64_t x = a;
  x = x * 421 + rh; x = x * 26 + nr; x = x * 2 + ph; x = x * 7 + (se + 1); x = x * 7 + (cur + 1); x = x * 2 + bit;
  x = x * 8192 + (b + 1); x = x * 421 + lh; x = x * 26 + nl; return x;
}
static inline void dec(uint64_t x, int *v) {   // v = a, rh, nr, ph, se, cur, bit, b, lh, nl
  v[9] = x % 26; x /= 26; v[8] = x % 421; x /= 421; v[7] = (int)(x % 8192) - 1; x /= 8192; v[6] = x % 2; x /= 2;
  v[5] = (int)(x % 7) - 1; x /= 7; v[4] = (int)(x % 7) - 1; x /= 7; v[3] = x % 2; x /= 2; v[2] = x % 26; x /= 26;
  v[1] = x % 421; x /= 421; v[0] = (int)x;
}
// open-addressing hash set of uint64 (stores key+1; 0 = empty)
static uint64_t *H; static size_t HM, HN;
static inline uint64_t mix(uint64_t k) { k ^= k >> 33; k *= 0xff51afd7ed558ccdULL; k ^= k >> 33; k *= 0xc4ceb9fe1a85ec53ULL; k ^= k >> 33; return k; }
static int hins(uint64_t k);
static void hgrow(void) {
  uint64_t *old = H; size_t om = HM; HM = HM ? HM * 2 : (1u << 20); H = calloc(HM, 8); HN = 0;
  if (!H) { fprintf(stderr, "out of memory\n"); exit(2); }
  for (size_t i = 0; i < om; i++) if (old[i]) hins(old[i] - 1);
  free(old);
}
static int hins(uint64_t k) {   // 1 if newly inserted
  if (2 * (HN + 1) > HM) hgrow();
  size_t i = mix(k) & (HM - 1);
  while (H[i]) { if (H[i] == k + 1) return 0; i = (i + 1) & (HM - 1); }
  H[i] = k + 1; HN++; return 1;
}
static uint64_t *S; static size_t SN, SM;
static void spush(uint64_t x) { if (SN == SM) { SM = SM ? 2 * SM : (1u << 20); S = realloc(S, SM * 8); if (!S) { fprintf(stderr, "oom\n"); exit(2); } } S[SN++] = x; }
int main(int argc, char **argv) {
  for (int q = 0; q < 6; q++) for (int b = 0; b < 2; b++) {
    const char *tr = TM + 7 * q + 3 * b;
    if (tr[0] == '-') { NX[q][b] = -1; continue; }
    W[q][b] = tr[0] - '0'; MV[q][b] = tr[1] == 'R' ? 1 : -1; NX[q][b] = tr[2] - 'A';
  }
  FILE *f = fopen(argv[1], "r"); if (!f) { perror("dump"); return 1; }
  int nb; if (fscanf(f, "%d %d", &CAP, &nb) != 2) return 1;
  for (int i = 0; i < nb; i++) {
    int len, w[3]; if (fscanf(f, "%d", &len) != 1) return 1;
    for (int k = 0; k < len; k++) if (fscanf(f, "%d", &w[k]) != 1) return 1;
    if (len == 1) ban1[w[0]] = 1; else if (len == 2) ban2[w[0]][w[1]] = 1; else if (len == 3) ban3[w[0]][w[1]][w[2]] = 1;
    else { fprintf(stderr, "ban length %d\n", len); return 1; }
  }
  if (fscanf(f, "%d", &ndfa) != 1) return 1;
  for (int d = 0; d < ndfa; d++) {
    int na; if (fscanf(f, "%d %d", &nst[d], &na) != 2) return 1;
    tabs[d] = malloc(sizeof(int) * 20 * nst[d]); accs[d] = calloc(nst[d], 1);
    for (int i = 0; i < na; i++) { int x; if (fscanf(f, "%d", &x) != 1) return 1; accs[d][x] = 1; }
    for (int i = 0; i < 20 * nst[d]; i++) if (fscanf(f, "%d", &tabs[d][i]) != 1) return 1;
  }
  fclose(f);
  int js[64], nj = 0;
  if (argc > 2) for (int i = 2; i < argc; i++) js[nj++] = atoi(argv[i]); else for (int j = 0; j + 1 < ndfa; j++) js[nj++] = j;
  int allok = 1;
  for (int ji = 0; ji < nj; ji++) {
    int j = js[ji]; int *ta = tabs[j], *tb = tabs[j + 1]; uint8_t *acca = accs[j], *accb = accs[j + 1];
    if (nst[j] >= 8192 || nst[j + 1] >= 8191) { fprintf(stderr, "DFA too large for encoding\n"); return 1; }
    free(H); H = NULL; HM = HN = 0; hgrow(); SN = 0;
    long viol = 0;
    for (int b0 = 0; b0 < 2; b0++) { uint64_t e = enc(0, 0, 0, 0, -1, -1, b0, 0, 0, 0); hins(e); spush(e); }
    while (SN) {
      int v[10]; dec(S[--SN], v);
      int a = v[0], rh = v[1], nr = v[2], ph = v[3], se = v[4], cur = v[5], bit = v[6], b = v[7], lh = v[8], nl = v[9];
      if (ph == 0) {
        if (acca[a] && (b == -1 || !accb[b])) {
          if (viol < 3) printf("  violation: a=%d nr=%d bit=%d b=%d nl=%d\n", a, nr, bit, b, nl);
          viol++; continue;
        }
        if (nr < CAP) for (int s = 1; s <= 5; s++) { uint64_t e = enc(a, rh, nr, 1, s, s, bit, b, lh, nl); if (hins(e)) spush(e); }
      } else {
        int nq = NX[cur][bit]; if (nq < 0) continue;
        int wr = W[cur][bit];
        if (MV[cur][bit] == 1) {
          int l = letter(se, nq);
          if (f_ok(rh, l)) { int a2 = ta[20 * a + l]; if (a2 != -1) { uint64_t e = enc(a2, push(rh, l), nr + 1, 0, -1, -1, wr, b, lh, nl); if (hins(e)) spush(e); } }
        } else if (nl < CAP) {
          for (int k = 0; k < 4; k++) {
            int rq = RETS[k], l = letter(nq, rq);
            if (!f_ok(lh, l)) continue;
            int b2 = b == -1 ? -1 : tb[20 * b + l];
            uint64_t e = enc(a, rh, nr, 1, se, rq, wr, b2, push(lh, l), nl + 1); if (hins(e)) spush(e);
          }
        }
      }
    }
    printf("(3) inclusion %d -> %d: %zu product states, %s\n", j, j + 1, HN, viol ? "FAIL" : "PASS");
    fflush(stdout);
    if (viol) allok = 0;
  }
  printf("inclusions OVERALL: %s\n", allok ? "PASS" : "FAIL");
  return allok ? 0 : 3;
}
