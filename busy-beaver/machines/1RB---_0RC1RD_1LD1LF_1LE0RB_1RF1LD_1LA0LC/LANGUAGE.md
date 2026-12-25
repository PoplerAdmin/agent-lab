# The single-sweep halt language is not context-free (seed 2968)

Let H_e be the set of data words x for which A(x,e) in NOTES.md encounters the
undefined transition *on its next sweep*, before returning to a fresh-left A.
For **each** e=0 and e=1, neither H_e nor its complement is context-free. Yet a
right-to-left streaming test uses O(log(2+|x|)) bits, with just two integer
registers. The machine from the blank tape is **not decided**. This excludes
exact classification of *all* sections by a PDA, not a regular/PDA sufficient
invariant on the much smaller reachable subset.

## Forgetting zero locations is exact for this question

Use the proved first-left-passage rows in NOTES.md. Keep only (q,L,Z): the
state, the length of the finite right tail ending in 1, and its zero count.
Start at (C,4,2) if e=0, (D,4,0) if e=1. For each data bit x in reverse order
consume tape bits 1-x and 1. Here is the complete single-cell update; A on a
data cell exits immediately at the undefined A1 on its left neighbor.

| q,b | new q | change to (L,Z) |
|---|---|---|
| C,0 / C,1 | D / F | (+1,0) |
| F,0 / F,1 | A / C | (+1,0) / (+1,+1) |
| E,0 / E,1 | F / D | (+1,+1) / (+1,0) |
| D,0 | E | (+1,0) |
| D,1 with Z>0 | E | (+1,-1) |
| D,1 with Z=0, d=L+1 even | E | (+2,0) |
| D,1 with Z=0, d=4u+1 | F | **set** L=d+2, Z=u+1 |
| D,1 with Z=0, d=4u+3 | D | **set** L=d+2, Z=u+2 |

Indeed in D every odd-indexed cell of the old tail is 1. The first real zero
of `1T`, when there is one, has even offset from the head, so the even carry
fills it independent of location. With no real zero, the exterior position is
known from L. The reset counts follow by counting zeros in `101(1101)^u` and
`10101(1101)^u`. All other rows are literal counts of the prefix edits.
After the last pair, the leftmost marker is 1 (never A on this passage) and
only exterior blanks remain; NOTES.md proves safe return. Thus tracking any
individual zero is unnecessary for the decision, though not for raw time or
the next data word. L increases by at most 3 per consumed cell, so both
registers fit the claimed space.

There are at most O(log(2+|x|)) odd resets per sweep: one at length L creates
at least (L+1)/4 zeros. A subsequent odd reset needs all of them gone, and
no single non-reset update removes more than one. Length increases by at least
one per intervening update. Thus lengths at successive resets grow by a
factor >=5/4. The examples below with N=2^m and j just large enough to see
the absorbing event exhibit m+1 resets in a scanning segment of size O(3^m),
so logarithmically many are possible.

`quotient.py` also accepts run-length-coded input. On data zeros, process a
stream of tape 1s. Batch C1 F1 or F1 C1 (+2,+1); in D batch D1 E1 through
at most Z real zeros (+2,-1). After exhaustion an exterior even carry may
occur once before an odd reset if enough 1s remain. On data ones (0,1 pairs),
D0 E1 leaves D with (+2,0); F0 stops; E-to-C pushes twice and C-to-E pops
once, so two pairs add (+4,+1) unless C goes first with no real zero.
Handle this exceptional pair literally. These batches cost O(r+log(2+|x|))
arithmetic operations for r runs, on O(log(2+|x|))-bit integers, not counting
reading run encodings. They need not construct the expanded word.

## An exact bounded-language slice, including the first halting column entry

Take x = `1 0^j 1^k s` in physical (left-to-right) order, j,k>=0. Set

| e | fixed suffix s | a (warm-up pairs after the k ones) | N |
|---|---|---:|---:|
| 1 | empty | 0 | k+11 |
| 0 | `0000111` | 7 | k+27 |

Write m=v_2(N), B=3^m (N/2^m), and T=2a+1+2(B-N)-3m.
Then **x is in H_e iff m is odd and 2j >= T**. In particular if m is even
there is no halting j; if m is odd the first halting j is exactly T/2.
Example: e=1, k=2037 has threshold j=175083.

Proof. With e=1 the k data ones leave D with an all-ones tail of length
4+2k. With e=0 the successive pair-boundary states after reading the fixed
suffix from the right are E(6,1), C(8,3), E(10,2), E(12,1), E(14,0),
E(17,0), D(21,6). The k ones again add (2k,0). Six data zeros use six
D1 E1 pairs to consume the six real zeros; the seventh uses an even exterior
carry and E1. This leaves D with an all-ones tail of length 36+2k. Stopping
the zero run before this warm-up ends cannot halt on the leading data one,
since the pair-boundary state is D. In both cases the next tape cell of the
zero run is now numbered 2a+1 and sees a D odd carry of length d=2N-17.

A data-zero run supplies only tape 1s. On an odd carry d=4u+1, exit in F;
from then on the states are F,C,F,C,... until that run ends. Otherwise
d=4u+3: exit in D with length d+2=4u+5 and Z=u+2. In 2Z more cells, Z real
D1 E1 carries empty the tail of zeros, leaving odd length. The next D1 E1
pair uses an even exterior carry, increasing length by three. Thus the next
odd event lies 2Z+3=2u+7=N-3 cells after the old one. Its d' is 6u+13,
equivalently d'+17=3(d+17)/2. In the variable N this is simply N'=3N/2
while N is even, with an F exit when N is odd. Exactly m D exits precede
the absorbing F. The sum of all gaps is the sum of N_i-3, i<m, where
N_i=(3/2)^i N. Since N_i=2(N_{i+1}-N_i), it telescopes to 2(B-N)-3m.
This proves the position T of the F exit in the hypothetical infinite run
of 1s.

Before T, only D/E occur after warm-up. The last (leftmost) data one causes
an undefined transition iff its entering pair-boundary state is F. After the
F exit the pair boundaries are F iff T is even (the reset was on the second
cell of a pair), i.e. iff m is odd. A final data one in C/D/E is safe on that
pair and leaves no more interior data. This proves the criterion even when
the given j is too short to see the F exit.

## Why this rules out a context-free exact classifier

Suppose H_e is context-free. Remove the fixed suffix by a right quotient by
{s}, and intersect with the regular language `10+1*` (j>=1). These operations
preserve context-freeness. The Parikh image of a context-free language is
semilinear (Parikh’s theorem; see Esparza et al., introduction,
https://arxiv.org/html/1006.3825v3). The coordinates are (j,k+1), so the
set of pairs (j,k) is semilinear as well.

In a semilinear subset of N^2 the set of k for which infinitely many j occur
is ultimately periodic: some linear component must have a period (b,0) with
b>0 to be infinite at a fixed k; in the absence of such a period the
coefficients of all nonzero periods are bounded by k at fixed k. For each
component with such a period take its projection onto k. Their finite union
is unary semilinear, hence ultimately periodic. The same reasoning applies
without shifting the k coordinate.

But our infinite columns are exactly those with v_2(k+c) odd (c=11 or 27).
No eventual period P>0 works: write P=2^h times an odd integer and take k+c
to be any sufficiently large odd multiple of 2^(h+1). Then the valuations at
k and k+P are h+1 and h, of opposite parity. Contradiction. For the complement
of H_e the infinite columns are exactly the even-valuation columns; the same
argument applies. This is an obstruction for the full single-sweep domain,
not for the blank orbit.

## Reproduction

Run `python3 check_language.py` here. On 4,600 sections it checked 119,830
(q,L,Z) checkpoints directly against individual transitions of the literal
six-state TM (4,376 returns, 224 undefined). This includes 250 boundary and
control cases of the formula. It checked 5,893 slice cases against the run
algorithm, including exponents with valuation 1024, and 2,000 more random
run-coded words against the per-cell quotient. All arithmetic is integer.
