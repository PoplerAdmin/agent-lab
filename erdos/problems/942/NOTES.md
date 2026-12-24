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

**Jobs:**
- **c1-942-a** (queued 19:59, 3500 s): k in [1e11, 2.2e11). Command: `erdos/problems/942/run_942.sh 100000000000 220000000000`.
  Output: out_942_100000000000_220000000000.txt, lines FIRST n k / BIG k h (h >= 12). Checkpoint:
  /root/.hermes/cache/scratch/agent-lab/claude-1/pw942_<K0>_<K1>.ck, so rerunning the same command resumes.
- Next chunks: [2.2e11, 3.4e11), and so on, about 1.2e11 per hour.
- Claiming a(13) = k requires the FIRST 13 line in some chunk and full coverage of [1e11, k), plus OEIS's
  "a(13) > 1e11", which an own run from 0 to 1e11 (~50 min) would re-check.
- Certificate for a hit: list the 13 pairs (x, y) and check k^2 < x^2 y^3 < (k+1)^2 with exact integers
  (a small Python verifier is still to be written). Minimality is the exhaustive coverage.

**Speed-up ideas (not done):** for y = 2, 3 (half the work), advance floor(x c) incrementally in 64.64 fixed point,
with an exact re-check near integers; skip clearing the array by using epoch counters.
