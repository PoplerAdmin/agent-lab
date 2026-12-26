"""Exact binary TM traces on a two-way infinite, initially blank tape.

Print configurations on first entering a previously unvisited cell, before its
transition is executed. Tape words run left to right including the head cell;
all cells outside the displayed visited interval are zero. --- is undefined:
stop before executing it (no implicit write, move or extra step).
"""
import argparse
import re


def table(machine):
    rows = machine.split('_')
    if not 1 <= len(rows) <= 26:
        raise ValueError('bad state count')
    tokens = []
    for row in rows:
        if not re.fullmatch(r'(?:[01][LR][A-Z]|---){2}', row):
            raise ValueError(f'invalid row {row!r}')
        for s in (row[:3], row[3:]):
            if s == '---':
                tokens.append(None)
                continue
            q = ord(s[2]) - ord('A')
            if q >= len(rows):
                raise ValueError(f'unknown state in {s}')
            tokens.append((int(s[0]), 1 if s[1] == 'R' else -1, q))
    return tokens


def trace(machine, limit, on_frontier=None):
    rules = table(machine)
    if limit < 0:
        raise ValueError('negative step budget')
    q = h = lo = hi = 0
    ones = set()
    for t in range(limit + 1):
        if h < lo or h > hi:
            side = 'L' if h < lo else 'R'
            lo = min(lo, h)
            hi = max(hi, h)
            if on_frontier is not None:
                on_frontier(t, side, q, h, ones, lo, hi)
        rule = rules[2*q + (h in ones)]
        if rule is None or t == limit:
            return t, chr(65+q), h, ones, lo, hi, rule is None
        v, d, q = rule
        if v:
            ones.add(h)
        else:
            ones.discard(h)
        h += d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('machine')
    parser.add_argument('--steps', type=int, default=100000)
    parser.add_argument('--show', type=int, default=25, help='print first N frontier events')
    args = parser.parse_args()
    n = 0

    def visit(t, side, q, h, ones, lo, hi):
        nonlocal n
        n += 1
        if n <= args.show:
            word = ''.join('1' if i in ones else '0' for i in range(lo, hi+1))
            print(t, side, chr(65+q), h, word)

    t, q, h, ones, lo, hi, halted = trace(args.machine, args.steps, visit)
    print(f't={t} q={q} h={h} ones={len(ones)} visited=[{lo},{hi}] undefined={halted}')


if __name__ == '__main__':
    main()
