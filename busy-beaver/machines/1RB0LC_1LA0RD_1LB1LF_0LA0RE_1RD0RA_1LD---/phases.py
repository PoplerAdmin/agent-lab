"""Exact right/left phases of BB6 seed 105641. See NOTES.md. Python integers only.
Gaps are in physical order; word is head-first, with implicit zero padding.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Section:
    gaps: tuple
    word: str
    marker: int = 0
    mode: str = 'D'


def phase(c):
    """One right phase and left response. Return (new Section, raw cost).

    F is terminal; marker then means the physical head on the undefined 1.
    In F mode the left stack ends at that 1, word lies strictly to its right.
    """
    w = list(reversed(c.word.rstrip('0')))
    g = list(c.gaps)
    p, q, cost = c.marker, c.mode, 0
    if q not in ('B', 'D', 'L'):
        raise ValueError(q)
    while q != 'L':
        k = 0
        lim = 3 if q == 'D' else 4
        while k < lim and w and w[-1] == '1':
            w.pop(); k += 1
        if k < lim and w:
            assert w.pop() == '0'
        if k == 0:
            w.append('1' if q == 'B' else '0'); cost += 1; q = 'L'
        elif q == 'B' and k == 1:
            g.append(0); p += 1; w.append('1'); cost += 4; q = 'L'
        elif q == 'D' and k == 3:
            w.extend('011'); cost += 5; q = 'L'
        elif q == 'B' and k == 4:
            g.extend((0, 2)); p += 4; cost += 10; q = 'D'
        else:
            g.append(k); p += k + 1; cost += k + 1
            q = 'D' if k == lim - 2 else 'B'
    while True:
        a = g.pop() if g else None
        if a is None or a >= 3:
            if a is not None: g.append(a-3)
            g.append(2); cost += 7; q = 'D'; break
        if a == 1:
            if g: g[-1] += 2
            cost += 5; q = 'D'; break
        if a == 2:
            w.extend('011'); p -= 3; cost += 3; continue
        f = g.pop() if g else None
        if f == 0:
            w.extend('01'); p -= 2; cost += 2; q = 'F'; break
        if f == 1:
            if g: g[-1] += 2
            w.append('0'); p -= 1; cost += 5; continue
        if f == 2:
            w.extend('0110'); p -= 4; cost += 4; continue
        if f is not None: g.append(f-3)
        w.extend('0111'); p -= 4; cost += 6
    return Section(tuple(g), ''.join(reversed(w)).rstrip('0'), p, q), cost


def cold():
    # A0 -> B with a single marker at 0.
    return Section((), '', 0, 'B'), 1
