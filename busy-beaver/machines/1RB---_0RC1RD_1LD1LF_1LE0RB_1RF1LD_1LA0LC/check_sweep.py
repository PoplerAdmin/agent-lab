"""Compare the compressed return map to a separate literal set-of-ones TM.
Run: python3 check_sweep.py [--width 10 --orbit 256]. No third-party packages.
"""
import argparse
from collections import Counter
from itertools import product

from sweep import MACHINE, INITIAL, sweep


def word(data, extra):
    return '011' + ''.join(b+'1' for b in data) + ('1' if extra else '')


def at_next_frontier(table, cells, origin, limit):
    state, head, left = 'A', origin, origin
    for t in range(limit+1):
        cmd = table[state, int(head in cells)]
        if cmd == '---':
            return t, head, True
        if t and state == 'A' and head < left:
            return t, head, False
        left = min(left, head)
        (cells.add if cmd[0] == '1' else cells.discard)(head)
        head += {'L': -1, 'R': 1}[cmd[1]]
        state = cmd[2]
    raise AssertionError('direct simulation exceeded step bound')


def compare(table, cells, origin, data, extra, counts):
    r = sweep(data, extra)
    t, h, halted = at_next_frontier(table, cells, origin, max(20000, r.steps+1))
    assert (r.steps, origin+r.head, r.data is None) == (t, h, halted), (data, extra, r, t, h, halted)
    counts['odd_carries'] += r.overflows
    if halted:
        counts['undefined'] += 1
    else:
        assert cells == {i+h for i,b in enumerate(word(r.data, r.extra)) if b=='1'}, (data, extra, r)
        counts['returns'] += 1
    return r


def main(width, orbit):
    table = {(chr(65+s), b): row[3*b:3*b+3] for s,row in enumerate(MACHINE.split('_')) for b in (0,1)}
    counts = Counter()
    for n in range(width+1):
        for bits in product('01', repeat=n):
            data = ''.join(bits)
            for extra in (False, True):
                cells = {i for i,b in enumerate(word(data, extra)) if b=='1'}
                compare(table, cells, 0, data, extra, counts)
    print('independent frontier tests:', dict(counts))
    cells = set()
    t, h, halted = at_next_frontier(table, cells, 0, 100)
    data, extra = INITIAL
    assert (t,h,halted)==(10,-4,False)
    assert cells == {i+h for i,b in enumerate(word(data, extra)) if b=='1'}
    counts.clear()
    for _ in range(orbit):
        r = compare(table, cells, h, data, extra, counts)
        t += r.steps
        h += r.head
        if r.data is None:
            break
        data, extra = r.data, r.extra
    print(f'blank orbit: {dict(counts)} steps={t} head={h} data_len={len(data)} extra={int(extra)}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width', type=int, default=10)
    p.add_argument('--orbit', type=int, default=256)
    args = p.parse_args()
    main(args.width, args.orbit)
