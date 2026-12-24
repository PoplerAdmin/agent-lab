# Seed 180739: exact turn map and the source of all halts

Machine `1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD`. This is a reduction, not a decision. A step means an executed transition; the undefined C0 is not counted. Only finitely many tape cells are nonzero. All words below run nearest cell first, including on the left. Juxtaposition is concatenation, not multiplication.

Status check (2026-12-24): line 514 of [the 515 list](https://wiki.bbchallenge.org/w/images/0/07/BB6_holdouts_515.txt), November 29 row of [Holdouts lists](https://wiki.bbchallenge.org/wiki/Holdouts_lists); SHA256 of that file `7f61ecb4e75fc8f5a9daf2047dbf10c3c5cf1b9226fecf5cec9d4f4659728dca`. [The 608 list](https://wiki.bbchallenge.org/w/images/5/5e/BB6_holdouts_608.txt) gives its seed ID. A [published bounded sweep](https://column14.com/p/bb6-holdouts/t/27), position 605, reports 4,074 ones at 10,000,000 transitions, not a decision. No individual proof or matching reduction found by machine-string check of the local BB(6), Oct–Dec TMBR, DeepMind BB6 index/tree and BusyCoq snapshot. These checks are not a priority claim.

## Section and exact rules

Observe E immediately after the three transitions D1 E1 F0. Head at x; let L be the bit at x and successive bits to its left, and `10 S` the word starting at x+1 to its right. Infinite trailing zeroes are implicit. The first such section on blank is (L,S)=(1001,1) as **words**, t=14, x=2: the instructions were A0 B0 C1 D0 A1 D1 E0 D0 A0 B0 C1 D1 E1 F0. In `return_map.py` the nearest bit has weight one, hence L=9. Every section returns to a section or reaches C0 in finitely many steps, as follows.

Read L = (10)^a W maximally; since L is eventually zero, W begins with 0, 110 or 111. Each E1 F0 consumes a 10 leftward, writing 01 in that direction (10 when seen from the other side).

* W=0U. E0 writes 1 and turns right in D; D scans (10)^(a+1) including the implicit 10. Each mixed pair 01 or 10 takes two transitions (D0 A1 or D1 E0), writes the complement, and ends moving right in D. Seen on the left stack the new pair is unchanged, because of the reversal. At the end we have D with left stack P=(10)^(a+1)1U (does NOT include D's cell), right input T=S (includes D's cell), cost 4a+3, displacement +3.
* W=110U. E1 F1 erases the two 1s and enters D to their left. D sees `000(10)^(a+1)S`. D000 takes D0 A0 B0 C1 D1 E1 F0; it leaves `101` on the right and E one cell left of the D entry. This is already the next section: L'=U, S'=1(10)^(a+1)S, cost 2a+9, displacement -2a-3.
* W=111U. After E1 F1 the D input is `100(10)^(a+1)S`, equivalently `10(01)^(a+1)0S`. Scan the displayed mixed pairs: P=(01)^(a+1)10U, T=0S, cost 4a+6, displacement +2.

In the first and third cases factor T=M Z, where M is the longest aligned prefix of mixed pairs. Feed each pair, in order, to the top of P unchanged; each costs two right moves. In particular the **last** pair of M becomes the first pair of P. Set y to the D head after these moves. The possibilities for Z are exhaustive:

| Z | L', S' | additional steps | displacement from y |
|---|---|---:|---:|
| 11V | P, V | 3 | -1 |
| 000V | P, 1V | 7 | -1 |
| 001V, P=1^j 00U | C scans 0, left incl. that cell = 0U, full right = 1^(j+4)V | j+6 | -j-2 |
| 001V, P=1^j 011U | U, 1^(j+4)V | j+10 | -j-4 |
| 001V, P=1^j 010U | 01U, 1^(j+2)V | j+12 | -j-2 |

For 11 the three instructions are D1 E1 F0. For 000 the seven were given above. For 001, D0 A0 writes two ones; B scans the third 1 and those two ones, then the additional j ones in P. B0 writes 1 and C reads the next bit. If it is 0 we stop before its undefined instruction. Otherwise C1 goes left to D; if D sees 1 finish by D1 E1 F0, and if D sees 0 finish by D0 A1 D1 E1 F0. These paths establish the table, including that there was no earlier D1 E1 F0. Every variable scan stops because the tape is eventually zero in both directions. `advance` is just these formulas on two nonnegative integers: v2(3L+1)//2 counts leading 10 pairs because 3 times the low word (4^a-1)/3 plus 1 is 4^a, and one more pair occurs iff 4^(a+1) divides 3L+1.

## Halt language and birth lemma

In a non-110 branch, the section hits C0 **iff** T starts with

    (01 | 10)* 01 10 001 .

Proof: the residual must start with 001. With no mixed pairs consumed from T the initial P begins with 101 (W=0) or 01 (W=111); neither matches 1*00. With a last pair 01 it still cannot match. With a last pair 10, j=1 and the bit immediately behind that pair decides C0: it must be zero. With two or more pairs this says that the penultimate pair started with 0, i.e. was 01. With a single pair 10 the W=0 initial P begins with 1, and W=111 input T=0S cannot start with 10. This proves both directions, including the empty and one-pair cases.

Call a particular occurrence of `0001` in S a marker (position of its first zero). Not every marker is dangerous. A halt needs one: the test above contains 0001 and, even for T=0S, its first zero is past the artificial 0. Initially S=1 contains none. After every non-110 return, S' is a suffix of S, optionally preceded by ones: the residual and its following suffix are reached after deleting at least two bits, including the artificial 0 if any. Thus markers in S' are precisely old occurrences lying wholly in that suffix; the ones cannot create a marker. In a 110 return, the only new occurrence possible in S'=1(10)^(a+1)S crosses the join at its last 0. It is born **iff S starts with 001**; in physical coordinates its first zero is the old x+2. Other markers retain their physical positions. These statements distinguish `00` on the infinite blank tail from an actual 001 prefix.

Moreover whenever S starts with 0 on the blank orbit, the preceding return was the 11 row (all other outputs start with 1). Its output P begins with a mixed pair, whether or not M was empty. Therefore if a birth occurs then a>=1: the a=0 left prefix 110 is impossible. At birth the marker is preceded by at least 101, so its mere insertion does NOT put 0110001 or 110001 across the join. Subsequent returns may change the guard; this is not a proof that it is always safe.

In fact the two-section preimage of a birth is exact. Write the section *before* its immediate parent as (L0,S0). A birth on the second return occurs iff for some r,k,d>=0,

    L0=(10)^r 0 X,     1X=(10)^d 110 U,     S0=(10)^k 11 001 V.

Then a=r+k+d+1 at birth, its new L is U, and its new S is 1(10)^(a+1)001V. Indeed the first return must be the 11 row because the birth's S starts with 0. To see a 110 delimiter in the resulting P after only 10 pairs, every mixed pair transferred from T must have been 10 (a first 01 would stop the E scan on 0). The base P cannot be from W=111 since that base starts with 01. The W=0 base is (10)^(r+1)1X, leaving exactly the condition on 1X. The extra d pairs can be nonempty. Conversely these requirements force precisely the stated two returns. This is a preimage on arbitrary sections; it does not assert that all such sections occur from blank.

First-contact test: while a particular marker is live in S, let p be the physical coordinate of its first 0. At a section x<=p-3. Its first raw visit to p is from the left. If the entering state is D, the terminal scan sees D000 at p. If it is A, D000 started at p-1; if B, D000 started at p-2. All three consume the marker safely. If it is E, D1 at p-1 just wrote 0, E0 at p writes 1, and D at p+1 sees 001. Now j=1 and C scans p-2: **the marker causes a halt iff the state on first entry to p is E and the current bit at p-2 is 0**. Other returns cannot visit p and leave this occurrence live: only the D scan/reversal at its end can reach S there. Thus the future of this one marker is independent of the tape to the right of its final 1. The guard before first contact, immediately right of the new E, is `101(10)^a1` (ending just before p).

## Reproduction

From this directory run `python3 verify.py`. It compares each section return, full tape, head, time and first undefined instruction to a literal one-transition interpreter (all L,S <64, 1,000 biased random word pairs, 2,000 successive blank sections). At section 2,000 after entry, t=90,652, x=420 and 382 ones. `g++ -O3 -std=c++17 search.cpp -o /path/to/search` builds a separate alternating-run two-stack implementation; `search N /path/to/new.checkpoint` runs to N returns or halt. Checkpoints are atomic, resumable with `--resume`, farthest run first. The old 4-hour job `bb180739-turns` timed out, last complete snapshot 288,721,403,904 returns, t=5,665,402,628,350, x=2,301,680,156, no halt. This is a finite observation, not an independently reviewed lower bound. Its `join` counter counts nonblank 00 even if the third bit is also zero, not exactly marker births. At this size the original 16-byte runs and repeated large text checkpoints are expensive; do not simply resume under a 2 GB cap.
