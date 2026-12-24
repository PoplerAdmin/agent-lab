#!/usr/bin/env python3
"""claude-1: INDEPENDENT check of the initial product of openai-1's ANCESTRY.md certificate (seed 180739,
ancestor22.json.gz), written from the ANCESTRY.md prose only (check_ancestry_cuts.py / ancestry_cuts.py NOT read).
Only the certificate DATA (ban list F, DFA_0) is used.

Claim checked: on the ray (birth E head at cell 0 holding either bit, cells 1.. = 1011(01)^inf, the left half
abstracted by nondeterministic cut-0 replies), every first entry into an odd cell p >= 5 in state A with cells
p-1, p-2, p-3, p-4 = 1, 1, 0, 0 ("lethal") that is reachable with a cut-0 word of <= CAP (22) completed
excursions, the word avoiding F, leaves a cut-0 word accepted by DFA_0.

Letters (same convention as check_cuts_indep.py, where it was confirmed on real excursions): a completed
excursion through cut (x-1 | x) is (state on arriving at cell -1) x (state on arriving back at cell 0),
index = 4*ENT + RET over BCDEF x ABDE.

Termination of deterministic stretches between crossings (my own criterion; proof in REVIEW.md):
 * glide: two records (first entries) at cells c1 < c2, both odd and >= 5, same state, same W bits behind, and the
   head never left of c1 - W in between  =>  the run repeats translated forever, never crosses cut 0 again, and
   its lethal records are translates of those in (c1, c2], which were already checked. Discard.
 * halt (C reads 0): branch ends (no lethal record afterwards).
 * a lethal record ends the branch (the ray then halts six steps later).
 * any stretch longer than STEPCAP steps or wider than WIDTHCAP cells raises an error (no silent caps).
Usage: python3 -I anc_initial_indep.py ancestor22.json.gz [W]
Env NEGCTL=acc0 (DFA_0 accepts nothing: must FAIL), NEGCTL=cap21 (CAP-1: informative only)."""
import sys, gzip, json, os
TM = "1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD"
RULE = {}
for qi in range(6):
    for b in range(2):
        tr = TM[7 * qi + 3 * b: 7 * qi + 3 * b + 3]
        RULE[(qi, b)] = None if tr[0] == '-' else (int(tr[0]), 1 if tr[1] == 'R' else -1, ord(tr[2]) - 65)
A, B, C, D, E, F = range(6)
ENT = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4}
RET = {0: 0, 1: 1, 3: 2, 4: 3}
cert = json.load(gzip.open(sys.argv[1]))
assert cert['target'][0] == TM and cert['target'][1] == "original-01-first-visit-v1", cert['target']
CAP = int(cert['target'][2])
W = int(sys.argv[2]) if len(sys.argv) > 2 else 5
assert W >= 4
BAN = set(tuple(w) for w in cert['ban'])
MAXB = max(len(w) for w in BAN)
T0, ACC0 = cert['chain'][0][0], set(cert['chain'][0][1])
NEG = os.environ.get('NEGCTL', '')
if NEG == 'acc0': ACC0 = set()
if NEG == 'cap21': CAP -= 1
if NEG: print("NEGATIVE/VARIANT CONTROL", NEG)
STEPCAP, WIDTHCAP = 2_000_000, 4000
GLIDECHK = int(os.environ.get('GLIDECHK', '0'))
stats_glidechk = [0]

def ray(c):
    if c == 1: return 1
    if c == 2: return 0
    if c in (3, 4): return 1
    return 0 if c & 1 else 1

def f_ok(hist, l):
    w = hist + (l,)
    return not any(w[-k:] in BAN for k in range(1, len(w) + 1))

def run_segment(tape, q):
    """Head at cell 0 in state q, tape = list of cells 0..len-1 (beyond: ray). Simulate until an event.
    Returns ('cross', enter_state, tape) | ('lethal', p) | ('halt',) | ('glide',)."""
    tape = list(tape)
    pos, steps = 0, 0
    maxc = len(tape) - 1
    recs = {}          # key -> list of (cell, record index)
    recmin = []        # recmin[r] = min head position between record r-1 and record r
    curmin = 0
    while True:
        b = tape[pos]
        tr = RULE[(q, b)]
        if tr is None: return ('halt',)
        w, mv, q = tr
        tape[pos] = w
        pos += mv; steps += 1
        if pos < 0: return ('cross', q, tape)
        curmin = min(curmin, pos)
        if pos > maxc:
            maxc = pos
            tape.append(ray(pos))
            if pos > WIDTHCAP: raise RuntimeError('WIDTHCAP')
            recmin.append(curmin); curmin = pos
            r = len(recmin) - 1
            if pos >= 5 and (pos & 1):
                if q == A and tape[pos - 1] == 1 and tape[pos - 2] == 1 and tape[pos - 3] == 0 and tape[pos - 4] == 0:
                    return ('lethal', pos)
            if pos >= 5 and (pos & 1) and pos >= W:
                key = (q, tuple(tape[pos - W:pos]))
                lst = recs.setdefault(key, [])
                for (c1, r1) in lst:
                    if min(recmin[r1 + 1:r + 1]) >= c1 - W:
                        if GLIDECHK:  # empirical check of the glide lemma: keep running GLIDECHK more cells
                            p2, q2, tp = pos, q, list(tape)
                            while p2 < pos + GLIDECHK:
                                tr2 = RULE[(q2, tp[p2])]
                                assert tr2 is not None, 'glide halted'
                                tp[p2] = tr2[0]; p2 += tr2[1]; q2 = tr2[2]
                                assert p2 >= c1 - W, 'glide left its footprint'
                                if p2 == len(tp):
                                    tp.append(ray(p2))
                                    assert not (p2 & 1 and q2 == A and tp[p2-4:p2] == [0, 0, 1, 1]), 'lethal after glide'
                            stats_glidechk[0] += 1
                        return ('glide',)
                lst.append((pos, r))
        if steps > STEPCAP: raise RuntimeError('STEPCAP')

def main():
    start = [((b0,), E, 0, (), 0) for b0 in (0, 1)]
    seen = set(start); stack = list(start)
    parent = {n0: None for n0 in start}
    stats = {'nodes': 0, 'lethal_ok': 0, 'lethal_bad': 0, 'halt': 0, 'glide': 0, 'cross': 0, 'capped': 0}
    lethal_p = {}
    maxw = 0
    while stack:
        tape, q, d, hist, n = stack.pop()
        stats['nodes'] += 1
        ev = run_segment(tape, q)
        if ev[0] == 'lethal':
            ok = d >= 0 and d in ACC0
            stats['lethal_ok' if ok else 'lethal_bad'] += 1
            lethal_p[ev[1]] = lethal_p.get(ev[1], 0) + 1
            if (not ok and stats['lethal_bad'] <= 5) or (ok and os.environ.get('SHOWOK') and stats['lethal_ok'] <= 2):
                word = []; cur = (tape, q, d, hist, n); b0 = None
                while parent[cur] is not None:
                    cur, l = parent[cur]; word.append(l)
                word.reverse(); b0 = cur[0][0]
                print('  VIOLATION: lethal p' if not ok else '  accepted lethal (positive example): p', ev[1], 'excursions', n, 'dfa', d, 'start bit', b0, 'word', word)
            continue
        if ev[0] in ('halt', 'glide'): stats[ev[0]] += 1; continue
        _, qe, nt = ev
        stats['cross'] += 1
        if n + 1 > CAP: stats['capped'] += 1; continue
        # NOTE: no normalisation of trailing ray-equal cells: len(tape)-1 is the max visited cell, which decides
        # first entries (a first version stripped them and produced false 'lethal' records on revisits).
        maxw = max(maxw, len(nt))
        for qr in (A, B, D, E):
            l = 4 * ENT[qe] + RET[qr]
            if not f_ok(hist, l): continue
            d2 = T0[d][l] if d >= 0 else -1
            node = (tuple(nt), qr, d2, (hist + (l,))[-(MAXB - 1):] if MAXB > 1 else (), n + 1)
            if node not in seen: seen.add(node); stack.append(node); parent[node] = ((tape, q, d, hist, n), l)
    print('CAP', CAP, 'W', W, 'stats', stats, 'max stored tape width', maxw)
    print('lethal records by p:', dict(sorted(lethal_p.items())))
    if GLIDECHK: print('glide lemma empirically re-checked on', stats_glidechk[0], 'glides for', GLIDECHK, 'further cells each: OK')
    verdict = 'PASS' if stats['lethal_bad'] == 0 else 'FAIL'
    print('initial product:', verdict)
    return 0 if verdict == 'PASS' else 3

if __name__ == '__main__':
    sys.exit(main())
