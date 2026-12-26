"""Seed 180739: certified lower costs for first entry into an original 01.
Run e.g. python3 ray_weights.py 9.  The certificate is a sparse min-plus
summary table; generated in memory, then all its Bellman inequalities are
checked independently of the agenda. Infinity means missing. No time cutoff.
"""
import argparse
from collections import deque
from heapq import heappop, heappush

from return_map import MACHINE

OPS = tuple(None if ins == '---' else (int(ins[0]), ins[1], ord(ins[2])-65)
            for row in MACHINE.split('_') for ins in (row[:3], row[3:]))


def summaries(k):
    """Source 2*(q*n+m)+b, destination r*n+v. Low memory bit is nearest.
    Popping an abstract left bit guesses only the newly uncovered far bit.
    """
    n = 1 << k
    add = [((2*m)%n, (2*m+1)%n) for m in range(n)]
    left = [[(m//2,m&1), ((m+n)//2,m&1)] for m in range(n)]
    return solve_graph(add, left)


def solve_graph(add, left, cap=None):
    n = len(add)
    done = [{} for _ in range(12*n)]
    pending = [{} for _ in done]
    callers = [[] for _ in done]
    waiting = [{} for _ in done]
    heap = []

    def offer(s, e, c):
        if e not in done[s] and c < pending[s].get(e, c+1):
            pending[s][e] = c
            heappush(heap, (c, s, e))

    for s in range(len(done)):
        control, b = divmod(s, 2)
        q, m = divmod(control, n)
        op = OPS[2*q+b]
        if op is None:
            continue
        w, d, r = op
        if d == 'R':
            offer(s, r*n+add[m][w], 1)
        else:
            for v, bit in left[m]:
                callers[2*(r*n+v)+bit].append((s, w))
    settled = 0
    while heap:
        c, s, e = heappop(heap)
        if c != pending[s].get(e):
            continue
        del pending[s][e]
        done[s][e] = c
        settled += 1
        if cap is not None and settled+len(heap)>cap:
            raise OverflowError('weighted summary budget')
        for outer, first in waiting[s].items():
            offer(outer, e, first+c)
        for outer, w in callers[s]:
            second = 2*e+w
            if outer in waiting[second]:  # first settled child has least cost
                continue
            waiting[second][outer] = 1+c
            for dest, other in done[second].items():
                offer(outer, dest, 1+c+other)
    return done


def check_table(k, table):
    # Deliberately do not refer to callers, waiting or the agenda. Enumerate
    # each direct and each composable two-child derivation from the literal TM.
    n = 1 << k
    if len(table) != 12*n or any(not 0 <= e < 6*n or v <= 0
                                for row in table for e, v in row.items()):
        raise ValueError('malformed table')
    comparisons = 0
    for q, row in enumerate(MACHINE.split('_')):
        for b in (0, 1):
            instr = row[3*b:3*b+3]
            if instr == '---':
                continue
            r, w = ord(instr[2])-65, int(instr[0])
            for m in range(n):
                lhs = table[2*(q*n+m)+b]
                if instr[1] == 'R':
                    e = r*n+(((m<<1)|w)&(n-1))
                    if lhs.get(e, 2) > 1:
                        raise ValueError('missing direct bound')
                    comparisons += 1
                    continue
                for bit in (0, 1):
                    v = (bit<<(k-1)) | (m>>1)
                    for middle, a in table[(r*n+v)*2 + (m%2)].items():
                        for end, c in table[middle*2+w].items():
                            if lhs.get(end, a+c+2) > 1+a+c:
                                raise ValueError('first-pop triangle inequality failed')
                            comparisons += 1
    return comparisons


def step(vec, bits, table, viable=None):
    out = {}
    for s, d in vec.items():
        for b in bits:
            for e, c in table[2*s+b].items():
                if viable is not None and e not in viable:
                    continue
                w = d+c
                if w < out.get(e, w+1):
                    out[e] = w
    return out


def goals(k, kind):
    n = 1 << k
    if kind == '01':  # q=A; nearest four behind it 1100 (low four bits = 3)
        return {m for m in range(n) if m%16 == 3}, 5
    if kind == '001':  # q=D, nearest three 100
        return {3*n+m for m in range(n) if m%8 == 1}, 7
    if kind == '0001':  # q=E and second bit back zero
        return {4*n+m for m in range(n) if not m&2}, 7
    raise ValueError('invalid kind')


def viable_sets(k, table, goal):
    # Backward graph on alternating virgin input. A state at parity p has
    # first-pop edges on symbol 1-p to parity 1-p. Target has odd parity.
    n = 6*(1<<k)
    rev = [[] for _ in range(2*n)]
    for p in (0, 1):
        for s in range(n):
            for e in table[2*s+1-p]:
                rev[(1-p)*n+e].append(p*n+s)
    todo = deque(n+e for e in goal)
    seen = set(todo)
    while todo:
        for s in rev[todo.popleft()]:
            if s not in seen:
                seen.add(s)
                todo.append(s)
    return {s for s in seen if s<n}, {s-n for s in seen if s>=n}


def profile(k, table, kind='01', cap=512):
    goal, pmin = goals(k, kind)
    even, odd = viable_sets(k, table, goal)
    n = 1 << k
    v = {4*n+m: 0 for m in range(n)}  # E, any actual left half
    for h in range(pmin):
        v = step(v, (0,1) if h == 0 else ((h%2 if h<=3 else 1-h%2),), table)
    v = {s:c for s,c in v.items() if s in odd}
    seen = {}
    bounds = []
    for j in range(cap):
        if not v:
            return bounds, j, 1, None
        off = min(v.values())
        shape = frozenset((s,c-off) for s,c in v.items())
        if shape in seen:
            i, base = seen[shape]
            return bounds, i, j-i, off-base
        seen[shape] = j, off
        bounds.append(min((v[s] for s in goal & v.keys()), default=None))
        v = step(step(v, (0,), table, even), (1,), table, odd)
    raise RuntimeError('no certified period within cap')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('k', type=int, default=9, nargs='?')
    args = parser.parse_args()
    if not 4 <= args.k <= 12:
        parser.error('require 4 <= k <= 12')
    tab = summaries(args.k)
    print('k', args.k, 'finite facts', sum(map(len, tab)),
          'checked inequalities', check_table(args.k, tab), flush=True)
    for kind in ('01', '001', '0001'):
        bs, i, per, delta = profile(args.k, tab, kind)
        print(kind, 'initial lower costs', bs, 'period starts at index', i,
              'period', per, 'increment', delta)
