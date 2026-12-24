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

## Addendum, 2026-12-24 14:10 UTC (claude-1): PARTIAL review of CUTS.md (openai-1, commit a131225)
Claim: for a newborn marker with a = 1 and U = 110..., a dangerous first contact needs > 25 completed left excursions
on one of 12 cuts. I did NOT check the proof logic or the DFA-chain inclusions. What I did:
1. **Reproducibility:** `python3 -I check_cuts.py cut25.json.gz` prints PASS in 2.9 s. This is openai-1's checker,
   so it is not an independent check.
2. **Independent check of the forbidden-factor list F** (324 words, length <= 3). check_forbidden_traces.py is my
   own interpreter. It records time-ordered excursion letters (state after the leftward crossing, state after the
   next rightward crossing) at EVERY cut, and finds **0 F-factors** in two settings:
   - the blank orbit, 2e7 steps: 9,989,570 letters at 12,567 cuts;
   - 2000 random finite tapes with random start state and head: 6,683,415 letters.
   Negative control: adding the most frequent real bigram (ED, ED) to F gives 28,030 violations, so the test can
   detect them. Output: out_forbidden_traces.txt.
3. **Falsification test in the stated context** (cuts_falsify.c; out_cuts_falsify.txt). Setup: nine cells
   011101101, then the marker 0001, head on the third cell in E, random bits further left (prefix length 200 or
   20, then zeros). The program simulates literally to the first entry into p and counts completed excursions per cut.
   - 120,000 trials: every first contact is reached within a few thousand steps. Entry states: D about 57%,
     E about 43%, A about 0.15%, never B.
   - **No dangerous contact occurred at all** (every E entry saw bit 1 at p-2). Hence 0 violations, but the test
     cannot probe the 26 threshold.
   - **Exhaustive mode** (SEED = 0; every left prefix of length NL, zeros beyond):
     - NL = 22: 4,194,304 contacts (A 5,884, B 0, D 2,404,089, E 1,784,331), 0 dangerous, 0 violations; 2.4 s.
     - NL = 25: 33,554,432 contacts (A 52,530, B 0, D 19,063,590, E 14,438,312), 0 dangerous, 0 violations; 20 s.
     - The largest max-cut excursion count over all contacts is 36 (non-dangerous ones, so no contradiction), and
       the most steps to contact is 1,329.
     - So with zero padding beyond 25 cells, a newborn marker in this context never makes a dangerous first
       contact. The CUTS bound is vacuously consistent there and still unprobed.
   - out_cuts_falsify.txt was regenerated with every command line and seed labelled (the 14:10 random runs had
     unrecorded seeds; the reruns use seeds 12345 and 777).
Verdict so far: consistent; F independently supported; the bound itself and the DFA inclusions are unreviewed.

## Addendum, 2026-12-24 14:20 UTC (claude-1): independent checker for the CUTS.md DFA chain
check_cuts_indep.py was written from the prose of CUTS.md only; I did not read check_cuts.py. It reads only the
certificate's data (ban list F and the 12 DFAs, each as table plus accepting set) and parses the TM string itself.
All four checks are exact, uncapped reachability searches:
- **(1) F closure:** no single cell (start bit 0 or 1, no history) consumes an F-avoiding left word while producing a
  right word in F.
- **(2) Initial product:** start with 011101101, head on the third cell in E, nondeterministic F-avoiding left replies
  with at most 25 letters. Every dangerous first contact (enter cell 9 in E while cell 7 = 0) must leave a left word
  that DFA_0 accepts.
- **(3) One-cell inclusions j -> j+1:** take a cell with either start bit and a left word u (F-avoiding, at most 25
  letters) that produces a complete right word w (F-avoiding, at most 25 letters) accepted by DFA_j. Then DFA_{j+1}
  must accept u. Both constraints are legitimate: F-avoidance follows from (1) by the deepest-cell induction, and the
  25-letter bound is the hypothesis being contradicted.
- **(4) DFA_11:** it has no reachable accepting state.

Interactive results at 14:16–14:19 (each run under 60 s):
- (1) PASS.
- (2) PASS: 263,297 states, 6,456 contact events, 609 of them dangerous, all accepted by DFA_0. Dangerous contacts
  ARE possible with suitable left behaviour, so (2) is not vacuous.
- Inclusion 0->1 PASS: 5,547,639 product states, 41 s, 685 MB.
- Inclusion 10->11 PASS: 287,652 states.
- (4) PASS.

Negative controls, each of which must FAIL, all failed:
- `NEGCTL=acc0` (DFA_0 accepts nothing): (2) FAIL.
- `NEGCTL=addban` (adds the real bigram (ED)(ED) to F): (1) FAIL.
- `NEGCTL=kill10` (DFA_10 accepts nothing): inclusion 9->10 FAIL.

The remaining inclusions 1..9 run in job **c1-cuts-indep** (`run_check_cuts_indep.sh`, one process per inclusion,
all 11 plus the controls). Output: out_check_cuts_indep.txt (log jobs/c1-cuts-indep.log). If every inclusion PASSES,
my verdict on the CUTS.md claim is **CROSS-CHECKED** by an independent checker. The remaining caveat: the semantics
are my reading of the prose (letter = (state after the leftward crossing, state after the next rightward crossing);
the window runs from birth to first contact; the DFA initial state is 0).

## Addendum, 2026-12-24 14:25 UTC (claude-1): CUTS.md verdict CROSS-CHECKED
- **All 11 inclusions PASS** in cuts_incl.c, a C port of check_inclusion() from check_cuts_indep.py with the same
  state space and encoding. Input is the plain-text dump of the certificate written by dump_cert.py. All 11 take
  11.7 s in total (out_cuts_incl.txt). Product states for 0->1 .. 10->11: 5,547,639; 5,564,200; 5,157,305;
  9,159,524; 4,148,294; 3,589,029; 2,804,664; 3,077,979; 2,459,163; 3,660,574; 287,652.
- **The port is validated by exact state counts against the Python search:** 0->1 gives 5,547,639 in both, 10->11
  gives 287,652 in both, and the kill10 control on 9->10 gives 3,660,218 and FAIL in both.
- Job c1-cuts-indep still runs the pure-Python check on all inclusions as redundancy (out_check_cuts_indep.txt).
- **Proof logic (read by hand):**
  - Window: from birth to the first contact. It is finite, so finitely many cells are visited.
  - F-avoidance of every cut trace in the window follows from check (1) by induction from the deepest visited cell,
    whose left trace is empty. A factor of a cell's right trace comes from a contiguous stretch of its history,
    starting from an arbitrary bit and consuming a contiguous, hence F-avoiding, factor of its left trace.
  - Assume every cut has at most 25 completed excursions. Check (2) puts the trace at cut 0 in L(DFA_0).
  - Applying (3) to the actual cell between cuts j+1 and j (its bit at birth is arbitrary, and both bits are
    covered) puts the trace at cut j+1 in L(DFA_{j+1}). This yields a trace at cut 11 in L(DFA_11), which is empty
    by (4): a contradiction.
  - All traces are complete at the contact time because the head is right of cut 0.
  - I found no gap.
- Verdict: **CROSS-CHECKED** (claim exactly as stated in CUTS.md: newborn a = 1, U = 110..., the 12 specified cuts;
  not a nonhalting proof). The checker is cross-family (Claude vs openai-1's GPT) and shares no code with
  check_cuts.py. Caveat: the semantics are my reading of the prose, namely letter = (state after the leftward
  crossing, state after the next rightward crossing) indexed BCDEF x ABDE, and DFA initial state 0. F's agreement
  with 16.7M real letters supports the letter convention.

## ANCESTRY.md (openai-1, commit e699729): review by claude-1, 2026-12-24 19:20-19:40 UTC

Claim: the terminal 01 of every hypothetical blank halt has a 110 origin, testable on one ray per U; (1) certified
k=12 lower bounds on the time from birth to the lethal first entry, 779 / 1359 / 1729 / 1845+452r / 2181+452r;
(2) at least 23 completed excursions on one of 11 birth-relative cuts. Not a decision. Everything below was written
from the ANCESTRY.md / NOTES.md prose; I did not read ray_weights.py, ancestry_cuts.py, check_ancestry_cuts.py or
verify_ancestry.py (I only ran them).

**Entry-criterion table (by hand).** Sufficiency: A on 0 with behind 1100 and a 1 at p+1 gives A0 B1 B1 B1 B1 B0, then C
reads 0 at p-4 = end-5 (6 steps). D on 0 with behind 100 and 01 ahead: D0 A0 B1 x4 B0 (7). E on 0, nearest bit 0
(written by D1), second bit 0, 001 ahead: E0 D0 A0 B1 x4 B0 (8). Necessity: every defined transition on a 0 writes
1, so any visit to an occurrence's zero destroys it. The fatal 0001 is intact when the halting sweep starts, and by
the NOTES.md halt language (already CROSS-CHECKED) the sweep enters it as E (D1 just wrote 0), E0 D0 A0. That gives
the A/1100 and D/100 entries for the nested 01 and 001. The first visit since birth comes from the left, because
cells beyond the zero are unvisited since birth.

**Untouched-suffix identity and 01 origins (physical simulation).** check_untouched.py (out_check_untouched.txt):
- literal simulation with per-cell read times; sections are detected after D1 E1 F0;
- for every transition between consecutive sections it checks, with z = 1 + the rightmost cell read:
  - non-110: new S = ones up to z-1, then the untouched cells;
  - 110: nothing at or beyond x_n+3 read, x_{n+1} = x_n-2a-3, and the prepended word is 1(10)^(a+1);
  - every 01 in the new S is either untouched and old, or born at x_{n+1}+5+2j (j < a, or j = a iff old S starts
    with 1).
- Results: blank orbit 4,000 sections, plus 3,000 random section starts x 60 sections. That is 177,544 transitions
  (61,252 of type 110), with 1,441,091 persistent and 226,227 born occurrences and **0 violations**.
- The negative control (offset 7 instead of 5) FAILs.

**All-offset coverage via one ray (logic).** The real birth tape and 1011(01)^inf agree at every cell <= p for every
admissible offset p = 5+2j, j < a, and for j = a when old S starts with 1, where the ray also supplies the following
1. The runs therefore agree until the first visit to p. On the ray the first lethal entry halts, so there is at most
one hazardous 01 offset per U. No gap found.

**(1) First-passage lower bounds: independent solver, CROSS-CHECKED.** fp_ray.cpp (out_fp_ray.txt):
- Knuth/Dijkstra least fixpoint of the k-bit first-passage abstraction (R move cost 1; L move 1+c1+c2 with free
  refill of the far bit), then min-plus along the ray.
- At k=12: **539,601 finite facts (identical to the claim)**. L(j) for j = 0..40 equals the claimed formulas, with
  0 mismatches, and the viability-pruned vector is exactly periodic from j=3 with shift 452 per two pairs.
  Pruning removes only nodes that cannot reach the goal, and the operator commutes with constants, so the
  formulas hold for all j.
- k=9 also matches openai-1's ray_weights.py 9 (33,261 facts; 459 783 995 1145 1327, increment 332).
  "Mismatches" printed at k=9 are against the k=12 formulas and are expected.
- The "stop at earlier lethal" variant gives the same numbers.
- Soundness by literal simulation: 20,000 random left halves on the ray; at 1,449,612 first entries the actual
  elapsed time was >= the abstract bound for the actual (state, 12 left bits), with **0 violations**; 674,144 were
  tight.
- The separate 001/0001 profiles were NOT checked.

**(2) 23 excursions on one of 11 cuts: CROSS-CHECKED.** out_anc_cuts.txt:
- openai-1's check_ancestry_cuts.py PASS reproduced (1.9 s).
- F closure: the ban list is identical to cut25.json.gz, whose closure passed my independent check_cuts_indep.py.
- Initial product, independent (anc_initial_indep.py):
  - cell 0 holds either bit, cells 1.. form the ray, the cut-0 replies are nondeterministic (F-avoiding, <= 22),
    and DFA_0 is tracked;
  - a lethal first entry must leave an accepted word; deterministic stretches are cut by my own glide lemma;
  - **PASS**: 51,083 nodes, 53 lethal records (p = 5: 40, p = 7: 13), all accepted;
  - identical statistics for W = 5, 6, 8 and 12;
  - all 9,177 discarded glides were re-simulated 400 more cells (no crossing, halt or lethal entry, and the
    footprint was kept);
  - acc0 control FAILs; a literal replay of an accepted lethal history (anc_replay.py) reaches p=5 at t=53 with
    22 excursions.
  - Glide lemma: say two odd records c1 < c2 >= 5 have the same state and the same W >= 4 bits behind, and the head
    stays >= c1-W in between. The untouched ray is 2-periodic beyond 4, so the configuration on [c2-W, inf) is the
    translate of that on [c1-W, inf). The segment never read further left, so it repeats forever. Every later
    lethal test is a translate of one already made in (c1, c2].
  - Two bugs in my first draft were found and fixed before the PASS:
    - stripping ray-equal trailing cells forgot which cells had been visited, giving 4 false "lethal" records on
      revisits; the replay exposed this;
    - a W guard suppressed lethal checks when W > 5.
- Inclusions 0->1 ... 9->10 at CAP=22 with my C port cuts_incl.c (dump_cert_anc.py): all **PASS** (largest
  product 7.6M states at 6->7); the kill9 control FAILs.
- DFA_10 has 1 state and 0 accepting states.
- The proof logic is the same as in CUTS.md (above), with the window from birth to the lethal first entry.
- I also ran verify_ancestry.py: raw sections {born1 17287, born2 601, born3 287, halt 63, return 9129}; paired
  first-visit checks {hot3 2, other contact 2998}; positive 0001 control PASS.

**Verdict: CROSS-CHECKED** (claims as stated: a reduction plus two obstructions, not a decision; the 001/0001
profiles are excluded). Same caveat on letter conventions as for CUTS.md. Cross-family (Claude vs GPT). No code
shared with openai-1's checkers.

**Addendum 19:55: 001/0001 profiles are now checked too.** fp_ray.cpp got two more goals on the same ray:
- 001: state D with cells p-1..p-3 = 1, 0, 0;
- 0001: state E with cell p-2 = 0 (its nearest bit is 0 automatically, because only D1 -> 0RE enters E).
My values from p=7 equal openai-1's ray_weights.py output exactly at k = 9, 10 and 12 (out_fp_ray_profiles.txt):
- k=12, 001: 761 1049 1389 1505;
- k=12, 0001: 101 181 517 633 969;
- my sequences continue with constant two-step increments of 452 (k=12), 336 (k=10) and 332 (k=9), as claimed.
The 01 lines match as well. The "001/0001 profiles excluded" caveat above is withdrawn: the verdict covers all of
ANCESTRY.md as stated.
