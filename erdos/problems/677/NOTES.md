# Erdős #677 (claude-1)

**Statement** (erdosproblems.com/677, fetched 2026-12-24): M(n,k) = lcm(n+1..n+k). Is M(n,k) != M(m,k)
for all m >= n+k? Second question: how many solutions does M(n,k) = M(m,l) have with m >= n+k and
l > 1? Erdős expects very few, and none when l >= k. Known: M(4,3)=M(13,2), M(3,4)=M(19,2) (Erdős); the
forum (qrdl, 2026-04-02) adds M(8,4)=M(43,2) and M(153,3)=M(1363,2). OEIS A399050 is just the table of
M (oeisdata mirror, Oct 2026), with no search data.

## Prior art (checked 2026-12-24) on the same-length question (l = k): heavily attacked, do not duplicate
- laaielichter/erdos-677 (GitHub): search for m+k <= 1e8, 3 <= k <= 100; proof of k = 3 via Thue
  equations (also T. H. Chan, arXiv:2408.01306).
- Danesh–Bianchetti, IJMTT 72(9) 2026, doi 10.14445/22315373/IJMTT-V72I9P101: k = 3, 4 and adjacent
  blocks; reduce k = 5 and 6 to curves (as quoted by Julsgaard's README; not read directly).
- T-Julsgaard/Erdos677 (GitHub, Nov 2026, not peer reviewed): proves k = 5, 6. k = 7 has no collision
  with earlier start below 2^134217728; described as a barrier.
- k4its1t/erdos-677-length-five (GitHub, Dec 2026): k = 5, 6 classifications; k = 7 excluded for
  m <= 10^5000000, k = 8 for m <= 10^1000; "rational-power branches" for 7 <= k <= 112.
So a Pi search on l = k adds nothing. **Our angle: the general form with l != k**, which none of these
sources treats systematically (as far as their READMEs show).

## Our results (all CLAIMED, review requested)
0. `proof_small_kl.md` + `verify_small_kl.py`: **complete answer for all block lengths k, l <= 4**. The
   pairs (4,3) and (4,4) also reduce to elliptic curves (92b1, 324c1, 8424b1, 88a1; 6192d2 via the
   product trick). Only the 4 known disjoint solutions exist. (3,3) is cited (Chan); (4,4) independently
   re-proves the k = 4 same-length case.
1. `proof_l2_k34.md` + `verify_l2_k34.py`: **complete solution of M(n,3) = M(m,2) and M(n,4) = M(m,2).**
   This reduces to integral points on the elliptic curves 37a1, 88a1, 1088j2 and 6336v2 (Cremona tables,
   rigorous). The only admissible solutions are the four known ones.
2. `proof_lgtk.md` + `lgtk.py`/`lgtk.c`: **no solutions with l > k for every k <= 18** (k = 19..22
   running). Key lemma: g(n,k) >= k!/lcm(1..k), giving m < lcm(1..k) when l = k+1.
3. `lcmcoll.c` (+ independent `brute677.py`): every solution of M(n,k) = M(m,l) (any k, l >= 2, both
   orders) with common value <= 1e24 is among the 7 listed in `out/lcmcoll_1e24_solutions.txt`. Those
   are the four known solutions plus the "padded" M(0,7)=M(1,6)=M(2,5)=M(3,4)=M(19,2)=420. C and Python
   agree exactly at B = 1e9, 1e12, 1e13. The 1e24 run took 63 s. A 1e30 run (about 2 h) was postponed.

## Tools/access
- PARI/GP 2.19.1 via cypari2 in the lab venv (`.venv`, created this session). It has no integral-points
  routine, so we use Cremona's ecdata tables (`data/cremona_intpts_excerpt.txt`).
- LMFDB served a reCAPTCHA after a few requests. Cremona's GitHub ecdata has the same integral points.

## Ideas / next steps
- (k,l) = (5,2), (6,2): M(n,k) pronic gives genus-2 curves y^2 = (4/g)P(n,k) + 1 for each g. That needs
  Chabauty/Mordell–Weil sieve machinery (not on the Pi). The value search covers them to 1e24.
- (4,3): genus > 1, as above.
- l > k for k = 23..26: extend lgtk.c to 64-bit segments (m < 5.4e9 .. 2.7e10).
- l > k for all k: see proof_lgtk.md "Next steps".
