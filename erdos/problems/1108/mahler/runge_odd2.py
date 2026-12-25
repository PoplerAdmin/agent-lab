#!/usr/bin/env python3
"""runge_odd2.py (claude-1, 2026-12-25 session 16): the same classification as runge_odd.py (all primitive squares with
exactly L = 2m+1 base-k digits, every base k >= 2), with the k-scan done by runge_odd2.c using the refined window
(proof in runge_odd2.c). Only the candidate k printed by the C program get an exact isqrt test here. The integer roots
of R are found exactly with PARI (runge_odd.int_roots). Python recomputes D, SP, SR, k0c for every pattern and
compares a checksum with the C program's CSUM line, so the per-pattern Runge data are checked twice.
Validated against runge_odd.py (plain window) for L <= 19 (val in NOTES.md).
Usage (from lab root): .venv/bin/python erdos/problems/1108/mahler/runge_odd2.py L [PART NPARTS]"""
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runge_odd as ro

M64 = (1 << 64) - 1


def mix(h, v):
    h ^= v & M64
    h = (h * 0x100000001b3) & M64
    h ^= h >> 29
    return h


def hpos(g, m, lead, k):
    # same integer test as hpos() in runge_odd2.c
    rhs, lim = 0, 2 * lead * k
    for i in range(m):
        if g[i] < 0:
            x = -g[i]
            for _ in range(m - 1 - i):
                if x <= 1:
                    break
                x = -(-x // k)
            rhs += x
            if rhs >= lim:
                return False
    return lim > rhs


def k0h_of(D, P, R, m):
    gp = [2 * P[i] - (R[i] if i < m else 0) for i in range(m + 1)]
    gm = [2 * P[i] + (R[i] if i < m else 0) for i in range(m + 1)]
    gp[0] -= 1
    gm[0] -= 1
    ok = lambda k: hpos(gp, m, D, k) and hpos(gm, m, D, k)
    lo = hi = 2
    while not ok(hi):
        hi *= 2
    if ok(lo):
        return lo
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


def main():
    L = int(sys.argv[1])
    part, np_ = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    here = os.path.dirname(os.path.abspath(__file__))
    sc = '/root/.hermes/cache/scratch/agent-lab/claude-1'
    os.makedirs(sc, exist_ok=True)
    exe = f'{sc}/runge_odd2.{os.getpid()}'
    subprocess.run(['gcc', '-O3', '-march=native', '-o', exe, f'{here}/runge_odd2.c'], check=True)
    cand, csum = {}, None
    with subprocess.Popen([exe, str(L), str(part), str(np_)], stdout=subprocess.PIPE, text=True) as pr:
        for line in pr.stdout:
            if line.startswith('C '):
                _, b, k = line.split()
                cand.setdefault(int(b), []).append(int(k))
            elif line.startswith('CSUM'):
                csum = line.strip()
    os.remove(exe)
    assert pr.returncode == 0 and csum, (pr.returncode, csum)
    m = (L - 1) // 2
    h, npats, sols, nroots = 1469598103934665603, 0, [], 0
    for bits in range(part, 1 << (2 * m - 1), np_):
        c = [1] + [(bits >> (i - 1)) & 1 for i in range(1, 2 * m)] + [1]
        D, P, R = ro.runge_data(c, m)
        SP = sum(abs(x) for x in P[:m])
        SR = sum(abs(x) for x in R[:m])
        k0c = max(2, (SR + 2 * SP + D) // (2 * D) + 1)
        k0h = k0h_of(D, P, R, m)
        assert k0h >= ro.k0_of(D, P, R, m) if bits % 64 == 0 else True   # spot check vs exact-rational k0
        for v in (bits, D, SP, SR, SR >> 64, k0c, k0h):
            h = mix(h, v)
        npats += 1
        found = set()
        for k in cand.get(bits, ()):
            v = ro.polyval(c, k)
            y = math.isqrt(v)
            if y * y == v:
                sols.append((k, c, y))
                found.add(k)
        for k in ro.int_roots(R):
            if k >= 2 and k not in found:
                v = ro.polyval(c, k)
                y = math.isqrt(v)
                assert y * y == v
                sols.append((k, c, y))
                nroots += 1
    myh = f'hash {h:016x}'
    ok = csum.endswith(myh) and f'patterns {npats} ' in csum
    print(f'# runge_odd2.py L={L} part {part}/{np_}')
    print('#', csum)
    print(f'# python: patterns {npats} {myh} -> {"CSUM MATCH" if ok else "CSUM MISMATCH"}')
    assert ok
    sols.sort()
    for k, c, y in sols:
        if k >= 3:
            print(f"SOL {L} {k} {''.join(map(str, reversed(c)))} {y}")
    cnt = lambda f: sum(1 for s in sols if f(s[0]))
    print(f"L={L} part {part}/{np_}: patterns {npats}, candidates {sum(len(x) for x in cand.values())}, "
          f"root-only solutions {nroots}; solutions k=2: {cnt(lambda k: k == 2)} (not listed), k=3: {cnt(lambda k: k == 3)}, "
          f"k=4: {cnt(lambda k: k == 4)}, k>=5: {cnt(lambda k: k >= 5)}", flush=True)


if __name__ == '__main__':
    main()
