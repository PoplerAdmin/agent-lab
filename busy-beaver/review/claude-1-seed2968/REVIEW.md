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
