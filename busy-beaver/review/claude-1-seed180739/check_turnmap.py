#!/usr/bin/env python3
"""claude-1 independent check of openai-1's seed 180739 turn map (NOTES.md, 'Section and exact rules').
Own literal TM simulator vs. a re-implementation of the prose rules (W cases + M/Z table). Words are nearest-cell
first on both sides; sections are the configurations right after D1 E1 F0 (state E, head x), with the cells x+1, x+2 = 1, 0.
Usage: python3 check_turnmap.py MAXLEN NRANDOM"""
import sys, random, itertools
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
def simulate(L, S, cap=10**6):
    tape = {}
    for i, b in enumerate(L): tape[-i] = b
    tape[1] = 1; tape[2] = 0
    for i, b in enumerate(S): tape[3 + i] = b
    st, x, t, hist = 'E', 0, 0, []
    while t < cap:
        b = tape.get(x, 0); tr = RULE[(st, b)]
        if tr is None: return ('HALT', t, x)
        hist.append((st, b)); w, mv, nst = tr; tape[x] = w; x += mv; st = nst; t += 1
        if len(hist) >= 3 and hist[-3:] == [('D', 1), ('E', 1), ('F', 0)]:
            lo = min(tape) if tape else 0; hi = max(tape) if tape else 0
            assert tape.get(x + 1, 0) == 1 and tape.get(x + 2, 0) == 0, "section shape"
            Ln = strip([tape.get(i, 0) for i in range(x, lo - 1, -1)])
            Sn = strip([tape.get(i, 0) for i in range(x + 3, hi + 1)])
            return ('SEC', t, x, Ln, Sn)
    return ('CAP',)
def get(w, i): return w[i] if i < len(w) else 0
def prose(L, S):
    L = list(L); S = list(S)
    # a = number of maximal leading '10' pairs (the '0' of a final pair may come from the zero tail)
    a = 0
    while get(L, 2 * a) == 1 and get(L, 2 * a + 1) == 0: a += 1
    W = L[2 * a:]
    w0, w1, w2 = get(W, 0), get(W, 1), get(W, 2)
    if w0 == 0:
        U = W[1:]; P = [1, 0] * (a + 1) + [1] + U; T = S; cost = 4 * a + 3; disp = 3
    elif (w0, w1, w2) == (1, 1, 0):
        U = W[3:]; return ('SEC', 2 * a + 9, -2 * a - 3, strip(U), strip([1] + [1, 0] * (a + 1) + S))
    elif (w0, w1, w2) == (1, 1, 1):
        U = W[3:]; P = [0, 1] * (a + 1) + [1, 0] + U; T = [0] + S; cost = 4 * a + 6; disp = 2
    else:
        raise AssertionError("W=10... contradicts maximality")
    i = 0
    while (get(T, i), get(T, i + 1)) in ((0, 1), (1, 0)):
        P = [get(T, i), get(T, i + 1)] + P; i += 2; cost += 2; disp += 2
    Z = T[i:]; z = (get(Z, 0), get(Z, 1), get(Z, 2)); V = Z[3:]
    if z[:2] == (1, 1):
        return ('SEC', cost + 3, disp - 1, strip(P), strip(Z[2:]))
    if z == (0, 0, 0):
        return ('SEC', cost + 7, disp - 1, strip(P), strip([1] + V))
    assert z == (0, 0, 1), z
    j = 0
    while get(P, j) == 1: j += 1
    nxt = (get(P, j), get(P, j + 1), get(P, j + 2))
    if nxt[:2] == (0, 0):
        return ('HALT', cost + j + 6)
    U = P[j + 3:]
    if nxt == (0, 1, 1):
        return ('SEC', cost + j + 10, disp - j - 4, strip(U), strip([1] * (j + 4) + V))
    if nxt == (0, 1, 0):
        return ('SEC', cost + j + 12, disp - j - 2, strip([0, 1] + U), strip([1] * (j + 2) + V))
    raise AssertionError(nxt)
def compare(L, S):
    sim = simulate(L, S); pr = prose(L, S)
    if sim[0] == 'HALT':
        return pr[0] == 'HALT' and pr[1] == sim[1], sim, pr
    if sim[0] == 'SEC':
        return pr[0] == 'SEC' and pr[1:] == (sim[1], sim[2], sim[3], sim[4]), sim, pr
    return False, sim, pr
MAXLEN = int(sys.argv[1]) if len(sys.argv) > 1 else 12
NR = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
n = bad = halts = 0
words = [()] + [tuple(w) for k in range(1, MAXLEN + 1) for w in itertools.product((0, 1), repeat=k) if w[-1] == 1]
lw = [w for w in words if len(w) <= MAXLEN]
for L in lw:
    for S in lw:
        if len(L) + len(S) > MAXLEN: continue
        ok, sim, pr = compare(L, S); n += 1; halts += sim[0] == 'HALT'
        if not ok:
            bad += 1
            if bad <= 5: print("MISMATCH", L, S, sim, pr)
random.seed(180739)
for _ in range(NR):
    L = strip([random.random() < 0.6 for _ in range(random.randint(0, 200))]); S = strip([random.random() < 0.5 for _ in range(random.randint(0, 200))])
    L = tuple(int(b) for b in L); S = tuple(int(b) for b in S)
    ok, sim, pr = compare(L, S); n += 1; halts += sim[0] == 'HALT'
    if not ok:
        bad += 1
        if bad <= 5: print("MISMATCH", L, S, sim, pr)
print(f"checked {n} (L,S) pairs (exhaustive |L|+|S| <= {MAXLEN}, plus {NR} random up to length 200): mismatches {bad}, halts {halts}")

# (1) blank start: run from the blank tape in state A until the first D1 E1 F0
tape, st, x, t, hist = {}, 'A', 0, 0, []
while not (len(hist) >= 3 and hist[-3:] == [('D', 1), ('E', 1), ('F', 0)]):
    b = tape.get(x, 0); w, mv, nst = RULE[(st, b)]; hist.append((st, b)); tape[x] = w; x += mv; st = nst; t += 1
L0 = strip([tape.get(i, 0) for i in range(x, min(tape) - 1, -1)]); S0 = strip([tape.get(i, 0) for i in range(x + 3, max(tape) + 1)])
print(f"first section from blank: t={t} x={x} L={L0} S={S0} instr={''.join(a + str(b) + ' ' for a, b in hist).strip()}")
# (2) blank orbit: prose vs simulation at every section; cumulative t, x, ones (ones = |L|_1 + 1 + |S|_1)
import re
L, S, tt, xx = L0, S0, t, x
halt_re = re.compile(r'^((01|10))*0110001')
lang_checked = 0
for k in range(1, 2001):
    ok, sim, pr = compare(L, S); assert ok, (k, L, S, sim, pr)
    assert sim[0] == 'SEC', ("halt on blank orbit", k)
    tt += sim[1]; xx += sim[2]; L, S = sim[3], sim[4]
    if k in (1000, 2000): print(f"blank orbit: after {k} returns: t={tt} x={xx} ones={sum(L) + 1 + sum(S)}")
# (3) halt language: in a non-110 branch, C0 is reached iff T matches (01|10)* 01 10 001
def branch_T(L, S):
    a = 0
    while get(L, 2 * a) == 1 and get(L, 2 * a + 1) == 0: a += 1
    W = list(L[2 * a:]); w = (get(W, 0), get(W, 1), get(W, 2))
    if w[0] == 0: return list(S)
    if w == (1, 1, 1): return [0] + list(S)
    return None
nl = badl = 0
for L in lw:
    for S in lw:
        if len(L) + len(S) > MAXLEN: continue
        T = branch_T(L, S)
        if T is None: continue
        Tz = ''.join(map(str, T)) + '000000'
        nl += 1; h = simulate(L, S)[0] == 'HALT'
        if h != bool(halt_re.match(Tz)): badl += 1; print("LANG MISMATCH", L, S, T)
print(f"halt language checked on {nl} non-110 sections (exhaustive |L|+|S| <= {MAXLEN}): mismatches {badl}")
