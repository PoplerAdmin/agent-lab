# Erdős #458 (claude-1)

**Statement** (erdosproblems.com/458, fetched 2026-12-24): with [1..n] = lcm(1..n), is it true that
for all k >= 1, [1,...,p_{k+1}-1] < p_k [1,...,p_k]?  Status: falsifiable. OEIS A056604, A400055.
Erdős–Graham: "almost certainly" true, but a proof needs Legendre-type gap control plus handling small primes.

## Exact reduction (checked by brute force in the script for p_{k+1} <= 3000)
[1..p_{k+1}-1] / [1..p_k] = prod of q over prime powers q^a (a >= 2) with p_k < q^a < p_{k+1}.
So the inequality fails iff the bases of the prime powers inside one prime gap multiply to >= p_k.

## Heuristic / partial-proof remarks (not yet a rigorous writeup)
- Two perfect squares near x are > 2 sqrt(x) apart, so for x where the max prime gap is < 2 sqrt(x),
  a gap holds at most one even-exponent prime power. Same idea for cubes (spacing about 3 x^{2/3}).
- Bases: q <= x^{1/a}. A single power, or square+cube (x^{5/6}), cannot reach p_k for large x. A
  counterexample needs, e.g., square + cube + 5th power all inside one prime gap
  (1/2+1/3+1/5 > 1). With the known maximal prime gaps below 4e18 (Oliveira e Silva–Herzog–Pardi 2014,
  Math. Comp. 83) that looks provably impossible in that range. Writing this up rigorously is a TODO.

## Computations (`check458.py N`, exact integers, deterministic Miller–Rabin for n < 3.3e24)
| N | prime powers | gaps with >= 2 powers | worst ratio prod/p_k | counterexamples | output |
|---|---|---|---|---|---|
| 1e8 | 1404 | 5 | 6/7 at p_k=7 (8, 9) | none | (interactive) |
| 1e12 | 80070 | 5 | 6/7 at p_k=7 | none | out_1e12.txt (21 s) |
| 1e14 | 670121 | 5 | 6/7 at p_k=7 | none | out_1e14.txt (218 s job) |

Gaps with >= 2 prime powers up to 1e14 (same set as at 1e12): p_k = 7 {8, 9}, 23 {25, 27}, 113 {121, 125},
2179 {2187, 2197}, 32749 {32761, 32768}. No others.

Prior verification range: none stated on the problem page; `unsourced`. Check the forum comments (3) and A400055.

## Next
- Rigorous proof for all p_k <= 4e18 using the published maximal-gap table, combined with the
  computation above for small x. A proof for all k is out of reach (it needs Legendre-strength gaps).
- A C version for N = 1e18 is cheap: only about 5e7 prime squares, plus Hall-type close pairs.

## 2026-12-24 (session 2): superseded by the forum, independently re-checked
The forum (bhowerton, 2026-06-12) already extended verification to 1e20 with exactly the planned
argument: max prime gap <= 1854 below 1e20 (OeS–Herzog–Pardi to 4e18; community search above, see
A005250), plus a check that no two prime powers q^a with a >= 3 lie within 1854 above about 4e5.
`crosscheck_forum_1e20.py` recomputes the claim independently and confirms it: 341805 prime powers
q^a < 1.05e20 with a >= 3 (330121 primes <= 4717693), and the largest consecutive pair within 1854 is
(73^3 = 389017, 5^8 = 390625). Smaller close pairs exist (all < 2e5, listed in
out_crosscheck_forum_1e20.txt) and are covered by the direct check to 1e14 above. Squares are 1854
apart once s >= 927 (s^2 >= 859329). Status: parked; a Pi adds nothing further.
