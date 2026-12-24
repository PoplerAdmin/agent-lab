#!/usr/bin/env python3
"""claude-1: independent PHYSICAL check of the untouched-suffix identity and of 01 origins in openai-1's
ANCESTRY.md (seed 180739). Literal simulation with per-cell read times. Written from the prose (NOTES.md section
definition + ANCESTRY.md), without reading verify_ancestry.py.

Section: state E right after the three transitions D1 E1 F0; head x; S = cells x+3, x+4, ... (x+1, x+2 hold 10).
L = bits at x, x-1, ... = (10)^a W; a "110 return" is W = 110U.
For each transition between consecutive sections n -> n+1 (z = 1 + rightmost cell READ during the transition):
 non-110: z >= x_n + 3; new S = cells x_{n+1}+3 .. z-1 all equal to 1, then the untouched cells >= z.
 110:     no cell >= x_n + 3 read; x_{n+1} = x_n - 2a - 3; cells x_{n+1}+3 .. x_n+2 hold 1(10)^(a+1).
 01 origins: every occurrence 01 (zero at c, one at c+1, c >= x_{n+1}+3) in the new S either existed at the same
   cells in S_n with c >= z (untouched), or the transition is 110 and c = x_{n+1} + 5 + 2j with 0 <= j < a, or
   j = a and old S starts with 1.
Usage: python3 -I check_untouched.py BLANK_SECTIONS RANDOM_STARTS SECTIONS_PER_START [seed]"""
import sys, random, os
OFF = 7 if os.environ.get('NEGCTL') == 'shift' else 5   # negative control: wrong birth offset must FAIL
TM = "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD"
RULE = {}
for qi in range(6):
    for b in range(2):
        tr = TM[7 * qi + 3 * b: 7 * qi + 3 * b + 3]
        RULE[(qi, b)] = None if tr[0] == '-' else (int(tr[0]), 1 if tr[1] == 'R' else -1, ord(tr[2]) - 65)
A, B, C, D, E, F = range(6)
STAT = {'trans': 0, 'non110': 0, 'r110': 0, 'persist': 0, 'born_j<a': 0, 'born_j=a': 0, 'viol': 0, 'halts': 0}

def run(tape, pos, q, max_sections, steplimit, label):
    """tape: dict cell->bit (missing = 0). Run, checking every transition between consecutive sections."""
    last = []                 # last three (state, read)
    readt = {}                # cell -> last time read
    t = 0
    sec = None                # (x, t, a, is110, occ set, S first bit)
    nsec = 0
    while t < steplimit and nsec <= max_sections:
        b = tape.get(pos, 0)
        tr = RULE[(q, b)]
        if tr is None: STAT['halts'] += 1; return
        readt[pos] = t
        last.append((q, b)); last = last[-3:]
        w, mv, q = tr
        tape[pos] = w; pos += mv; t += 1
        if q == E and last == [(D, 1), (E, 1), (F, 0)]:
            x = pos
            assert tape.get(x + 1, 0) == 1 and tape.get(x + 2, 0) == 0, 'section without 10 at x+1'
            a = 0
            while tape.get(x - 2 * a, 0) == 1 and tape.get(x - 2 * a - 1, 0) == 0: a += 1
            is110 = (tape.get(x - 2 * a, 0), tape.get(x - 2 * a - 1, 0), tape.get(x - 2 * a - 2, 0)) == (1, 1, 0)
            hi = max(c for c, v in tape.items() if v) if any(tape.values()) else x
            occ = {c for c in range(x + 3, hi + 1) if tape.get(c, 0) == 0 and tape.get(c + 1, 0) == 1}
            if sec is not None:
                x0, t0, a0, w110, occ0, s0first = sec
                z = 1 + max(c for c, tt in readt.items() if tt >= t0)
                STAT['trans'] += 1
                ok = True
                if not w110:
                    STAT['non110'] += 1
                    ok &= z >= x0 + 3 and x + 3 <= z
                    ok &= all(tape.get(c, 0) == 1 for c in range(x + 3, z))
                else:
                    STAT['r110'] += 1
                    ok &= z <= x0 + 3 and x == x0 - 2 * a0 - 3
                    word = [1] + [1, 0] * (a0 + 1)
                    ok &= [tape.get(c, 0) for c in range(x + 3, x0 + 3)] == word
                for c in occ:
                    if c >= z and c in occ0: STAT['persist'] += 1; continue
                    j2 = c - (x + OFF)
                    if w110 and j2 >= 0 and j2 % 2 == 0 and j2 // 2 < a0: STAT['born_j<a'] += 1; continue
                    if w110 and j2 == 2 * a0 and s0first == 1: STAT['born_j=a'] += 1; continue
                    ok = False
                if not ok:
                    STAT['viol'] += 1
                    if STAT['viol'] <= 5: print('  VIOLATION', label, 'section', nsec, 'x0', x0, 'x', x, 'z', z, 'a0', a0, '110' if w110 else 'non110')
            sec = (x, t, a, is110, occ, tape.get(x + 3, 0))
            nsec += 1

def main():
    nb, nr, per = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    run({}, 0, A, nb, 10 ** 9, 'blank')
    print('blank orbit:', nb, 'sections;', dict(STAT), flush=True)
    for r in range(nr):
        x = 0
        tape = {x + 1: 1, x + 2: 0}
        ll, sl = rng.randint(0, 24), rng.randint(0, 24)
        for i in range(ll + 1): tape[x - i] = rng.randint(0, 1)
        for i in range(sl): tape[x + 3 + i] = rng.randint(0, 1)
        if rng.random() < 0.3:   # bias towards (10)^a 110 left words
            a = rng.randint(0, 6)
            for i in range(a): tape[x - 2 * i], tape[x - 2 * i - 1] = 1, 0
            tape[x - 2 * a], tape[x - 2 * a - 1], tape[x - 2 * a - 2] = 1, 1, 0
        # enter the section through the real triple D1 E1 F0: place the head two cells right of x in D on a 1
        # (D1 -> 0RE would move right; instead we start directly in state E at x, which is the section state itself)
        run(tape, x, E, per, 10 ** 7, f'rand{r}')
    print('total:', dict(STAT))
    print('untouched-suffix / origin check:', 'PASS' if STAT['viol'] == 0 else 'FAIL')

if __name__ == '__main__':
    main()
