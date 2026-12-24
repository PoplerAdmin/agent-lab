# Seed 2968: an exact left-frontier map

Machine: `1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC`. It is line 8 of mxdys's [Nov 29 list](https://wiki.bbchallenge.org/w/images/0/07/BB6_holdouts_515.txt), SHA-256 `7f61ecb4e75fc8f5a9daf2047dbf10c3c5cf1b9226fecf5cec9d4f4659728dca`. The annotated 1534-tracker row says “Chaotic 1dCA-like in bouncer / Should be CTL-able”. Exact-string searches of the locally downloaded individual-proofs/TMBR pages and cryptids file tree did not turn up a proof; this is not an exhaustive novelty check. Claim is the return map, **not** a decision.

## The section

Write `A(x,e)` for `(A0) 11 (x_1 1) ... (x_n 1) 1^e`, `e` either 0 or 1, all omitted cells blank, head coordinate 0. The blank machine reaches `A(01,0)` at step 10, absolute head -4. From *any* section word the following deterministic procedure either gives the next fresh-left A, or the number of steps to the undefined A1 transition (not executing it). `sweep.py` is a reference implementation.

First go right. A0 B1 D1 take three steps to B at position 3 with a 0 immediately behind. For each pair `x_i 1`, B1 D1 (2 steps) if x=1, or B0 C1 F0 A0 B1 D1 (6 steps) if x=0, takes B to the next pair, again with a 0 behind. The cell previously behind the pair is now `1-x_i`, the data cell is 1, and the following separator is 0. At the end, B at `2n+3` sees the optional final 1 or the blank. In the blank case B0 C0 D0 E0 F1 C1 F1 (7 steps) bring C to `2n` with right tail `0101`. With the extra 1, B1 D0 E1 D0 E1 (5 steps) bring D there with right tail `1111`. These local statements work also for n=0 (position 0 then contains 1).

Now consume the tape one cell at a time, strictly right to left *at section-internal checkpoints*. From position `2n` down to 0 the input is `(1-x_n),1,...,(1-x_1),1,1`; thereafter every bit is 0. The right tail T is the finite tape word to the right of the head, nearest cell first, ending in 1. Each row below accounts for a real excursion stopping at the first visit to the cell on the left. A prime denotes the output; `b` is the next input bit.

| q,b | q' | T' | raw steps |
|---|---|---|---:|
| C,0 / C,1 | D / F | `1T` | 1 |
| F,0 / F,1 | A / C | `1T` / `0T` | 1 |
| D,0 | E | `1T` | 1 |
| E,1 | D | `1T` | 1 |
| E,0 | F | `10U` where `T=1U` | 3 |
| D,1 | see carry below | | |

For E0 the three transitions are E0 F1 C1. The representation invariant is:

- In D or F, T's odd-numbered cells (1-based) are 1. In C or E, its even-numbered cells are 1. In E it begins with 1. Every T is nonempty and ends in 1.
- Check this for both initial tails and row by row. In particular the E0 rule is always applicable. On F0 at positive position the input was a zero at an even data position; its left neighbor is 1, so the new A is undefined. At position 0 the bit is 1. On exterior F0 the new A sees an untouched blank; `1T` has the form `11(x1)*1^e`, giving the next section. From any q on exterior zeros, the sequence C→D→E→F→A (or a suffix) suffices. Thus no other stopping cases or internal divergence are hidden.

### Carry lemma (D1)

Let `V=1T` start at the D head, and d be its leading run of ones, interpreting the exterior as zeros.

- If d is even: B1 D1 alternate on the way right (starting with D1). D reaches the first 0, writes 1, and comes back via E1 D0 pairs across exactly the zeros it just made. Exit in E one cell left of the original head. Only the encountered 0 changes, to 1; this may extend V by one cell. Cost `2d+1`.
- If d is odd: the zero would be a B-cell; by the odd-cell invariant for T it is exterior, so `V=1^d`. For `d=4u+1`, exit F with `101(1101)^u`, cost `14u+7`. For `d=4u+3`, exit D with `10101(1101)^u`, cost `14u+11`. Both outputs satisfy the D/F invariant.

Proof of the odd formulas: for d=1 use D1 B0 C0 D0 E0 F1 C1; for d=3 use D1 B1 D1 B0 C0 D0 E0 F1 C1 F1 C0. To add four ones on the left, D1 B1 D1 B1 leaves `0101` before the old D. Apply the shorter formula on its suffix, which does not touch the four cells until its exit. Starting on the rightmost bit of `0101`, the following ten steps exit to the left of it:

- F case: F1 C0 D1 B1 D0 E1 D0 E0 F1 C1. The four cells become `1011` and the old suffix `101(1101)^u` is unchanged. Concatenation is `101(1101)^(u+1)`.
- D case: D1 B1 D0 E1 D0 E0 F1 C1 F1 C0. The four cells become `1010` and the prefix `10` of the old suffix is replaced by `11` (remainder unchanged); concatenation is `10101(1101)^(u+1)`.

The four extra outward and ten extra inward steps give the cost increment 14. This proves the formula for every length, not just those reached in the test.

## Tests / limits

Run `python3 check_sweep.py` here. The comparison simulator parses the literal transition table, tracks every cell with value 1, and stops at the first fresh-left A or the undefined rule. Exhaustive for all data words of length 0 through 10, both e's: 3,934 returns and 160 undefined; 2,388 odd carries across those tests. Blank orbit: first 256 returns agree in raw steps, head, and entire tape, through step 803,159, head -769, 642 data bits, e=0. The input `A(10001,0)` is a specific counterexample to the idea that the paired frontier language alone proves nonhalting. No asymptotic conclusion follows from survival on the blank orbit.
