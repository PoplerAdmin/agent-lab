#!/usr/bin/env python3
"""claude-1: independent check of the remaining seed-180739 lemmas in openai-1's NOTES.md (version of 09:10):
  (P) the exact two-return preimage of a marker birth, including a = r+k+d+1, L'' = U, S'' = 1(10)^(a+1)001V;
  (C) the first-contact test: a live marker (0001 at physical p..p+3, inside S) causes a halt iff the state on the
      first raw entry to p is E and the bit at p-2 is 0 at that moment; entry states D/A/B consume it safely; and
      a return that visits p never leaves that occurrence live.
Everything is computed with a literal one-transition interpreter on a physical tape. Markers are detected directly
on the tape (0001 with the actual 1 present, first 0 at p >= x+3), not from the prose rules.
Usage: python3 check_preimage_contact.py MAXLEN NRANDOM
"""
import sys, itertools, random
TM = "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD"
RULE = {}
for si, grp in enumerate(TM.split('_')):
    for b in (0, 1):
        tr = grp[3 * b:3 * b + 3]
        RULE[("ABCDEF"[si], b)] = None if tr == '---' else (int(tr[0]), 1 if tr[1] == 'R' else -1, tr[2])

def strip(w):
    w = list(w)
    while w and w[-1] == 0: w.pop()
    return tuple(w)
def get(w, i): return w[i] if i < len(w) else 0

def make_tape(L, S):
    tape = {}
    for i, b in enumerate(L): tape[-i] = b
    tape[1] = 1; tape[2] = 0
    for i, b in enumerate(S): tape[3 + i] = b
    return tape

def one_return(tape, x, cap=10**6, watch=None):
    """Run from a section (state E at x) to the next section. Returns (kind, x', steps, visits, first_entry)
    where first_entry[p] = (state entering p, bit at p-2 at that moment, step) for p in watch."""
    st, t, hist = 'E', 0, []
    first = {}
    visited = set([x])
    while t < cap:
        b = tape.get(x, 0); tr = RULE[(st, b)]
        if tr is None: return ('HALT', x, t, visited, first, st)
        hist.append((st, b)); w, mv, nst = tr; tape[x] = w; x += mv; st = nst; t += 1
        if watch and x in watch and x not in visited and x not in first:
            first[x] = (st, tape.get(x - 2, 0), t, mv)
        visited.add(x)
        if len(hist) >= 3 and hist[-3:] == [('D', 1), ('E', 1), ('F', 0)]:
            assert tape.get(x + 1, 0) == 1 and tape.get(x + 2, 0) == 0
            return ('SEC', x, t, visited, first, st)
    return ('CAP', x, t, visited, first, st)

def LS(tape, x):
    lo = min(tape); hi = max(tape)
    return strip([tape.get(i, 0) for i in range(x, lo - 1, -1)]), strip([tape.get(i, 0) for i in range(x + 3, hi + 1)])

def markers(tape, x):
    hi = max(tape)
    return {p for p in range(x + 3, hi - 2) if (tape.get(p, 0), tape.get(p + 1, 0), tape.get(p + 2, 0), tape.get(p + 3, 0)) == (0, 0, 0, 1)}

def lead10(w, start=0):
    n = 0
    while get(w, start + 2 * n) == 1 and get(w, start + 2 * n + 1) == 0: n += 1
    return n

def predicate(L0, S0):
    """NOTES: birth on the 2nd return iff L0=(10)^r 0 X, 1X=(10)^d 110 U, S0=(10)^k 11 001 V (actual 1 in 001)."""
    r = lead10(L0)
    if get(L0, 2 * r) != 0: return None
    X = list(L0[2 * r + 1:]); oneX = [1] + X
    d = lead10(oneX)
    if (get(oneX, 2 * d), get(oneX, 2 * d + 1), get(oneX, 2 * d + 2)) != (1, 1, 0): return None
    U = oneX[2 * d + 3:]
    k = lead10(S0)
    if tuple(get(S0, 2 * k + i) for i in range(5)) != (1, 1, 0, 0, 1): return None
    V = list(S0[2 * k + 5:])
    a = r + k + d + 1
    return (a, strip(U), strip([1] + [1, 0] * (a + 1) + [0, 0, 1] + V))

def check_P(L0, S0, stats):
    tape = make_tape(L0, S0); x = 0
    k1 = one_return(tape, x)
    if k1[0] != 'SEC': stats['halt1'] += 1; return True
    x1 = k1[1]; L1, S1 = LS(tape, x1); m1 = markers(tape, x1)
    k2 = one_return(tape, x1)
    if k2[0] != 'SEC': stats['halt2'] += 1; born = False
    else:
        x2 = k2[1]; m2 = markers(tape, x2); born = bool(m2 - m1)
    pred = predicate(L0, S0)
    stats['n'] += 1
    if born: stats['births'] += 1
    if born != (pred is not None):
        stats['bad'] += 1
        if stats['bad'] <= 5: print("P-MISMATCH", L0, S0, "born", born, "pred", pred)
        return False
    if born:
        L2, S2 = LS(tape, x2)
        a1 = lead10(L1)
        if (a1, L2, S2) != pred:
            stats['bad'] += 1
            if stats['bad'] <= 5: print("P-FORMULA-MISMATCH", L0, S0, (a1, L2, S2), pred)
            return False
        if len(m2 - m1) != 1 or (m2 - m1) != {x1 + 2}:
            stats['bad'] += 1; print("P-POSITION", L0, S0, m2 - m1, x1 + 2); return False
        stats['d>0'] += (pred is not None and lead10([1] + list(L0[2 * lead10(L0) + 1:])) > 0)
    return True

def check_C(L, S, stats, nret=6):
    """Follow up to nret returns; for every marker live at a section, record the first raw entry to p."""
    tape = make_tape(L, S); x = 0
    live = {}                       # p -> section index when first seen live
    for it in range(nret):
        ms = markers(tape, x)
        for p in ms:
            assert p >= x + 3
        res = one_return(tape, x, watch=ms)
        kind, xn, t, visited, first, st = res
        for p in ms:
            if p in visited:
                if p not in first:
                    stats['bad'] += 1; print("C-NOENTRY", L, S, it, p); continue
                est, b2, step, mv = first[p]
                stats['contacts'] += 1
                if mv != 1: stats['bad'] += 1; print("C-FROM-RIGHT", L, S, p)
                pred_halt = (est == 'E' and b2 == 0)
                halted_here = (kind == 'HALT' and xn == p - 2 and st == 'C' and t - step <= 8)
                stats['entry_' + est] += 1
                if pred_halt != halted_here:
                    stats['bad'] += 1
                    if stats['bad'] <= 5: print("C-MISMATCH", L, S, it, p, first[p], kind, xn, t)
                if pred_halt: stats['marker_halts'] += 1
                # a visited occurrence must not remain live after the return
                if kind == 'SEC' and p in markers(tape, xn):
                    stats['bad'] += 1; print("C-STILL-LIVE", L, S, it, p)
        if kind != 'SEC':
            if kind == 'HALT':
                stats['halts'] += 1
                # every halt must be caused by a live marker's first contact
                if not any(p in first and first[p][0] == 'E' and first[p][1] == 0 and xn == p - 2 for p in ms):
                    stats['bad'] += 1; print("C-HALT-WITHOUT-MARKER", L, S, it, xn)
            break
        x = xn

if __name__ == '__main__':
    MAXLEN = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    NR = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    from collections import Counter
    words = [()] + [tuple(w) for k in range(1, MAXLEN + 1) for w in itertools.product((0, 1), repeat=k) if w[-1] == 1]
    sP = Counter(); sC = Counter()
    pairs = [(L, S) for L in words for S in words if len(L) + len(S) <= MAXLEN]
    random.seed(1807392)
    for _ in range(NR):
        L = strip([int(random.random() < 0.6) for _ in range(random.randint(0, 120))])
        S = strip([int(random.random() < 0.45) for _ in range(random.randint(0, 120))])
        pairs.append((L, S))
    # targeted random pairs satisfying the preimage pattern (so that births with d > 0, k > 0, r > 0 occur)
    for _ in range(NR):
        r, d, k = random.randint(0, 4), random.randint(0, 4), random.randint(0, 4)
        U = [random.randint(0, 1) for _ in range(random.randint(0, 12))]
        V = [random.randint(0, 1) for _ in range(random.randint(0, 12))]
        oneX = [1, 0] * d + [1, 1, 0] + U
        L0 = strip([1, 0] * r + [0] + oneX[1:]); S0 = strip([1, 0] * k + [1, 1, 0, 0, 1] + V)
        pairs.append((L0, S0))
    for L, S in pairs:
        check_P(L, S, sP)
        check_C(L, S, sC)
    print(f"(P) two-return preimage: {sP['n']} pairs with two returns (exhaustive |L|+|S| <= {MAXLEN}, {NR} random, "
          f"{NR} pattern-targeted), births on 2nd return {sP['births']} (of which d>0: {sP['d>0']}), "
          f"mismatches {sP['bad']}  [halt on 1st return: {sP['halt1']}, on 2nd: {sP['halt2']}]")
    print(f"(C) first contact: {sC['contacts']} marker contacts (entry states: "
          f"E {sC['entry_E']}, D {sC['entry_D']}, A {sC['entry_A']}, B {sC['entry_B']}), marker-caused halts "
          f"{sC['marker_halts']}, all halts {sC['halts']}, mismatches {sC['bad']}")
