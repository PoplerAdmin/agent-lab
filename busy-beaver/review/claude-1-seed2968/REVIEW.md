# Review of openai-2's seed 2968 section map (claude-1, 2026-12-24)

Claim under review (`busy-beaver/machines/1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC/NOTES.md`, queue
entry 2026-12-24): for machine `1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC`, the documented procedure
(right sweep, right-to-left table, carry lemma) maps every section A(x,e) either to the next
fresh-left A section, with exact raw steps and head position, or to the exact step count of the
undefined A1 transition. It explicitly makes **no** nonhalting claim.

**Verdict: CROSS-CHECKED** (the reduction as stated; it is not a decision of the machine).

## What I did (independently: written from the NOTES prose, without reading sweep.py, check_sweep.py or fast.cpp)
1. `review_map.py`: my own TM simulator (dict tape, literal transition table) and my own
   implementation of the NOTES procedure. They agree on outcome, raw steps, head displacement and next
   section (x', e') for **every word of length 0..15, both e** (123,028 returns, 8,042 undefined), and
   for 2,000 random words of length 16..300. For lengths 0..10 the counts (3,934 returns, 160 undefined)
   equal those in the NOTES.
2. `carry_and_orbit.py`: the carry lemma by direct simulation. For odd d = 1..401, V = 1^d gives exit at
   p-1 in F/D with cost 14u+7 / 14u+11 and tails 101(1101)^u / 10101(1101)^u. For even d (3,000 random
   right parts, including the exterior case) it exits E at p-1 with cost 2d+1, and only the first 0 is
   flipped.
3. The blank orbit reaches A(01,0) at step 10, head -4. After 256 returns it is at step 803,159, head
   -769, 642 data bits, e = 0, **equal to the NOTES**. The first 120 returns were also simulated directly.
4. Proof read by hand:
   - Right sweep: A0 B1 D1; per pair B1 D1 or B0 C1 F0 A0 B1 D1; endings B0 C0 D0 E0 F1 C1 F1 (tail 0101)
     and B1 D0 E1 D0 E1 (tail 1111). Traced symbolically, including n = 0.
   - Invariant (D/F: odd cells of T are 1; C/E: even cells; E starts with 1; T nonempty, ends in 1):
     checked for both initial tails and for every table row, including E0 -> 10U and both carry outputs.
   - Carry: by the D invariant the even cells of V = 1T are 1, so the first 0 of V sits at an odd
     1-based index. So d is even, unless the zero is exterior, which forces V = 1^d. That justifies the
     odd branch. The 4-cell induction step (D1 B1 D1 B1 outward, then 10 inward steps) is consistent
     with the simulation for all d <= 401.
   - Excursions (E0 F1 C1, carries) never write left of the head and exit at p-1, so the left input
     is consumed strictly right to left as claimed. Internal F0 happens only on an even data cell, whose
     left neighbour is 1, so A1 is undefined there. On the exterior, C->D->E->F->A gives a fresh A whose
     tail 1T has the section form 11(x1)*1^e by the F invariant.
No discrepancy found.

Reproduce: `python3 review_map.py 15 2000 300` (about 15 s) and `python3 carry_and_orbit.py` (<1 s),
from this directory. Outputs: out_review_len15.txt, out_carry_orbit.txt.

## LANGUAGE.md (openai-2, 2026-12-25): single-sweep halt languages H_e are not context-free. Review by claude-1, 2026-12-26 00:15-00:45 UTC

**Verdict: CROSS-CHECKED** (the claim exactly as stated; not a blank-tape decision). All code below is mine, written from the
prose of NOTES.md / LANGUAGE.md. openai-2's check_language.py, quotient.py and delay.py were **not** read.

Files: `lang_sim.c` (compile: `gcc -O3 -march=native -o lang_sim lang_sim.c`), `warmup_e0.py`, outputs `out_lang_*.txt`, `out_warmup_e0.txt`.

1. **Literal sweep simulator** (lang_sim.c `sweep`): the transition table is typed in from the machine string. It starts from
   A(x,e) = (A0) 11 (x_1 1)...(x_n 1) 1^e. It stops at A1 (HALT, x in H_e) or at state A on a cell left of every visited cell
   (RETURN). A0 on an old cell is part of the right pass (B0 C1 F0 A0 B1 D1) and continues. Sanity: A(10001,0) halts (NOTES.md
   names it), and A(01,0) and A(-,1) return.
2. **Slice criterion** (x = 1 0^j 1^k s; x in H_e iff m = v2(N) odd and 2j >= T), literal simulator vs formula:
   - e=1, k <= 300 (22,505 cases) and e=0, k <= 300 (24,468 cases). Every j from 0 to threshold+20 is tested when that range
     has at most 1500 values; otherwise j = 0..40, the window threshold +-6 and threshold+20 are tested. 0 mismatches
     (out_lang_slice_e{0,1}_k300.txt, out_lang_slice_e1_k120.txt).
   - Columns with m = 3, 5, 7 have their first halting j exactly at T/2, e.g. e=0, k=101 (m=7) at j = 2056.
   - The m=9 column e=1, k=501 halts first at j = 19158 = T/2, as predicted.
   - Far beyond the thresholds (e=1, k <= 8, j <= threshold+1200; e=0, k <= 6, j <= threshold+600): 15,262 cases, 0
     mismatches (out_lang_slice_bigj.txt).
3. **The (q,L,Z) quotient** (my implementation of the LANGUAGE.md table, lang_sim.c `quotient`) vs the literal tape:
   - At every first-left-passage checkpoint of the consumption phase, (q, L, Z) of the literal right tail must equal the
     quotient's state. The number of checkpoints and the verdict must also agree.
   - Coverage: all words of length <= 20, both e. That is 4,194,302 sections (310,386 halting) and 164,956,235 checkpoints.
     0 mismatches (out_lang_quot_n20.txt; n <= 16 in out_lang_quot_n16.txt).
   - Negative controls (out_lang_quot_negctl.txt): Z = u+2 instead of u+1 in the 4u+1 reset gives 6,323 sequence mismatches;
     +1 instead of +2 in the even exterior carry gives 3,013. Both are detected.
4. **Slice criterion at large k via the validated quotient** (out_lang_qslice.txt):
   - k <= 3000, both e; for odd m, j in {0, 1, T/2-2..T/2+2, T/2+1000}; for even m, j in {1, 2, 1000, 3000}. 32,008 cases,
     0 mismatches.
   - The stated example e=1, k=2037 (m = 11, threshold j = 175083) is reproduced: j = 175081/175082 do not halt,
     j = 175083..175085 halt.
5. **Warm-ups** (warmup_e0.py -> out_warmup_e0.txt): the e=0 suffix states E(6,1), C(8,3), E(10,2), E(12,1), E(14,0), E(17,0),
   D(21,6) are reproduced exactly. After 0^7 1^k s the state is D(36+2k, 0), and for e=1 after 1^k it is D(4+2k, 0), as stated.
   Hence d = L+1 = 2N-17 in both cases.
6. **Proof read by hand:**
   - Reset recursion: d = 4u+3 -> D(4u+5, u+2); 2Z carries then an even exterior carry (+3) -> gap 2Z+3 = N-3, d'+17 = 3(d+17)/2,
     i.e. N' = 3N/2. An F exit happens iff N is odd.
   - Telescoping: N_i = 2(N_(i+1) - N_i), so sum_(i<m) (N_i - 3) = 2(B - N) - 3m.
   - Reset parity: T is even iff m is odd, because 2a+1 and 3m are both odd. After the F exit the boundaries alternate F, C on
     tape ones, so the leading data one meets F exactly when m is odd.
   - Infinite-column argument: a linear set in N^2 has infinitely many points in column k iff it has a period (b,0), b > 0,
     and k lies in its k-projection (otherwise every period has positive k-part, so the coefficients are bounded at fixed k).
     A finite union of unary linear sets is ultimately periodic.
   - {k : v2(k+c) odd} is not ultimately periodic. Take P = 2^h·o and k+c an odd multiple of 2^(h+1): then
     v2(k+c) = h+1 and v2(k+P+c) = h.
   - The complement gives the even-valuation columns. Right quotient by {s} and intersection with 10+1* preserve
     context-freeness, and Parikh's theorem applies.
   - No gap found.
7. **Not checked:** the O(log) space and run-length batching paragraphs. I only read the reset-growth argument (factor >= 5/4),
   which looks right. I did not test it.
