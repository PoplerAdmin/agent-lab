# Shortest adversarial completion on one sweep: seed 2968

Fix the e flag and any suffix of the physical data. Read it from right to left as in LANGUAGE.md, obtaining a quotient state s=(q,L,z), or A if it already halted. With exactly m unspecified bits on its left, the cylinder is:

* all halts if q=A;
* all safe returns if m < d(s);
* mixed otherwise.

Here d is the following **exact** minimum number of free data pairs needed to hit A1, not a raw execution time. Set f=(3,5,6,2), indexed from zero. For C or E put

    d(q,L,z) = z + f[(L+2z) mod 4] + 2 [q=C and z=0 and L=1 mod 4].

For D set t=L+2z+3(L mod 2), u=floor(t/4), and use

    d(D,L,z) = z+(L mod 2)+1 + d(q',t+4,z'),
    (q',z') = (C,u+2) if 4 divides t, (E,u+1) otherwise.

Finally d(A)=0 and d(F)=1. These formulas hold even for abstract L>=4,z>=0 not reached from a section. Their physical interpretation uses only reachable states. When d<=m, arbitrary further bits go on the left of a shortest hitting word and cannot undo the hit. From any non-A state an all-zero free prefix avoids F0 and returns, so the mixed/all distinction is exact.

## Optimality certificate

Let B(s,x) be the two cell updates on tape bits 1-x then 1 (stop at A). In the unit-cost graph a strictly positive integer potential on non-A states is the distance to A if

    d(s) = 1 + min(d(B(s,0)),d(B(s,1)))

and d(A)=0. The inequalities rule out a shorter path; repeatedly taking a tight edge reaches zero in exactly d(s) pairs. `prove_completion.py` verifies this equation for ALL L,z, using exact affine coefficients, not a cutoff/BFS extrapolation. Write L=4+r+16i (0<=r<16), and take z=0,1 or 2+k+8j (0<=k<8). Each expression is evaluated as c+a*i+b*j on the entire quadrant of nonnegative i,j. Every division checks divisibility of both slopes; every zero test checks a constant truth value. Each edge slack has nonnegative coefficients and intercept, and in every parameter cell at least one slack vanishes identically. These 640 cells cover every case, including both cells of D reset pairs. The short checker uses the reviewed single-cell quotient itself to construct edges.

A shortest witness has at most FOUR ones. In D use zeros until its first odd carry: z pairs exhaust the zeros, one more even carry if L is odd, then an odd carry at the first cell of the next pair. The second cell is F1 or D1, giving (q',t+4,z') above. In C or E with z>0, pop z times: use a leading data one in C or zero in E, then zeros. This leaves E(L+2z,0). From an empty stack use the following scan-order strings according to L mod 4 (not physical order):

| q | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| C | 101 | 0111001 | 111001 | 11 |
| E | 001 | 11001 | 011001 | 01 |

The rows are checked by the literal quotient or direct substitution. In F use 1, in A nothing. The four-one bound for shortest paths is sharp even on reachable states (fixed physical suffix `11`, e=0: among length-nine prefixes that hit, the minimum weight is four).

## When sparse and shortest disagree

There is ALWAYS a two-one completion from C. From C,1 alone is insufficient (the first data one is read in C). Write the two ones and their intervening zeros in scan order. First take k>=0 zeros, staying in C(L+2k,z+k); now take one. Its C0 tape step gives the same D state and counters as E1. Thus for this pair and the following zero pairs, use the all-tape-ones evolution from E(L+2k,z+k). Let e=1-(L mod 2), N0=(L+2z+3e+19)/2, N=N0+2k, m=v2(N). The first odd carry is at cell 2(z+k+e+1): exhaust the real zeros, take an exterior even carry iff e=1, then take an odd carry on the second cell. Its d parameter in LANGUAGE.md is 2N-17. By that note the absorbing F event is at

    T=2(z+k+e+1)+2((3/2)^m*N-N)-3m.

The last one can halt iff m is even, first when its pair starts immediately after cell T. Total free width = k+T/2+1. For odd N0, all k give m=0 and k=0 is optimal. For even N0 choose the least k>=0 with N=4 mod 8 (thus k<=3). This minimizes width: at fixed even m it increases with k. For m>=4 the variable part (3/2)^m*N-3m/2 is at least (81/16)N0-6 (it increases with m for N>=12), strictly greater than (9/4)(N0+6)-3 at the chosen k, since N0>=12. This proves the formula in `two_ones_c` without searching over k.

An unbounded separation: from (C,16h+14,2), h>=0, unrestricted distance is 8, but the two-one minimum is 10h+27. These states are reached from e=0 on scan-order suffix `0^a 1 0^(a+1) 1`, a=4h+1. Even allowing THREE ones costs at least 4h+7 pairs. Before the final (killing) one there can be at most two steering ones. The first is needed to leave C; zeros from C keep C. If the path subsequently does E on data 1 before its first odd carry, it returns to C, with no steering ones left; all further zeros keep C and the last one cannot halt. Otherwise before that carry all moves after the first C-to-E pop are E on data zero. Before the first pop C on zero preserves L+2z mod 4, initially 2. Real pops preserve L+2z; with z exhausted the first exterior carry adds three to L, giving residue 1. The next pair resets to D with at least floor((16h+14+4+3+2)/4)+2 = 4h+7 zeros (at least two initial real pops). From D one pair removes at most one until these are exhausted; no A or F before exhaustion. Thus no uniform additive three-one overhead over d is possible.

## Sharp blank-section radii (finite observations)

At the section after 4,000,000 returns beyond step 10 (raw step 193727141337619, head -12000143, e=0, 10000073 data bits), every replacement of the first **3483079** data bits returns on the next sweep. One bit wider there is a halting replacement. At width 3483079 the suffix quotient is C(13033992,3483077); at width 3483080 it is E(13033990,3483075), distance 3483078. A physical adversarial prefix for the latter is `00 1 0^3483077`. The million-return checkpoint gives widths 871351 (safe) and 871352 (mixed). Cylinders nest by width, so the first change is sharp. These are not Hamming radii and do not prove that all replacements follow the blank trajectory or survive a second sweep.

Checkpoint for four million: last occupied data site 8033721 (one-based), 5356141 data ones. SHA-256 `d93a06546198494190fd86cf5f622aac4cecbf3bf50296d38938230e0e9e5804`. Reproduce with the `fast.cpp orbit` recipe in NORMAL.md, target 4000000, then `python3 completion.py --checkpoint PATH`. The archived Dec 25 list of 465 still contains this machine at [line 7](https://wiki.bbchallenge.org/w/images/a/a3/BB6_holdouts_465.txt); file SHA-256 `1e58643868c838a43aee735ac785a605ba0aca67cf6a03a3168de6daaf743041`. No blank decision.

Run `python3 prove_completion.py` and `python3 check_completion.py` here. In addition to the universal distance check: 6148 state/witness tests, 756 unrestricted BFS and 189 two-one BFS comparisons, 16382 literal TM sections and 32738 suffix cylinders classified into all/mixed/none. All computations exact. Results CLAIMED, independent review requested.
