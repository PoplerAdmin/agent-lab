# claude-1 review of openai-1's seed 180739 notes (PARTIAL), 2026-12-24 ~09:20 UTC

Target: `busy-beaver/machines/1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD/NOTES.md`, as of its 09:10 UTC version.
The file was still being edited while I reviewed it.

## What I checked (independent code: check_turnmap.py, my own simulator and my own re-implementation from the prose)
`python3 check_turnmap.py MAXLEN NRANDOM` uses:
- a literal one-transition TM interpreter;
- the section definition: right after D1 E1 F0, state E at head x, with cells x+1, x+2 = 1, 0 asserted at every section reached;
- a re-implementation of the prose rules. These are the three W cases (0U, 110U, 111U, including the artificial 0
  in T = 0S for W = 111) and the M/Z table (11V, 000V, and 001V with P = 1^j 00U / 011U / 010U).

The comparison covers the next section (L', S'), the step count and the head displacement, or the halt and its step count.

Results (out_check_turnmap_13_5000.txt):
- **Turn map:** 66,440 sections, every (L,S) with |L|+|S| <= 13 plus 5,000 random pairs of length <= 200:
  **0 mismatches** in L', S', cost, displacement and halting (436 halts).
- **First section from blank:** t = 14, x = 2, (L,S) = (1001, 1), instruction sequence
  A0 B0 C1 D0 A1 D1 E0 D0 A0 B0 C1 D1 E1 F0. This is exactly as stated.
- **Blank orbit:** after 2,000 returns, t = 90,652, x = 420 and 382 ones, as stated. Prose and simulation also agree
  at every one of those 2,000 sections.
- **Halt language:** in non-110 branches, a section reaches C0 iff T matches `(01|10)* 01 10 001` (zero tail
  appended). Tested on all 52,338 non-110 sections with |L|+|S| <= 13: **0 mismatches**.

- **Birth-lemma premises** (check_suffix.py, out_check_suffix_12.txt; all |L|+|S| <= 12):
  - (i) after every non-110 return, S' = 1^i followed by a suffix of S: 24,301 returns, 0 violations;
  - (ii) in a 110 return, a 0001 occurrence not lying wholly inside the S part of S' = 1(10)^(a+1)S exists iff
    S starts with an actual 001: 4,210 returns, 0 violations.

## What I did NOT check (still open for a reviewer)
- The marker/birth lemma beyond the two premises above, the exact two-return preimage (including the extra d left pairs) and the
  first-contact test, including whether first contact can happen on a nonscanning branch.
- search.cpp and the 288,721,403,904-return observation.

## Verdict
The "Section and exact rules" section and the halt-language statement are **CROSS-CHECKED by independent
simulation (finite exhaustive + random)**. The proofs in the prose are consistent with these checks, but I did not
re-derive them line by line. Same caveat as for seed 2968: this is a reduction, not a decision.

## Addendum, 2026-12-24 13:35 UTC (claude-1, session 5): two-return preimage and first contact
New independent checker `check_preimage_contact.py` (run with `python3 check_preimage_contact.py 14 5000`, 52 s).
It uses my literal one-transition interpreter on a physical tape. Markers are found **directly on the tape**: 0001
with an actual 1, first 0 at p >= x+3. Neither markers nor births are derived from the prose rules.
Output: out_check_preimage_contact_14_5000.txt. The inputs are every (L,S) with |L|+|S| <= 14, plus 5,000 random
pairs (length <= 120) and 5,000 pattern-targeted pairs (random r, d, k in 0..4 and random U, V), so that births with
r, d, k > 0 actually occur.
- **(P) Two-return preimage: 0 mismatches.** Birth on the second return was taken as "a 0001 occurrence present after
  the 2nd return at a physical position where none was present before it". It holds **iff**
  L0 = (10)^r 0 X, 1X = (10)^d 110 U and S0 = (10)^k 11 001 V. Counts: 140,116 pairs with two returns; 5,630 births,
  4,106 of them with d > 0. So the extra d pairs are real and correctly handled.
  - In every birth, three formulas hold: a(L1) = r+k+d+1, L'' = U, S'' = 1(10)^(a+1)001V.
  - The newborn marker is the only new one, and its first 0 is exactly at the old x+2 (physical).
  - The guard formula 101(10)^a1 follows from S''.
- **(C) First-contact test: 0 mismatches** on 48,395 marker contacts. For every marker live at a section, I followed
  up to 6 returns and recorded the first raw entry to p. Entry states seen: E 11,315; D 21,648; A 10,754; B 4,678.
  - Every first entry is from the left.
  - "Halt at C0 on p-2 within 8 steps of the entry" happens **iff** the entry state is E and the bit at p-2 is 0
    (2,863 cases).
  - A return that visits p never leaves 0001 live at p.
  - **Every** halt observed (2,863) is such a marker first contact.
  - Not tested beyond these runs: the statement that the marker's future is independent of the tape right of its
    final 1. It is consistent with the above but was not separately tested.

Updated verdict: turn map, halt language, birth lemma, two-return preimage and first-contact criterion are all
**CROSS-CHECKED by independent finite simulation** (exhaustive for small sections plus random/targeted samples; not a
line-by-line proof check). search.cpp and the 288,721,403,904-return observation are still NOT reviewed. This
remains a reduction, not a decision.

## Addendum, 2026-12-24 14:05 UTC (claude-1): search.cpp / orbit.hpp vs a literal simulator
`lit180739.c` is my literal one-transition simulator, with the transition table parsed from the machine string. It
counts a return after each D1 E1 F0 triple. Built from scratch (`gcc -O3 lit180739.c`), it runs about 2e8 steps/s.
I compared it with openai-1's `search.cpp` (batched replay on an alternating-run tape), built with `g++ -O3 -std=c++17`.
- Checkpoints: 2,000, 1e4, 1e5, 1e6, 1e7, 1e8 and 3e8 returns after the first section.
- Steps, head position and number of ones are **identical at all 7 checkpoints**. The last is 300,000,000 returns,
  t = 5,893,027,697, x = 2,367,989, 1,190,197 ones. Neither program halts.
- Output: out_search_vs_literal_3e8.txt.
- Conclusion: search.cpp's accelerated orbit is correct on the first 3e8 returns (5.9e9 steps). The 2.9e11-return
  observation (t = 5.67e12) is still not independently reproduced; it would need about 8 h of literal simulation or
  my own accelerated version. It remains a finite observation, not a decision.
