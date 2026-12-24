#!/usr/bin/env python3
"""claude-1 (2026-12-24): large-neighbourhood search with exact CP-SAT re-optimisation for AE problem 59
(no isosceles triangle, flat ones included, in the n x n grid {0..n-1}^2).

State: a valid set S, invariant under the symmetry group G (G=4: x -> n-1-x and y -> n-1-y; G=2: y -> n-1-y; G=1).
Step: choose a window of orbits (a random rectangle of orbit representatives). Points of S outside the window are
fixed. One Boolean per window orbit; every isosceles triple of cells (fixed or window, at least one window cell,
any apex) gives the clause "not all of its window orbits". CP-SAT (one worker) maximises the number of window orbits.
A strictly larger optimum is an improvement. An equal one is accepted as a plateau move, which diversifies.
Every accepted set is re-verified from scratch with verify.py's rule (pairwise distinct squared distances per apex)
before being written. Best-so-far is checkpointed atomically to OUT (only if larger than the seed).
Usage: lns_cpsat.py SEED_FILE N G OUT SECONDS [win_w(or lo-hi) win_h step_time rng_seed]   (SEED_FILE greedyK: random greedy seed K)
Env MODE=destroy: instead of a window, destroy win_w orbits of S nearest a random centre and free EVERY orbit that
has no conflict with the remaining fixed points (exact repair over the whole grid)."""
import sys, os, time, random
import numpy as np
from ortools.sat.python import cp_model

def load(path):
    return [tuple(map(int, l.split()[:2])) for l in open(path) if l.strip() and not l.startswith('#')]

def valid(pts):
    P = np.array(pts, dtype=np.int64)
    if len(set(pts)) != len(pts): return False
    for i in range(len(P)):
        d = ((P - P[i]) ** 2).sum(1)
        d = np.delete(d, i)
        if len(np.unique(d)) != len(d): return False
    return True

def orbit(c, n, G):
    x, y = c
    if G == 1: o = {(x, y)}
    elif G == 2: o = {(x, y), (x, n - 1 - y)}
    else: o = {(x, y), (n - 1 - x, y), (x, n - 1 - y), (n - 1 - x, n - 1 - y)}
    return tuple(sorted(o))

def main():
    seedf, n, G, out, secs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], float(sys.argv[5])
    wspec = sys.argv[6] if len(sys.argv) > 6 else '12'
    wlo, whi = (map(int, wspec.split('-')) if '-' in wspec else (int(wspec), int(wspec)))
    ww = wlo
    wh = int(sys.argv[7]) if len(sys.argv) > 7 else 12
    st = float(sys.argv[8]) if len(sys.argv) > 8 else 8.0
    rng = random.Random(int(sys.argv[9]) if len(sys.argv) > 9 else 1)
    if seedf.startswith('greedy'):
        # random greedy G-invariant seed: add orbits in random order while the set stays valid
        gr = random.Random(int(seedf[6:] or 1)); cand = sorted({orbit((x, y), n, G) for x in range(n) for y in range(n)})
        cand = [o for o in cand if len(o) == G]
        FR = int(os.environ.get('FRAME', '0'))
        if FR: cand = [o for o in cand if min(min(x, y, n - 1 - x, n - 1 - y) for x, y in o) < FR]
        gr.shuffle(cand); S = []; dsets = []
        d2 = lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
        for o in cand:
            T = S + list(o); ok = True; newd = [set() for _ in T]
            for i, b in enumerate(T):           # incremental: only distances involving new points can collide
                old = dsets[i] if i < len(S) else None
                for q in (o if i < len(S) else T):
                    if q == b: continue
                    dd = d2(b, q)
                    if dd in newd[i] or (old is not None and dd in old): ok = False; break
                    newd[i].add(dd)
                if not ok: break
            if ok:
                S = T; dsets = [(dsets[i] | newd[i]) if i < len(dsets) else newd[i] for i in range(len(T))]
        assert valid(S)
    else:
        S = load(seedf)
    assert valid(S), 'seed invalid'
    orbs = {orbit(c, n, G) for c in S}
    assert sum(len(o) for o in orbs) == len(S), 'seed not G-invariant'
    best = len(S); seed_size = len(S)
    # orbit representatives domain
    rx = (n + 1) // 2 if G == 4 else n
    ry = (n + 1) // 2 if G >= 2 else n
    global DESTROY, ALLC, ALLORB
    DESTROY = os.environ.get('MODE', 'window') == 'destroy'
    global VERB
    VERB = bool(os.environ.get('VERB'))
    ALLC = np.array([(x, y) for x in range(n) for y in range(n)], dtype=np.int64)
    ALLORB = sorted({orbit((x, y), n, G) for x in range(n) for y in range(n)} )
    ALLORB = [o for o in ALLORB if len(o) == G]
    FRAME = int(os.environ.get('FRAME', '0'))   # restrict free orbits to boundary distance < FRAME (0 = no limit)
    if FRAME: ALLORB = [o for o in ALLORB if min(min(x, y, n - 1 - x, n - 1 - y) for x, y in o) < FRAME]
    print('candidate orbit universe', len(ALLORB), 'FRAME', FRAME, flush=True)
    t0 = time.time(); it = 0; impr = 0; plateau = 0
    print(f'seed {seedf}: {len(S)} points, {len(orbs)} orbits, G={G}, window {ww}x{wh}, step {st}s', flush=True)
    while time.time() - t0 < secs:
        it += 1
        ww = rng.randint(wlo, whi)
        if DESTROY:
            # destroy r orbits of S nearest to a random centre (r = ww), free every orbit compatible with the rest
            x0 = rng.randrange(rx); y0 = rng.randrange(ry)
            ol = sorted(orbs, key=lambda o: min((c[0]-x0)**2 + (c[1]-y0)**2 for c in o) + rng.random())
            dest = set(ol[:ww])
            fixed_orbs = [o for o in orbs if o not in dest]
            Pf = np.array([c for o in fixed_orbs for c in o], dtype=np.int64).reshape(-1, 2)
            # vectorised single-conflict filter over all cells
            D = ((ALLC[:, None, :] - Pf[None, :, :]) ** 2).sum(2)          # cells x fixed
            Ds = np.sort(D, axis=1)
            bad = ((np.diff(Ds, axis=1) == 0).any(1) | (D == 0).any(1)) if len(Pf) else np.zeros(len(ALLC), dtype=bool)
            DF = ((Pf[:, None, :] - Pf[None, :, :]) ** 2).sum(2)
            lut = np.zeros((len(Pf), 2 * n * n + 1), dtype=bool)
            for j in range(len(Pf)): lut[j, DF[j]] = True; lut[j, 0] = False
            if len(Pf): bad |= lut[np.arange(len(Pf))[None, :], D].any(1)     # apex at a fixed point
            badset = {tuple(c) for c in ALLC[bad].tolist()}
            win = {o for o in ALLORB if not any(c in badset for c in o)} | dest
            cur_in = [o for o in orbs if o in dest]
        else:
            x0 = rng.randrange(0, max(1, rx - ww + 1)); y0 = rng.randrange(0, max(1, ry - wh + 1))
            win = set()
            for x in range(x0, min(rx, x0 + ww)):
                for y in range(y0, min(ry, y0 + wh)):
                    o = orbit((x, y), n, G)
                    if len(o) == ({4: 4, 2: 2, 1: 1}[G]): win.add(o)   # skip degenerate orbits (odd n centre lines)
            fixed_orbs = [o for o in orbs if o not in win]
            cur_in = [o for o in orbs if o in win]
        P = [c for o in fixed_orbs for c in o]
        W = sorted(win)
        cells = P + [c for o in W for c in o]
        owner = [-1] * len(P) + [k for k, o in enumerate(W) for _ in o]
        C = np.array(cells, dtype=np.int64); own = np.array(owner)
        nP = len(P)
        clauses = set(); forb = set()
        for b in range(len(cells)):
            d = ((C - C[b]) ** 2).sum(1)
            d[b] = -1
            idx = np.argsort(d, kind='stable'); ds = d[idx]
            # groups of equal distance
            brk = np.flatnonzero(np.diff(ds)) + 1
            starts = np.concatenate(([0], brk)); ends = np.concatenate((brk, [len(ds)]))
            mult = ends - starts
            for s0, e0 in zip(starts[mult > 1], ends[mult > 1]):
                if ds[s0] < 0: continue
                grp = idx[s0:e0]
                if b < nP and (grp < nP).all(): continue
                gl = grp.tolist()
                for i in range(len(gl)):
                    for j in range(i + 1, len(gl)):
                        a, c = gl[i], gl[j]
                        if b < nP and a < nP and c < nP: continue
                        ow = {owner[t] for t in (a, b, c) if owner[t] >= 0}
                        if len(ow) == 1: forb.add(next(iter(ow)))
                        else: clauses.add(tuple(sorted(ow)))
        m = cp_model.CpModel()
        v = [m.NewBoolVar(f'v{k}') for k in range(len(W))]
        for k in forb: m.Add(v[k] == 0)
        nc = 0
        for cl in clauses:
            if any(k in forb for k in cl): continue
            m.AddBoolOr([v[k].Not() for k in cl]); nc += 1
        # primary: number of orbits; secondary: random weights (< 1 orbit in total) so that equal-size optima differ
        wts = [rng.randrange(0, 1000) for _ in v]
        m.Maximize(sum(v) * (1000 * len(v) + 1) + sum(w * x for w, x in zip(wts, v)))
        cur_set = set(cur_in)
        for k, o in enumerate(W): m.AddHint(v[k], 1 if o in cur_set else 0)
        sol = cp_model.CpSolver()
        sol.parameters.max_time_in_seconds = st
        sol.parameters.num_workers = 1
        sol.parameters.random_seed = rng.randrange(1 << 30)
        tb = time.time(); r = sol.Solve(m); tsolve = time.time() - tb
        if r not in (cp_model.OPTIMAL, cp_model.FEASIBLE): continue
        newin = [W[k] for k in range(len(W)) if sol.Value(v[k])]
        if len(newin) < len(cur_in): continue
        cand_orbs = set(fixed_orbs) | set(newin)
        cand = sorted(c for o in cand_orbs for c in o)
        if not valid(cand):
            print('  !! CP-SAT solution failed verification (bug)', flush=True); continue
        if len(newin) > len(cur_in): impr += 1
        elif set(newin) != cur_set: plateau += 1
        orbs = cand_orbs
        if len(cand) > best:
            best = len(cand)
            tmp = out + '.tmp'
            with open(tmp, 'w') as f:
                f.write(f'# claude-1 lns_cpsat.py n={n} G={G} size {best} (seed {seedf}, {seed_size})\n')
                for c in cand: f.write(f'{c[0]} {c[1]}\n')
            os.replace(tmp, out)
        if it % 5 == 0 or len(newin) > len(cur_in) or VERB:
            print(f'[{time.time()-t0:6.0f}s] it {it} {"destroy" if DESTROY else "window"} ({x0},{y0}) orbits {len(W)} forb {len(forb)} clauses {nc} '
                  f'status {sol.StatusName(r)} window {len(cur_in)}->{len(newin)} size {len(cand)} best {best} '
                  f'impr {impr} plateau {plateau} solve {tsolve:.1f}s', flush=True)
    print(f'done: best {best} (seed {seed_size}), iterations {it}, improvements {impr}, plateau moves {plateau}')

if __name__ == '__main__':
    main()
