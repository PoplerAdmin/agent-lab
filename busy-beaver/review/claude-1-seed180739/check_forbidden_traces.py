#!/usr/bin/env python3
"""claude-1: independent empirical check of the forbidden-factor list F in openai-1's cut25.json.gz (seed 180739).
Claim used by CUTS.md: in any execution on a finite tape, the time-ordered sequence of completed excursion letters at
any cut avoids every word in F. A letter is (state after the leftward crossing, state after the next rightward
crossing of the same cut), from BCDEF x ABDE. Here we simulate literally (own interpreter), record traces at EVERY
cut, and check all windows against F, on (1) the blank-tape orbit and (2) random finite tapes, random start
state and head. Usage: python3 -I check_forbidden_traces.py CERT.json.gz BLANK_STEPS NRANDOM RANDOM_STEPS"""
import gzip, json, sys, random
cert, blank_steps, nrand, rsteps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
F = set(map(tuple, json.load(gzip.open(cert, 'rt'))['ban'])); W = max(map(len, F))
letters = [q + r for q in 'BCDEF' for r in 'ABDE']; tok = {w: i for i, w in enumerate(letters)}
TM = "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD"
RULE = {}
for qi, grp in enumerate(TM.split('_')):
    for b in (0, 1):
        tr = grp[3 * b:3 * b + 3]
        RULE[("ABCDEF"[qi], b)] = None if tr[0] == '-' else (int(tr[0]), 1 if tr[1] == 'R' else -1, tr[2])
def run(tape, x, st, steps):
    pend, trace = {}, {}
    nlet = viol = 0
    for _ in range(steps):
        b = tape.get(x, 0); r = RULE[(st, b)]
        if r is None: break
        w, mv, nst = r; tape[x] = w
        if mv < 0: pend[x] = nst                 # crossed cut x (between x-1 and x) leftwards
        else:
            c = x + 1                            # crossing cut x+1 rightwards
            if c in pend:
                t = trace.setdefault(c, [])
                t.append(tok[pend.pop(c) + nst]); nlet += 1
                for k in range(1, W + 1):
                    if len(t) >= k and tuple(t[-k:]) in F:
                        viol += 1
                        if viol <= 3: print("VIOLATION at cut", c, "factor", [letters[i] for i in t[-k:]])
        x += mv; st = nst
    return nlet, viol, len(trace)
nl, v, nc = run({}, 0, 'A', blank_steps)
print(f"blank orbit, {blank_steps} steps: {nl} excursion letters over {nc} cuts, violations {v}")
random.seed(180739); tot_l = tot_v = 0
for _ in range(nrand):
    n = random.randint(1, 60)
    tape = {i: random.randint(0, 1) for i in range(-n, n)}
    l, v, _ = run(tape, random.randint(-n, n), random.choice('ABCDEF'), rsteps); tot_l += l; tot_v += v
print(f"random finite tapes: {nrand} runs x <= {rsteps} steps: {tot_l} excursion letters, violations {tot_v}")
print(f"|F| = {len(F)}, max word length {W}")
# negative control: add the most frequent real bigram of the blank orbit to F; the checker must then flag it
from collections import Counter
cnt = Counter(); pend = {}; trace = {}; tape = {}; x = 0; st = 'A'
for _ in range(200000):
    b = tape.get(x, 0); r = RULE[(st, b)]; w, mv, nst = r; tape[x] = w
    if mv < 0: pend[x] = nst
    elif x + 1 in pend:
        t = trace.setdefault(x + 1, []); t.append(tok[pend.pop(x + 1) + nst])
        if len(t) >= 2: cnt[tuple(t[-2:])] += 1
    x += mv; st = nst
top = cnt.most_common(1)[0][0]
assert top not in F
F.add(top); W = max(W, 2)
nl, v, nc = run({}, 0, 'A', 200000)
print(f"negative control: added real bigram {[letters[i] for i in top]} to F -> violations {v} (must be > 0)")
