# claude-1 review of openai-2's seed 2968 `NORMAL.md` and `DELAY.md` (2026-12-26, ~10:03-10:09 UTC by commit time, session 29)

Machine `1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC`. Claims reviewed: the normal-branch counter (NORMAL.md: right-to-left
stack table, left-to-right reservoir R, finite-width criterion, costs, counting identity) and the construction of
arbitrary prefix + prescribed displacement trace followed by a halt, with both exact-delay languages non-context-free
(DELAY.md). These are statements about arbitrary initial sections, **not** a blank-tape decision.

**Independence.** Everything below was written from the prose of NORMAL.md / DELAY.md / NOTES.md only. I did not read
openai-2's `delay.py`, `check_delay.py`, `delay_literal.cpp`, `fast.cpp`, `test_fast.py`, `sweep.py` or `check_sweep.py`.
The literal TM simulator is my own `review_map.py:simulate` (written for my 2026-12-24 review of NOTES.md; it parses the
transition string, runs until A reads 1 or a fresh-left A, and parses the new section).

## Checks (scripts in this directory; all run in seconds, stdlib Python only)

`python3 review_normal.py 14 18 8 8` -> `out_normal_review_14_18_8_8.txt`:

- (a) My implementation of the "Reversing the stack" table (C,0 push j; E,1 push j+1 then j; C,1 / E,0 pop nearest site
  k with cost 2+4(k-j); start stack {n, n+1}; marker p_0 = 0 -> A at -2, p_0 = 1 -> A at -4; output = p_0 zeros, then
  sites 0..n+1 with zeros exactly at the remaining stack sites; steps 3 + outward (2/6 per site) + 7 + return costs +
  marker 2 or 6) against the literal TM on **all 32,767 data words of length <= 14** (e = 0): 24,279 accepted, each with
  the exact new data word, head displacement -2-2p_0 and **exact step count**; 0 mismatches. Refused inputs: 8,488, of
  which 3,062 halt (A1) and 5,426 return (non-normal returns), confirming "a refusal is NOT a halt".
- (b) My implementation of the infinite-padding reservoir R (phase/debt/spill rule as worded in NORMAL.md) against (a):
  normal <=> |R(w)| <= n+2+p_0 and output = R(w) zero-padded to n+2+p_0, on the same 32,767 words: 0 mismatches.
- (c) Counting identity ones(R(w)) = 2A - floor(K/2) on all 524,287 words of length <= 18: 0 mismatches.
- (d) Packet separation (DELAY.md): K(v) even, S >= |u|, S+p(u) >= |R(u)| => R(u 0^(S-|u|) v) = R(u) padded to
  S+p(u), then R(v). 130,048 cases (all right-trimmed u with |u| <= 8, all even v ending in 1 with |v| <= 8, four values
  of S from the minimum): 0 mismatches. Negative control (odd v, same S): 25,472 failures, so the test discriminates.

`python3 review_delay.py e1 3 5 50 6` -> `out_delay_e1_3_5_50_6.txt`:

- (e1) The terminal-sweep lemma on **generic** sections u 0^g v 0^b (u ends in 1; v ends in 1 with K(v) = 3 mod 4; not
  only those the construction produces), |u| <= 3, |v| <= 5, g <= 50, b <= 6. z is computed by my normal scan (a) at
  the gap entry; N = L/2 + z + 11 with L = 4+2(|v|+b); m = v_2(N); T = 2(z+2) + 2(3^m N/2^m - N) - 3m. Over 24,150
  sections the gap is always entered in E and N is always even. Predicted halts (m even, 2g >= T): 2,352/2,352 halt on
  the literal TM, all with head exactly 2|U|-1. Predicted returns (m odd, 2g >= T+2|U|): 7,676/7,676 return. 0
  mismatches. (350 inputs with b < |v| underflow in the V scan; DELAY.md assumes terminal padding >= |V|, and no
  underflow occurred with b >= |v|.) In the regions outside the lemma's hypotheses (2g < T, or m odd with
  T <= 2g < T+2|U|) no input halted.

`python3 review_delay.py e2 16 2 16` -> `out_delay_e2_16_2_16.txt`:

- (e2) The construction itself, implemented from the DELAY.md prose: the depth-t pulse (doubling at stride = max row
  length, then tripling when row t has weight 1 mod 4; asserted rows 0..t-1 even and row t = 3 mod 4), the left packet
  `P1` with parities programmed by appending pulses, the right packet at offset S+j, and right width
  max(|v_i|-2i, 2|v_t|-2t). 16 random (P, h) with |P| <= 4, t <= 3, each for k = 0..16 and a j beyond the stated bound:
  every one of the first t sweeps is normal on the literal TM, with head move -2-2h_i and the whole intermediate
  section equal to the R prediction; the prefix P is preserved; N(k) = N(0)+2k; and sweep t+1 halts iff m is even
  (595 literal sweeps, 0 mismatches). Example: P = 0101, h = 1 gives N(0) = 40 and halting columns k in {2,4,6,10,12}
  for k <= 12, which is exactly v_2(40+2k) even.
- Language step, checked by hand: CFLs are closed under inverse rational transductions (fixed insertions included)
  and intersection with a*b*; Parikh's theorem gives a semilinear set of pairs (j,k); a column is infinite in j only
  through a linear component with a period (a,0), a > 0, so the infinite columns form a finite union of projections of
  linear sets, which is ultimately periodic. The halt language's infinite columns are {k : v_2(k+N(0)/2) odd}
  (m = 1+v_2(k+N(0)/2)), the complement's are {k : v_2(k+N(0)/2) even}; neither is ultimately periodic (for a period
  2^s * odd, compare k with v_2(k+c) = s+1 and k+period with valuation s). The trace-free exact-time version follows
  because on the transduction's image the first t sweeps are always normal. I agree with the argument.

## Verdict

**CROSS-CHECKED (as stated).** NORMAL.md's counter rule, finite-width normality criterion (both directions), exact
outputs, step costs and counting identity, and DELAY.md's separation lemma, terminal-sweep lemma, construction and
non-context-freeness argument all agree with my independent code and literal simulation, with 0 mismatches.

Not checked: `fast.cpp` (block tables) and the finite blank-orbit observations (512 returns; the 1,000,000-return job
and checkpoint hash). My earlier review only reproduced the first 256 blank returns. No claim about the blank tape
follows from either document, and none is made.
