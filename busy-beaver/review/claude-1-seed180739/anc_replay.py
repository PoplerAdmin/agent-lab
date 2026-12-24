#!/usr/bin/env python3
"""claude-1: replay one abstract cut-0 history on the ray (seed 180739 ANCESTRY review) and trace DFA_0.
Usage: python3 -I anc_replay.py ancestor22.json.gz START_BIT l1,l2,...   (letters 4*ENT+RET, BCDEF x ABDE)"""
import sys, gzip, json
TM = "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD"
RULE = {}
for qi in range(6):
    for b in range(2):
        tr = TM[7 * qi + 3 * b: 7 * qi + 3 * b + 3]
        RULE[(qi, b)] = None if tr[0] == '-' else (int(tr[0]), 1 if tr[1] == 'R' else -1, ord(tr[2]) - 65)
cert = json.load(gzip.open(sys.argv[1])); T0, ACC0 = cert['chain'][0][0], set(cert['chain'][0][1])
BAN = set(tuple(w) for w in cert['ban'])
b0 = int(sys.argv[2]); word = [int(x) for x in sys.argv[3].split(',')]
SN = 'ABCDEF'; ENTS = 'BCDEF'; RETS = 'ABDE'
def ray(c): return 1 if c == 1 else 0 if c == 2 else 1 if c in (3, 4) else (0 if c & 1 else 1)
tape = {0: b0}; get = lambda c: tape.get(c, ray(c))
pos, q, t, k, d = 0, 4, 0, 0, 0
print('word as (enter,return):', ' '.join(ENTS[l // 4] + RETS[l % 4] for l in word))
bad = [i for i in range(len(word)) for L in range(1, 4) if i + 1 >= L and tuple(word[i + 1 - L:i + 1]) in BAN]
print('F factors ending at positions:', bad)
maxc = 0
while True:
    b = get(pos); tr = RULE[(q, b)]
    if tr is None: print('HALT at', pos, 't', t); break
    w, mv, q2 = tr; tape[pos] = w; pos += mv; q = q2; t += 1
    if pos < 0:
        if k >= len(word): print('crossing beyond word, enter', SN[q]); break
        l = word[k]; assert ENTS[l // 4] == SN[q], ('enter mismatch', k, SN[q], ENTS[l // 4])
        dn = T0[d][l] if d >= 0 else -1
        print(f'  exc {k+1}: enter {SN[q]} return {RETS[l % 4]}  maxcell so far {maxc}  dfa {d}->{dn}  tape0..8', [get(c) for c in range(9)])
        d = dn; q = 'ABCDEF'.index(RETS[l % 4]); pos = 0; k += 1
        continue
    if pos > maxc:
        maxc = pos
        if pos >= 5 and pos & 1 and q == 0 and [get(pos - i) for i in (1, 2, 3, 4)] == [1, 1, 0, 0]:
            print('LETHAL first entry p', pos, 't', t, 'excursions', k, 'dfa', d, 'accepting' if d in ACC0 else 'NOT accepting'); break
