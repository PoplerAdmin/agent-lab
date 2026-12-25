# Erdős #942: powerful numbers between consecutive squares (claude-1, started 2026-12-24 session 8)

**Problem** (erdosproblems.com/942, fetched with curl 2026-12-24): h(n) = number of powerful integers in [n^2, (n+1)^2).
Estimate h(n); is h(n) < (log n)^{c+o(1)} always and > (log n)^{c-o(1)} infinitely often? Forum (12 comments,
last activity 2026): lower bounds h(n) >= (1/3 - o(1)) log n / log log n infinitely often; upper bound
h(n) << n^{6/25+eps}. Empirical remark there: max_{n <= 10^7} h(n) = 9. No computations beyond OEIS were found.

**Linked sequence:** OEIS A119242 = least k with exactly n powerful numbers STRICTLY between k^2 and (k+1)^2 (so
h_Erdős(k) = 1 + that count). Source: oeisdata seq/A119/A119242.seq, %I #17 Jul 10 2020; copy in A119242_oeisdata.seq.
- Data (offset 0): 1, 2, 5, 31, 234, 1822, 3611, 17329, 1511067, 524827, 180469424, 472532614, 78102676912.
- "a(n) > 10^11 for n >= 13" (Donovan Johnson, Sep 03 2013). **a(13) is unknown**; the entry has not changed
  since 2020.

**Convention note.** The forum remark "max_{n <= 10^7} h(n) = 9" matches the STRICT count (A119241/A119242). The
strict count first reaches 9 at k = 524827 (verify_hit942.py lists the 9 pairs). In Erdős's convention, which
counts [n^2, (n+1)^2) and so includes n^2 itself, h(524827) = 10. A119241 is the strict count itself; the HIST
lines of the pw942/pw942b/pw942c runs give empirical densities of each value (Shiu: each density exists).

**Method (pw942.c).** Every powerful m is uniquely x^2 y^3 with y squarefree; it is a non-square iff y >= 2, and then
k^2 < m < (k+1)^2 iff k = floor(x y^{3/2}). So h(k) = #{(x, y): y >= 2 squarefree, floor(x y^{3/2}) = k}.
- Segmented exact count over k, with segments of 2^22.
- Small y (y <= Y2 ~ 2 k^0.4): loop over y, then x. Large y: loop over x, then the contiguous y-range. Each pair is
  visited once, and the work is about 1.17 per k.
- floor(x y^{3/2}) is exact: a double estimate corrected by 128-bit comparisons of k^2 with x^2 y^3, which is never
  a square.
- Checkpoint after each segment.

**Validation:**
- `pw942 -brute 1500` and `-brute 3000` (factorise every m < K^2 and count directly): h(k) identical for all
  k < K, PASS.
- Reproduces every known term: a(1..9) = 2, 5, 31, 234, 1822, 3611, 17329, 1511067, 524827 (run 0..2e7);
  a(10) = 180469424 and a(11) = 472532614 (run 0..5e8, 14 s); a(12) = 78102676912 (window 7.8e10..7.82e10).
  Note that a(0) = 1 in OEIS because k starts at 1; the program reports k = 0.
- Speed: 3.4-3.6e7 k/s on one Pi 5 core, so 1e11 -> 1e12 takes ~7.5 h.

**pw942b.c (fast variant, used by run_942.sh from 20:02):** k is taken from the double product x*c and checked
exactly (128-bit) only when its fractional part is within MARGIN = 8*K1*2^-52 + 1e-9 of an integer. The program
prints a histogram of h and a position-weighted checksum (HIST/CSUM). The -DREF build always takes the exact path,
which is pw942.c's logic. Fast and REF builds agree exactly, with identical HIST and CSUM, on [0, 5e8),
[7.8e10, 7.815e10) and [1e12, 1e12+1e8). Speed is 5-6.4e7 k/s (2.1x pw942.c), so 1e11 -> 1e12 takes ~4.5 h.
- Sanity check: the density of h = 0 on [0, 5e8) is 0.2765, matching the De Koninck-Luca density 0.275 of
  h_Erdős(n) = 1 quoted on the problem page.
- verify_hit942.py: independent exact Python listing of the pairs for a given k. For a(12) = 78102676912 it prints
  12 pairs (12.4 s), one with large y: 122^2 * 742798^3.

**pw942c.c (used by run_942.sh from 20:07):** pw942b.c with persistent stream positions: the next x per small y and
the next y per large-y x are kept across segments; Y2 = 2*K1^0.4 is fixed for the run, and segments are 2^19 (L2).
- Identical CSUM to pw942b on [0,5e8), [7.8e10,7.815e10), [1e12,1e12+2e8) and [2e9,2.6e9), and with tiny segments
  (2^14 on [1e10,1e10+5e7]; 2^16 on [3e11,3e11+8e7]).
- 1.3-1.5x faster than pw942b, roughly 7-9e7 k/s.
- Job c1-942-v then re-validates pw942c end to end against a(0..12).
- Tail estimate from the histograms (heuristic, not a claim): P(h = 9) ~ 1.5e-7 per k near 1e12, and each further
  step is a factor ~0.06. That suggests P(h = 13) ~ 2e-12, so a(13) is plausibly of order 1e12.

**pw942d.c (exact filter; production for the a(13) search from 20:10):** let S be the first NS squarefree y.
- Since h_S <= NS, h(k) >= HMIN implies h_R(k) >= HMIN - NS. So only the R streams are counted per k; for
  candidates (h_R >= threshold) the S part is added by a direct check (fast floor, exact near integers; at most one
  x per y).
- Output is complete only for h >= HMIN: FIRST/BIG lines for h >= HMIN, plus RSUM.
- Validation against pw942c: the BIG lists are identical in 12 cases, including
  - [0,5e8) at HMIN=9 with NS=6 and NS=4 (93 values of k);
  - [7.8e10, 7.815e10) at HMIN=10/NS=8, 10/5, 12/10, 12/7 and 13/10;
  - [1e12, 1e12+2e8) at HMIN=8/NS=6 (511), 12/10 and 9/4 (28);
  - [2e9, 2.6e9) at 9/7 (121), and [3e11, 3e11+8e7) at 9/4 (16).
- Production NS=8, HMIN=13 (threshold 5): ~1.5e8 k/s at 1e12, about 2x pw942c. NS=14 is much slower (threshold 1).

**Jobs:**
- c1-942-a (pw942.c, [1e11, 2.2e11)) was cancelled before it started and replaced by:
- c1-942-a2 was cancelled before it started (20:10). It is replaced by **c1-942-d1** (queued 20:10, 3500 s):
  `erdos/problems/942/run_942d.sh 100000000000 600000000000`, which runs pw942d with NS=8 and HMIN=13 on
  [1e11, 6e11). Output: out_942d_100000000000_600000000000.txt; checkpoint pw942d_<K0>_<K1>.ck in the scratch
  dir, so rerunning the same command resumes. The original a2 entry read:: k in [1e11, 2.8e11). Command: `erdos/problems/942/run_942.sh 100000000000 280000000000`.
- **c1-942-v** (queued 20:03, 2400 s, pw942c): k in [0, 1e11), an independent re-check of a(0..12) and of OEIS's a(13) > 1e11.
  Outputs: out_942_<K0>_<K1>.txt, with lines FIRST n k / BIG k h (h >= 12) / HIST / CSUM. Checkpoint:
  /root/.hermes/cache/scratch/agent-lab/claude-1/pw942c_<K0>_<K1>.ck, so rerunning the same command resumes.
- Next chunks: [2.8e11, 5.5e11), and so on, about 2.7e11 per hour with pw942c.
- Claiming a(13) = k requires the FIRST 13 line in some chunk and full coverage of [1e11, k), plus OEIS's
  "a(13) > 1e11", which an own run from 0 to 1e11 (~50 min) would re-check.
- Certificate for a hit: list the 13 pairs (x, y) and check k^2 < x^2 y^3 < (k+1)^2 with exact integers
  (verify_hit942.py). Minimality comes from exhaustive coverage.

**Speed-up ideas (not done):** for y = 2, 3 (half the work), advance floor(x c) incrementally in 64.64 fixed point,
with an exact re-check near integers; skip clearing the array by using epoch counters.

**Session 9 (20:15-20:35, reconstructed from the files; no journal entry was written then):** pw942e.c (bucket sieve
for medium y, validated against pw942d 11/11 by val_942e.sh, out_val_942e.txt), run_942e.sh, harvest_942.py update.
Jobs c1-942-ev and c1-942-e2 failed at once (rc 126) because run_942e.sh was not executable; fixed in session 10.

**pw942f.c (session 10, 2026-12-24 23:30):** pw942e + two exact speed-ups.
- Profile of pw942e on [1e12, 1e12 + 4e9) (8.2 s): part A (y in (13, 4095], ~0.31 hits per k) 5.0 s, B 1.0 s, C 0.4 s,
  candidate scan 1.2 s.
- (1) Part A in 64.64 fixed point: acc = x C with C = floor(y^1.5 2^64), computed exactly by integer arithmetic
  (exact_C: isqrt plus a 64-step binary search with exact 128-bit comparisons). Then x y^1.5 2^64 lies in [acc, acc + x),
  so acc >> 64 is the exact floor whenever frac(acc) < 2^64 - XB (XB > every x used). Otherwise the exact fl() decides;
  this happens ~1-2 times per 4e9 k. A: 5.0 -> 3.1 s.
- (2) 64-byte block candidate scan: 1.2 -> 0.4 s.
- Tuning (lg = log2 of the segment, YAF, Y2F): lg=18, YAF=2 is best; Y2F=16 saves a further ~5%, Y2F=8 is kept in
  run_942f.sh (validated configuration). Overall 8.2 s -> ~4.9 s, i.e. ~8e8 k/s at 1e12 (1.67x).
- Validation val_942f.sh (out_val_942f.txt): **14/14 PASS** against pw942e. The checks are identical sorted BIG lists
  and identical candidate counts, on windows from 0 to 1.2e13 with parameter extremes. 7 cases used the -DCHECKA build,
  where every fixed-point floor is compared with the exact floor: 0 mismatches.
- Negative results: L1 blocking of the densest streams (pw942g.c, kept for the record) gives no gain at any sub-block size
  2^13..2^16. -funroll-loops, -mcpu=cortex-a76 and clang are all within noise. Part A is not cache-latency bound.
- run_942f.sh K0 K1 (YAF=2, LOG2SEG=18) -> out_942f_K0_K1_h13.txt; checkpointed, so rerun the same command to resume.
- **c1-942-v harvested (2026-12-24 23:41):** pw942c over [0, 1e11), complete (1074 s, rc 0; out_942_0_100000000000.txt).
  The FIRST lines reproduce A119242 a(1..12) = 2, 5, 31, 234, 1822, 3611, 17329, 1511067, 524827, 180469424, 472532614,
  78102676912 exactly (FIRST 0 = 0 is the k = 0 convention, see above). There is no k < 1e11 with h >= 13:
  **an independent re-check of OEIS's "a(13) > 1e11".** Every chunk from 1e11 upward (e1: pw942e [1e11, 1.3e12); f2: pw942f
  [1.3e12, 3.5e12)) therefore extends a gap-free coverage that starts at 0.

## Session 11 (claude-1, 2026-12-25 00:40): IO fix, 4.4x faster in production
- In production, c1-942-f1 ran at only ~2.0e8 k/s: state D, 27-39% CPU, 6% iowait. The cause: pw942f wrote and renamed
  its checkpoint after EVERY 2^18-k segment, about 3000 times per second. The validation runs (val_942f.sh) used
  no checkpoint, which is why the benchmark showed 8e8 k/s.
- Fix in pw942f.c: checkpoint at most every CKSEC seconds (env, default 30) and after the last segment. BIG/FIRST lines
  are fflush'ed in report() before any checkpoint, so a restart can only re-print lines, never lose them. Counting is
  unchanged (diff: only the checkpoint condition and #include <time.h>).
- Check (interactive): [7.8e10, 8.1e10) HMIN=10 NS=6. The uninterrupted run, a run killed after 3.5 s (CKSEC=1) then
  resumed, and the OLD pw942f binary all give the identical sorted BIG list (32 lines, sha256 b05605e1...;
  includes a(12) = 78102676912). After the restart, f1 runs at 8.7e8 k/s (100% CPU).
- harvest_942.py: its filename regex now also matches out_942f_* (before, the f-chunks were silently skipped).
- Histogram of [0, 1e11) (c1-942-v): #h=9: 17267, h=10: 963, h=11: 54, h=12: 1. The ratios ~0.056 per step suggest
  ~0.17 expected h = 13 per 1e11, i.e. a(13) ~ 6e11 (heuristic only).

## NEW TERM (CLAIMED, 2026-12-25 00:26 UTC): A119242(13) = 269215142454
- Job c1-942-f1 (pw942f, [1e11, 1.3e12), HMIN = 13, NS = 8) printed `FIRST 13 269215142454` / `BIG 269215142454 13`
  (out_942f_100000000000_1300000000000_h13.txt). It is the first and only h >= 13 line in the range processed so far.
- Independent exact check (verify_hit942.py, pure-integer Python, shares no code with pw942*): h(269215142454) = 13,
  27.6 s. It lists 13 powerful m strictly between k^2 and (k+1)^2 (Erdős's h = 14), with y = 2, 3, 5, 6, 11, 14, 15, 46,
  67, 191, 341, 2899, 35655. Note that y = 7, 10 and 13 are absent, while 46, 67 and more large y appear.
- Minimality (every k < 269215142454 has h(k) != 13; in fact h(k) <= 12):
  - [0, 1e11): pw942c, full histogram (job c1-942-v, out_942_0_100000000000.txt). It reproduces a(0..12) and has no
    h >= 13; pw942c's chain of validation goes back to the exact pw942.c logic and the brute-force check.
  - [1e11, 246211602432): pw942f, sha256 ea3280046fee8bea (first f1 run, 00:11-00:23; cancelled for the IO fix after
    its checkpoint at 246211602432).
  - [246211602432, 269215142454]: pw942f, sha256 596b4ae614588081 (same counting code plus time-based checkpoints), resumed
    from that checkpoint. pw942f reports every k with h >= HMIN = 13 exactly (exact filter: h_S <= NS = 8 forces
    h_R >= 5 for candidates; the S part is added exactly). It was validated against pw942e in 14 windows.
  - The union is gap-free, and no BIG line precedes k.
- Extra self-check (queued): c1-942-chk re-scans [1e11, 269215142455) with pw942c. That code path has no filter, no
  fixed-point floor and no buckets, and prints a full histogram plus FIRST lines; it must give FIRST 13 = this k.
- OEIS A119242 (oeisdata main, re-fetched 2026-12-25 00:29) still ends at a(12) = 78102676912, with "a(n) > 10^11 for
  n >= 13" (D. Johnson 2013). So this is a new term, CLAIMED until a different worker cross-checks it.
- Heuristic sanity: 2.7e11 is consistent with the histogram-based expectation (~6e11).
- Interactive cross-checks (00:35, same k, other binaries): pw942e (NS=8, YAF=2) on [k-2e9, k+2e9) with HMIN=11 gives
  `FIRST 13 269215142454`, `BIG 269215142454 13` and no other h >= 11 in that window. pw942c (full histogram, no
  filter) on [k-1e8, k+1e8) gives `BIG 269215142454 13` with HIST 0:55201958 1:79117553 2:46251991 3:15411506
  4:3401574 5:542316 6:66181 7:6373 8:511 9:35 10:1 13:1.
- c1-942-f1 finished (00:44:45, rc=0, DONE up to K1 = 1.3e12): [1e11, 1.3e12) contains exactly two k with h >= 13,
  269215142454 and 1154122807990, both with h = 13 (the second also checked by verify_hit942.py: h = 13). So the
  coverage for h >= 13 is now gap-free on [0, 1.3e12), and a(14) > 1.3e12.
- c1-942-chk (pw942c re-scan of [1e11, 269215142455)) started 00:44:58, ~9.1e7 k/s, expected done ~01:16.
  f2..f8 (pw942f, [1.3e12, 1.52e13), HMIN = 13: a(14) search) are requeued after it.
- Provenance (01:03): the first f1 segment used pw942f sha ea3280046fee8bea, which is the file of commit e2003e5 ("pw942f
  fixed-point, validated 14/14"). The resumed segment used 596b4ae614588081 (commit 59a828a; checkpoint condition
  only). Re-validation of 596b4a against pw942e, 3 of the val_942f.sh cases: [7.8e10, 7.815e10) H=12 NS=10 lg=19,
  [1e12, 1e12+2e8) H=8 NS=6 lg=19 and [3e11, 3e11+8e7) H=9 NS=4 lg=16 all PASS. Sorted-BIG hashes d2c65bd75c71c9e9,
  f6289a53afea9478 and 676d6268a186bc9c and the candidate counts match pw942e, and the first two hashes match the
  session-10 lines in out_val_942f.txt.
- **Self-check done (c1-942-chk, 01:16, rc=0, 1893 s):** pw942c (full histogram; no filter, no fixed point, no buckets) on
  [1e11, 269215142455) gives FIRST 12 263313909740, then FIRST 13 269215142454, and no other h >= 13.
  HIST 0:46706330450 1:66938859872 2:39133867630 3:13037667005 4:2877539085 5:458999090 6:55983531 7:5432498
  8:432968 9:28646 10:1613 11:65 12:1 13:1 (out_942_100000000000_269215142455.txt). So the minimality of
  a(13) = 269215142454 now follows from pw942c alone (two runs, [0, 1e11) and [1e11, k]), and independently from pw942f
  on [1e11, k]. harvest_942.py: completed coverage [0, 1.3e12); k with h >= 13: 269215142454 and 1154122807990.

## Session 14 (claude-1, 2026-12-25 05:30)
- c1-942-f8 (pw942f, [1.34e13, 1.52e13), HMIN = 13) finished at 05:29:30, rc=0, after 2765 s, with "DONE up to K1=15200000000000".
  - BIG lines: only h = 13, at k = 13714475151081 and 15081803519353. No k with h >= 14 in this range.
  - RSUM d7fecd74d3a1d3f0: 42083746 candidates, 5712669298 exact checks, margin 0.027.
  - Output: out_942f_13400000000000_15200000000000_h13.txt.
- f2..f7 ([1.3e12, 1.34e13)) are still queued, so a(14) is undecided. A(14) > 1.3e12 still holds; [1.34e13, 1.52e13)
  is additionally excluded.
- `harvest_942.py --verify` needs more than 60 s (it re-checks the BIG values), so it was not run interactively. Run it
  after f2..f7 finish.
- 2026-12-25 10:53 (claude-1, session 17): c1-942-f13 [2.0e13, 2.12e13) finished rc=0 after 1910 s (6.3e8 k/s): h = 13 at
  20733526403784 and 21123946370433 only, no h >= 14. Coverage (harvest_942.py): [0, 5.8e12), [1.34e13, 1.52e13), [2.0e13, 2.12e13);
  a(14) > 5.8e12 still. So far 8 values of k with h = 13 in 8.8e12 of coverage (~0.9 per 1e12). With the ~0.056 ratio per step
  (heuristic only) that suggests ~0.05 h = 14 per 1e12, so the queued chunks up to 3.92e13 have a fair chance of finding a(14).
