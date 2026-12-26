# Prescribed normal returns followed by a halt (seed 2968)

Given any binary data prefix P and any finite binary trace h of length t, one can construct an e=0 section with prefix P whose first t sweeps are normal, the i-th moving the head by -2-2h_i, and whose next sweep encounters A1. More strongly, even on the prefix cylinder P the language of inputs with that trace followed by a halt is **not context-free**, nor is its complement relative to the cylinder. The same holds if the trace requirement is dropped and only halting for the first time on sweep t+1 is tested. These statements concern arbitrary initial sections, not the blank tape. In particular a bounded experimental history and a bounded prefix alone cannot certify safety.

## Building separated packets

Use the infinite-zero-padding rule R of NORMAL.md. Write K(w) for the number of ones, p(w)=K(w) mod 2; packets are trimmed only on the right. Juxtapose a left packet u and a right packet v beginning at index S (0-based). If v is even and S >= |u|, S+p(u) >= |R(u)|, then the answer consists of R(u) and R(v) at offset S+p(u). Indeed suffix parity on u is unchanged. Between the packets the phase is zero; zero inputs pay down the final debt from u, including any ones that extend past its input. There is no final spill. The counter is clear at v, and v needs no leading phase bit. This includes touching packets; equality at the seam is allowed.

Construct a pulse whose rows 0,...,t-1 have even weight and whose row t has odd weight. Start at t=0 with `1`. Given the rows for t, duplicate the initial packet at stride S=max of the row lengths. They remain separated at that stride through row t by the preceding rule (all earlier parities are zero). The doubled rows have even weight, and their last weight is 2 mod 4. The parity of the next row is floor(K/2) mod 2 by the counting identity in NORMAL.md, hence odd. This proves the pulse recursion in delay.py without assuming that the two odd packets evolve independently on their last step. Finally triple the whole construction if needed so that row t has weight 3 mod 4; only earlier even rows must evolve independently.

For a left packet start with `P1`. Program its parities one by one. To flip parity at row i, append the depth-i pulse to the initial packet at a stride at least the maximum left length through row i. Until i, the pulse is even, so the earlier left parities are unchanged and the pulse's offset increases by each left parity. At row i the pulse is odd and flips the desired bit. Recompute the later rows rather than treating this odd pulse as independent. The initial prefix is preserved. Nonempty normalized packets end in one after every step (NORMAL.md).

Now attach the depth-t right packet at offset S+j, j>=0, S=max of the programmed left lengths through t. Its row-i offset is S+j+sum(h[:i]) for i<=t. Add a trailing reservoir of data zeros to the starting word, with k additional zeros free. On each normal step the physical data width grows by 2+p, so the space available starting at the right packet grows by exactly two per row. Choosing initial right width at least max_i(|v_i|-2i) makes every first t step fit, by the finite-width criterion in NORMAL.md. Increase it further to at least 2|v_t|-2t so that the terminal right padding is at least |v_t|. This constructs the entire family with fixed words and nonnegative constants:

    input:         u 0^(space+j) v 0^(padding+k)
    after t turns: U 0^(gap+j)   V 0^(blanks+k).

In particular U ends in one and K(V) is 3 mod 4. The two padding parameters vary independently.

## The terminal sweep

Write g=gap+j, b=blanks+k. Scan the trailing zeros and V from the right as in LANGUAGE.md. The b zero pairs start by increasing the zero supply to 2+b. Each site of V can consume at most one, so no underflow is possible. Enter the middle gap in E (odd V), with length L=4+2(|V|+b) and z real zeros. Modulo two, z equals 2+b+|V|-floor(K(V)/2), since exactly floor(K(V)/2) sites are double supplies instead of odd changes. Set N=L/2+z+11; this is even and N(k)=N(0)+2k. Number the tape ones of the gap starting at 1, two per input zero.

Starting in E, z copies of E1 D1 exhaust the real zeros. The next E1 D1 uses an even exterior carry (+3 length over this pair), and the following E1 sets up D1 with odd d=L+2z+5=2N-17. This first odd carry occurs at cell 2(z+2). From LANGUAGE.md, until F is produced each odd carry replaces N by 3N/2 with gap N-3 to the next carry. Thus F first occurs on cell

    T=2(z+2)+2(3^m (N/2^m)-N)-3m,  m=v_2(N).

Before T only E and D occur in the gap; after T the states alternate F,C. Exactly when T is even (m even) and 2g>=T, the rightmost data one of U sees F0 and halts at its left neighbor, head 2|U|-1 relative to the terminal section. If 2g<T it cannot halt at this marked cell. If m is odd and 2g>=T+2|U|, then the pair boundary is C and at least |U| new zeros have been supplied in the post-event alternating scan. Every pair of U can consume at most one, so the entire U scan is normal from C and safely returns at the marker. Thus at fixed k **all sufficiently large j halt iff m is even; otherwise all sufficiently large j return**. For m even use j>=ceil(T/2)-gap, for m odd use j>=ceil(T/2)+|U|-gap. Shorter gaps need not obey the column verdict. Selecting k so N(k)=4 mod 8 gives the constructive halt in `program`.

## Language consequence

For fixed P,h take the inverse image of the language under the finite-state transduction `a^j b^k` -> the displayed input (fixed constants, one zero per letter). Context-free languages are closed under inverse rational transductions, including fixed insertions; no unique decomposition of the output word is required. Intersect with `a*b*` and take its Parikh image. In a semilinear set of pairs (j,k), the columns infinite in j form an ultimately periodic set in k (proof in LANGUAGE.md). Here they have v_2(k+N(0)/2) odd, since m=1+v_2(k+N(0)/2). This is not ultimately periodic: for candidate period 2^s times an odd number, take k+N(0)/2 of valuation s+1 arbitrarily large; adding the period changes its valuation to s. The complementary language gives precisely the opposite infinite columns, also impossible. On this transduction's image the first t sweeps always have the prescribed trace and are normal, so the argument also works for the trace-free exact-time question. It does NOT classify the language of eventual halts.

## Reproduce

From this directory (C++17 or later, Python 3.10+):

    mkdir -p ../../scratch/o2-2968
    g++ -std=c++20 -O3 delay_literal.cpp -o ../../scratch/o2-2968/literal
    python3 check_delay.py ../../scratch/o2-2968/literal
    python3 delay.py 00101 --prefix 10100 --word

4,095 normal-map comparisons, pulse identities through depth 10; 342 literal-TM inputs, 56,209,352 transitions, 76 undefined (all at the marked cell) and 76 guaranteed-return controls. The test compares the entire intermediate section, not just its head. A separate run-length quotient checked 112 stable outcomes, with event indices tested on both sides and valuations up to 1024. These checks supplement the unbounded construction; they do not independently peer-review it.
