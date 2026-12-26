#!/usr/bin/env python3
"""Session 29 (claude-1): survey of the OPEN branches of still-open reducible patterns (L = 10 / 12), joining red_branches'
A-lines with branch_rank0's BR lines (descent of the odd-degree branch curve M). For every open pattern and A-line, print
the OPEN branches and their status: closed by branch_rank0, 'rank r < genus' (Chabauty-able by grrg once r independent
generators are known), or other. A pattern is a grrg CANDIDATE when some A-line has every open branch closed or
Chabauty-able, with M having at most two Q-factors (grrg handles J(Q)[2] = 0 or Z/2). Informational only (no claims).
Usage: branch_survey.py L
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
L = int(sys.argv[1])
RBF = f"{HERE}/out_red_branches_L10.txt" if L == 10 else f"{os.path.dirname(HERE)}/L12/out_red_branches_L12.txt"
STF = f"{HERE}/out_l10_status.txt" if L == 10 else f"{os.path.dirname(HERE)}/L12/out_l12_status.txt"
st = open(STF).read()
if L == 10:
    openp = set(re.findall(r"^  (\d{10}):", st, re.M))
else:
    m = re.search(r"open reducible patterns: (\[.*?\])", st)
    openp = set(eval(m.group(1)))
br = {}
for d_ in (5, 7, 9):
    fn = f"{HERE}/out_branch_rank0_L{L}_d{d_}.txt"
    if not os.path.exists(fn) and os.path.exists(fn + ".tmp"):
        fn += ".tmp"  # stage still running (partial; informational)
    if not os.path.exists(fn):
        continue
    for line in open(fn):
        if line.startswith("BR "):
            parts = [p.strip() for p in line[3:].split("|")]
            pat, A, d = parts[0], parts[1][4:], int(parts[2][4:])
            br[(pat, A, d)] = parts
cur = None
cands = []
exc = []
nlines = 0
for line in open(RBF):
    m = re.match(r"pattern (\d+): f = .*: OPEN", line)
    if m:
        cur = m.group(1) if m.group(1) in openp else None
        continue
    if line.startswith("pattern"):
        cur = None
        continue
    m = re.match(r"\s+A = (.*?) \(Res = (\d+)\): (.*)$", line)
    if not (cur and m):
        continue
    A, items = m.group(1), m.group(3)
    opens = [int(x) for x in re.findall(r"d = (\d+): OPEN", items)]
    stat = []
    ok = True
    exact = True
    for d in opens:
        b = br.get((cur, A, d))
        if b is None:
            stat.append(f"d={d}: no BR line (odd side degree < 5 or > MAXDEG)"); ok = False
            continue
        verdict, M, summ = b[-1], b[4][4:], b[5]
        n = int(re.search(r"X\^(\d+)", M).group(1)) if "X^" in M else 1
        g = (n - 1) // 2
        mm = re.search(r"dim J\[2\] = (\d+), (\d+) <= rank <= (\d+)", summ)
        if "CLOSED" in verdict:
            stat.append(f"d={d}: CLOSED(rank0)")
        elif mm and int(mm.group(3)) < g and int(mm.group(1)) <= 1:
            stat.append(f"d={d}: Chabauty-able{' EXACT' if mm.group(2) == mm.group(3) else ''} (g={g}, rank in [{mm.group(2)},{mm.group(3)}], J[2] dim {mm.group(1)}) M = {M}")
            exact = exact and mm.group(2) == mm.group(3)
        else:
            stat.append(f"d={d}: other ({summ[:60]}; {verdict[:40]})"); ok = False
    nlines += 1
    tag = ("CANDIDATE-EXACT" if exact else "CANDIDATE") if ok and opens else "-"
    if ok and opens and exact:
        exc.append(cur)
    print(f"{cur} | A = {A} | open d = {opens} | {tag}")
    for s in stat:
        print("     " + s)
    if ok and opens:
        cands.append(cur)
print(f"=> L = {L}: {len(openp)} open patterns; grrg candidates (some A-line fully closed/Chabauty-able): "
      f"{len(set(cands))}: {sorted(set(cands))}; with every open branch of EXACT rank: {sorted(set(exc))}")
