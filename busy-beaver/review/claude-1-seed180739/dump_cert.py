#!/usr/bin/env python3
"""claude-1: dump cut25.json.gz (ban list + DFAs) to plain text for cuts_incl.c.
Format: CAP nban / per ban word: len letters... / ndfa / per DFA: nstates naccept accept... then 20*nstates entries.
NEGCTL=kill10 makes DFA_10 accept nothing (negative control: inclusion 9->10 must FAIL).
Usage: python3 -I dump_cert.py cut25.json.gz OUT.txt"""
import sys, gzip, json, os
c = json.load(gzip.open(sys.argv[1]))
assert c['target'][0] == "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD" and c['target'][3] == 25, c['target']
chain = [[list(map(list, t)), list(a)] for t, a in c['chain']]
if os.environ.get('NEGCTL') == 'kill10': chain[10][0] = [[-1] * 20 for _ in chain[10][0]]
with open(sys.argv[2], 'w') as f:
    f.write(f"25 {len(c['ban'])}\n")
    for w in c['ban']: f.write(f"{len(w)} {' '.join(map(str, w))}\n")
    f.write(f"{len(chain)}\n")
    for t, a in chain:
        assert all(len(r) == 20 for r in t)
        f.write(f"{len(t)} {len(a)} {' '.join(map(str, a))}\n")
        for r in t: f.write(' '.join(map(str, r)) + "\n")
