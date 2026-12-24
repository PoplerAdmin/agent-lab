#!/usr/bin/env python3
"""claude-1: INDEPENDENT checker for openai-1's CUTS.md certificate (seed 180739, cut25.json.gz).
I wrote this from the prose of CUTS.md only, without reading check_cuts.py. It uses the certificate's DATA (ban list F
and the 12 DFAs) and the literal TM string. The letter convention is index = 4*i + j over BCDEF x ABDE, the same as
in my check_forbidden_traces.py, where F was confirmed on 16.7M real letters. Each DFA is [table (rows of 20,
-1 = dead), accepting states]; the initial state is 0.

Checks (all are exhaustive reachability searches with exact counts; nothing is capped):
 (1) F closure: no single cell (start bit 0 or 1, no history) consumes an F-avoiding left word while producing a
     right word that equals a word of F.
 (2) Initial product: start with nine cells 011101101, head on the third cell in E, and nondeterministic left
     replies (left word avoids F, <= 25 letters). Every first entry into the marker (cell 9) in E with cell 7 == 0
     ("dangerous") must leave a left word accepted by DFA_0.
 (3) One-cell inclusions j -> j+1 (j = 0..10): if a cell (start bit 0/1) with left word u (F-avoiding, <= 25)
     produces a complete right word w (F-avoiding, <= 25) accepted by DFA_j, then DFA_{j+1} accepts u.
 (4) DFA_11 has no reachable accepting state.
The constraints "F-avoiding" and "<= 25" on BOTH words are legitimate: F-avoidance is proved by (1) plus the
deepest-cell induction, and "<= 25" is the hypothesis being contradicted.
Usage: python3 -I check_cuts_indep.py path/to/cut25.json.gz [j1,j2,...]   (default: all inclusions 0..10)"""
import sys, gzip, json, time
TM = "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD"
RULE = {}
for qi in range(6):
    for b in range(2):
        tr = TM[7 * qi + 3 * b: 7 * qi + 3 * b + 3]
        RULE[(qi, b)] = None if tr[0] == '-' else (int(tr[0]), 1 if tr[1] == 'R' else -1, ord(tr[2]) - 65)
ENT = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4}   # state index (B..F) -> first letter component (BCDEF)
RET = {0: 0, 1: 1, 3: 2, 4: 3}         # state index (A,B,D,E) -> second component (ABDE)
RET_STATES = [0, 1, 3, 4]
def letter(enter_state, ret_state): return 4 * ENT[enter_state] + RET[ret_state]
cert = json.load(gzip.open(sys.argv[1]))
assert cert['target'][0] == TM, cert['target']
BAN = set(tuple(w) for w in cert['ban'])
CAP = 25
chain = cert['chain']
DFA = [(c[0], set(c[1])) for c in chain]
import os
NEG = os.environ.get('NEGCTL', '')   # negative controls (must make the check FAIL): acc0 | kill10 | addban
if NEG == 'acc0': DFA[0] = (DFA[0][0], set())                        # DFA_0 accepts nothing -> (2) must fail
if NEG == 'kill10': DFA[10] = ([[-1] * 20 for _ in DFA[10][0]], DFA[10][1])  # DFA_10 accepts nothing -> 9->10 must fail
if NEG == 'addban': BAN.add((14, 14))                                 # (ED)(ED) is a real bigram -> (1) must fail
if NEG: print("NEGATIVE CONTROL", NEG)
DEAD = -1
def f_ok(hist, l):
    """hist = last <= 2 letters (tuple); True iff appending l creates no ban factor ending at l."""
    w = hist + (l,)
    return not any(w[-k:] in BAN for k in range(1, len(w) + 1))
def push(hist, l): return (hist + (l,))[-2:]

def check_F():
    bad = []
    for w in BAN:
        for b0 in (0, 1):
            # state: (k = letters of w matched, phase: 0 = between right letters, 1 = in cell, cur, bit, lhist)
            start = (0, 0, -1, b0, ())
            seen = {start}; st = [start]
            while st:
                k, ph, cur, bit, lh = st.pop()
                nxt = []
                if ph == 0:
                    if k == len(w): bad.append((w, b0)); st = []; break
                    s_state = [s for s in ENT if ENT[s] == w[k] // 4][0]
                    nxt.append((k, 1, s_state, bit, lh))
                else:
                    r = RULE[(cur, bit)]
                    if r is None: continue
                    wr, mv, nq = r
                    if mv == 1:
                        if nq in RET and RET[nq] == w[k] % 4: nxt.append((k + 1, 0, -1, wr, lh))
                    else:
                        for rq in RET_STATES:
                            l = letter(nq, rq)
                            if f_ok(lh, l): nxt.append((k, 1, rq, wr, push(lh, l)))
                for s in nxt:
                    if s not in seen: seen.add(s); st.append(s)
    return bad

def check_initial():
    tab, acc = DFA[0]
    start = ((0, 1, 1, 1, 0, 1, 1, 0, 1), 2, 4, 0, (), 0)
    seen = {start}; st = [start]; viol = []; dangerous = 0; contacts = 0
    while st:
        tape, pos, q, d, lh, n = st.pop()
        r = RULE[(q, tape[pos])]
        if r is None: continue
        wr, mv, nq = r
        t2 = tape[:pos] + (wr,) + tape[pos + 1:]
        nxt = []
        if mv == 1:
            if pos == 8:
                contacts += 1
                if nq == 4 and t2[7] == 0:
                    dangerous += 1
                    if d == DEAD or d not in acc: viol.append((t2, lh, n))
                continue
            nxt.append((t2, pos + 1, nq, d, lh, n))
        else:
            if pos > 0: nxt.append((t2, pos - 1, nq, d, lh, n))
            elif n < CAP:
                for rq in RET_STATES:
                    l = letter(nq, rq)
                    if not f_ok(lh, l): continue
                    d2 = DEAD if d == DEAD else tab[d][l]
                    nxt.append((t2, 0, rq, d2, push(lh, l), n + 1))
        for s in nxt:
            if s not in seen: seen.add(s); st.append(s)
    return len(seen), contacts, dangerous, viol

HCODE = {(): 0}
for _l in range(20): HCODE[(_l,)] = 1 + _l
for _l1 in range(20):
    for _l2 in range(20): HCODE[(_l1, _l2)] = 21 + 20 * _l1 + _l2
HDEC = {v: k for k, v in HCODE.items()}
def enc(a, rh, nr, ph, se, cur, bit, b, lh, nl):
    """pack a product state into one int (memory); se, cur, b may be -1"""
    x = a
    for v, m in ((HCODE[rh], 421), (nr, 26), (ph, 2), (se + 1, 7), (cur + 1, 7), (bit, 2), (b + 1, 8192),
                 (HCODE[lh], 421), (nl, 26)):
        x = x * m + v
    return x
def dec(x):
    x, nl = divmod(x, 26); x, lhc = divmod(x, 421); x, b1 = divmod(x, 8192); x, bit = divmod(x, 2)
    x, cur1 = divmod(x, 7); x, se1 = divmod(x, 7); x, ph = divmod(x, 2); x, nr = divmod(x, 26); a, rhc = divmod(x, 421)
    return a, HDEC[rhc], nr, ph, se1 - 1, cur1 - 1, bit, b1 - 1, HDEC[lhc], nl

def check_inclusion(j):
    ta, acca = DFA[j]; tb, accb = DFA[j + 1]
    assert len(ta) < 8192 and len(tb) < 8191
    # state: (a, rhist, nr, phase, s_enter, cur, bit, b, lhist, nl); phase 0 = head right of the cell
    seen = set(); st = []
    for b0 in (0, 1):
        s = enc(0, (), 0, 0, -1, -1, b0, 0, (), 0); seen.add(s); st.append(s)
    viol = []
    while st:
        a, rh, nr, ph, se, cur, bit, b, lh, nl = dec(st.pop())
        nxt = []
        if ph == 0:
            if a in acca and (b == DEAD or b not in accb): viol.append((a, rh, nr, bit, b, lh, nl)); continue
            if nr < CAP:
                for s_state in ENT: nxt.append((a, rh, nr, 1, s_state, s_state, bit, b, lh, nl))
        else:
            r = RULE[(cur, bit)]
            if r is None: continue
            wr, mv, nq = r
            if mv == 1:
                l = letter(se, nq)
                if f_ok(rh, l):
                    a2 = ta[a][l]
                    if a2 != -1: nxt.append((a2, push(rh, l), nr + 1, 0, -1, -1, wr, b, lh, nl))
            elif nl < CAP:
                for rq in RET_STATES:
                    l = letter(nq, rq)
                    if not f_ok(lh, l): continue
                    b2 = DEAD if b == DEAD else tb[b][l]
                    nxt.append((a, rh, nr, 1, se, rq, wr, b2, push(lh, l), nl + 1))
        for t in nxt:
            e = enc(*t)
            if e not in seen: seen.add(e); st.append(e)
    return len(seen), viol

def reachable_accepting(j):
    tab, acc = DFA[j]; seen = {0}; st = [0]
    while st:
        x = st.pop()
        for y in tab[x]:
            if y != -1 and y not in seen: seen.add(y); st.append(y)
    return sorted(seen & acc)

t0 = time.time()
print(f"certificate: target {cert['target']}, |F| = {len(BAN)}, DFA sizes {[len(t) for t, _ in DFA]}, "
      f"accepting counts {[len(a) for _, a in DFA]}")
assert all(len(row) == 20 for t, _ in DFA for row in t)
bad = check_F()
print(f"(1) F closure: {'PASS' if not bad else 'FAIL ' + str(bad[:3])}  ({time.time() - t0:.1f} s)")
n, c, dgr, viol = check_initial()
print(f"(2) initial product: {n} states, {c} contact events, {dgr} dangerous, "
      f"{'PASS' if not viol else 'FAIL ' + str(viol[:2])}  ({time.time() - t0:.1f} s)")
ok = not bad and not viol
JS = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else list(range(11))
for j in JS:
    n, viol = check_inclusion(j)
    print(f"(3) inclusion {j} -> {j + 1}: {n} product states, {'PASS' if not viol else 'FAIL ' + str(viol[:2])}  "
          f"({time.time() - t0:.1f} s)", flush=True)
    ok = ok and not viol
ra = reachable_accepting(11)
print(f"(4) DFA_11 reachable accepting states: {ra} -> {'PASS' if not ra else 'FAIL'}")
ok = ok and not ra
print("OVERALL:", ("PASS" if ok else "FAIL") + ("" if JS == list(range(11)) else f" (inclusions checked: {JS} only)"))
