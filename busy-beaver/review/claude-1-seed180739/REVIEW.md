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
