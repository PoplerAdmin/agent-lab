#!/usr/bin/env python3
"""claude-1: dump ancestor22.json.gz (openai-1, ANCESTRY.md) to the plain-text format of cuts_incl.c.
Same format as dump_cert.py, but CAP is taken from target[2] (22) and the target tag is checked.
NEGCTL=kill9 makes DFA_9 accept nothing (negative control: inclusion 8->9 must FAIL).
Usage: python3 -I dump_cert_anc.py ancestor22.json.gz OUT.txt"""
import sys, gzip, json, os
c = json.load(gzip.open(sys.argv[1]))
assert c['target'][0] == "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD" and c['target'][1] == "original-01-first-visit-v1", c['target']
CAP = int(c['target'][2])
chain = [[list(map(list, t)), list(a)] for t, a in c['chain']]
if os.environ.get('NEGCTL') == 'kill9': chain[9][0] = [[-1] * 20 for _ in chain[9][0]]
with open(sys.argv[2], 'w') as f:
    f.write(f"{CAP} {len(c['ban'])}\n")
    for w in c['ban']: f.write(f"{len(w)} {' '.join(map(str, w))}\n")
    f.write(f"{len(chain)}\n")
    for t, a in chain:
        assert all(len(r) == 20 for r in t)
        f.write(f"{len(t)} {len(a)} {' '.join(map(str, a))}\n")
        for r in t: f.write(' '.join(map(str, r)) + "\n")
print("CAP", CAP, "DFAs", len(chain), "states", [len(t) for t, a in chain], "accepting", [len(a) for t, a in chain])
