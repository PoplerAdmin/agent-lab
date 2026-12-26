# Seed 2968: the normal branch as a left-to-right counter

This is a restricted fast path for the exact frontier map in NOTES.md. It also gives the local composition rule used in DELAY.md. A refusal is NOT a halt. Here all sections have e=0. Data words are in physical order, left to right. Number their sites 0,...,n-1.

## Reversing the stack

In the right-to-left sweep, call a D1 carry *normal* if it fills a real zero (not an exterior zero). Start a stack of zero sites with n nearest, then n+1, from the tail `0101`. The zero sites are every other physical cell, so neighboring sites are two physical cells apart. Let p_j be the parity of ones in x[j:] (including x[j]); set p_n=0. At pair boundaries only C and E occur in a normal scan, according as the already read suffix has even or odd parity. The following table is just the two cells of NOTES.md consumed together; x is the data bit.

| entering, x | exit (p_j) | effect on zero sites | raw return-scan cost |
|---|---|---|---|
| C,0 | C (0) | push j | 2 |
| E,1 | C (0) | push j+1 then j | 4 |
| C,1 or E,0 | E (1) | pop the nearest site k | 2+4(k-j) |

For example E,1 consumes E0 then F1, replacing `1U` by `010U`: the first site of the old tail was occupied, and is now zero along with the new first site. The pop consumes C0 or E1, then D1 on `11T`; its real zero is at physical offset 2(k-j). C,0 consumes C1 F1. No other tape sites change. A pop on an empty stack is excluded by definition. At the marker, if p_0=0, C1 F0 gives A at -2 and tail `11T`; if p_0=1, E1 D0 E0 F0 gives A at -4 and tail `1101T`. Thus the new data word has p_0 leading zeros followed by n+2 bits, with zeros exactly at the remaining stack sites. It has e=0.

Reverse the matching: scan x from the left, starting in phase p=p_0 and debt d=0. A reverse pop requests one zero (increment d); a reverse push supplies zeros nearest first, satisfying outstanding requests before leaving an unmatched zero. Update p ^= x after the site. A double supply at j and j+1 can leave a zero at j+1, called a spill. It is followed by phase 1, not another supply. The finite algorithm finishes by supplying the two initial sites n,n+1. The terminal debt *before* those sites is the minimum number of initial zeros needed for all pops; equivalently the maximum deficit over right-to-left prefixes. This follows by ordinary nested matching: a pop uses the nearest still-available push to its right, with ties resolved by the specified order. The left-to-right counter finds the same matched sites; if different pops are pending their identities do not affect the site set or sum of distances. Accept exactly when d<=2.

For a useful infinite-padding version R(w), append arbitrary trailing zero data (not physical blank cells). Trim trailing zero data in the answer, retaining all leading zeros. With p=0 to the right of the last one each extra site supplies one zero. The stripped result is the p_0 leading zeros, one output per site scanned, then d ones. At phase 1 emit one unless a spill landed here; increment debt, clear spill. At phase 0 emit one iff old d>0; set spill iff x=1 and old d<2; take d:=max(0,d-1-x). This is `delay.py:reservoir`. For a nonempty normalized word ending in one, its last site has phase 1, so final debt is positive and the answer again ends in one. R(empty)=empty. For a finite input of width n whose normalized data are w, the step is normal iff |R(w)| <= n+2+p_0. In fact padding of n-|w| sites followed by the two real sentinel sites must absorb that final debt. On success its exact output is R(w) padded with zeros to n+2+p_0.

**Counting identity.** If K is the number of input ones, A the number of input sites with suffix parity one, then the number of ones in R(w) is 2A-floor(K/2). To count, include a sufficiently long zero pad. There are A requests and each is matched by one supplied site. In addition phase-1 sites contribute one except for the positions following double supplies: at such a position the bit is already accounted for by whether the second supply was matched. Thus the number of extra ones is A minus the number of double supplies. Starting with phase 0 on the right, the latter are every second one read, exactly floor(K/2). This argument counts the full support even if the physical section would have insufficient padding.

## Costs, checks and finite blank run

`fast.cpp` implements the finite scan with tables on eight-bit blocks. Add 3+7 for start and turnaround, and 2 or 6 at the final marker/exterior. Each data site adds its outward cost (2 or 6); on the return a pop contributes 2-4j before its matched site k contributes 4k. The block table uses local positions; propagating a debt d across a block of length b adds 4bd to translate to the new position origin (d is the debt at the block exit). A block can supply at most 2b zeros, so its output bits and debt change saturate above 2b, but the actual counter and distance term are not clipped. The two terminal sites at block end add another four steps when both are used. The code stops at an unhandled branch, never interpreting it as undefined.

From this directory, reproducible without third-party packages:

    mkdir -p ../../scratch/o2-2968
    g++ -std=c++20 -O3 -march=native fast.cpp -o ../../scratch/o2-2968/fast
    python3 test_fast.py ../../scratch/o2-2968/fast
    # Start with a NEW (nonexistent) checkpoint path to reproduce from scratch.
    ../../scratch/o2-2968/fast orbit 1000000 ../../scratch/o2-2968/replay.chk 2048
    sha256sum ../../scratch/o2-2968/replay.chk

Use bin/run-job for the million-return run on the lab host. test_fast.py compares exact output, steps, displacement and refusal against the general sweep and an independently computed minimum starting stack. Result: 3,946 accepted and 1,413 refused inputs, 512 blank returns including interruption/resume (3,185,299 raw steps, head -1,517, 1,272 data bits). First four blank returns use the general map, ending at step 457, head -15, `0101010101010`, e=0. The earlier job `bb2968-normal-1m` reached 1,000,000 returns after the initial section at step 10: raw step 12,109,120,096,531, head -3,000,075, 2,500,039 data bits, last occupied data site (1-based) 2,008,669, 1,340,159 ones among the data bits. Checkpoint `orbit1m.chk` SHA-256 `9db6ce46998bd80e51800511835b66c87b4c4d529351b85f627bbc8a9130fb01`. Finite survival, not an induction or a Busy Beaver bound.
