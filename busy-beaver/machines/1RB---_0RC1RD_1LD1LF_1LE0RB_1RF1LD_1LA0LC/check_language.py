"""Verify the single-frontier quotient against individual raw TM passages,
and the closed-form slice against raw, quotient, and run-coded evaluations.
From this directory: python3 check_language.py. No third-party dependencies.
"""
from collections import Counter
from itertools import groupby, product
from random import Random

from quotient import cell, scan, scan_runs


M = '1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC'
TABLE = {(chr(65+i), b): row[3*b:3*b+3] for i, row in enumerate(M.split('_')) for b in (0, 1)}


def raw_check(w, extra, counts):
    tape = '011'+''.join(x+'1' for x in w)+'1'*extra
    ones = {i for i, b in enumerate(tape) if b == '1'}
    h, q, t = 0, 'A', 0

    def step():
        nonlocal h, q, t
        rule = TABLE[q, h in ones]
        assert rule != '---', (w, extra, h, t)
        (ones.add if rule[0]=='1' else ones.discard)(h)
        h += 1 if rule[1]=='R' else -1
        q = rule[2]
        t += 1

    def check(s):
        length = max(ones)-h
        z = length-sum(i>h for i in ones)
        assert s == (q, length, z), (w, extra, h, t, s, q, length, z)
        counts['checked raw checkpoints'] += 1

    for _ in range(3+sum(2 if x=='1' else 6 for x in w)+(5 if extra else 7)):
        step()
    assert h == 2*len(w)
    s = ('D', 4, 0) if extra else ('C', 4, 2)
    check(s)
    while h > 0:
        start = h
        s = cell(*s, int(h in ones))
        while h >= start:
            step()
        check(s)
        if q == 'A':
            assert TABLE[q, h in ones] == '---'
            break
    assert scan(reversed(w), extra) == s
    rle = [(x, sum(1 for _ in g)) for x, g in groupby(reversed(w))]
    assert scan_runs(rle, extra) == s
    if q != 'A':
        while q != 'A':
            assert h >= -4
            step()
        assert h < 0 and h not in ones
        counts['raw returns'] += 1
        return False
    counts['raw undefined'] += 1
    return True


def event(k, extra):
    # Index of the absorbing odd carry among 2*j scanned 1-cells. Its parity
    # says whether subsequent PAIR boundaries are F or C.
    n = k+(11 if extra else 27)
    m = (n & -n).bit_length()-1
    nlast = (n >> m)*3**m
    return (1 if extra else 15)+2*(nlast-n)-3*m


def predicted(k, j, extra):
    t = event(k, extra)
    return t%2 == 0 and 2*j >= t


def family_runs(k, j, extra):
    boot = [] if extra else [('1', 3), ('0', 4)]
    return boot+[('1', k), ('0', j), ('1', 1)]


def main():
    rng = Random(2968)
    counts = Counter()
    words = [''.join(a) for n in range(11) for a in product('01', repeat=n)]
    words += [''.join(rng.choices('01', k=rng.randrange(11, 101))) for _ in range(128)]
    for w in words:
        for e in (False, True):
            raw_check(w, e, counts)
    for e in (False, True):
        for k in range(24):
            j0 = (event(k, e)+1)//2
            for j in sorted({0, 1, 7, max(0, j0-1), j0, j0+1}):
                w = '1'+'0'*j+'1'*k+('' if e else '0000111')
                assert raw_check(w, e, counts) == predicted(k, j, e)
                counts['slice tests vs raw'] += 1
        for k in [*range(400), *(2**a-(11 if e else 27) for a in (6, 17, 63, 128, 511, 1024))]:
            j0 = (event(k, e)+1)//2
            for j in sorted({0, 1, 6, 7, max(0, j0-1), j0, j0+1, j0*3+10}):
                actual = scan_runs(family_runs(k, j, e), e)[0] == 'A'
                assert actual == predicted(k, j, e), (e, k, j, actual)
                counts['slice tests vs RLE'] += 1
    for e in (False, True):
        runs_checked = 0
        for _ in range(1000):
            r = [(rng.choice('01'), rng.randrange(60)) for _ in range(rng.randrange(20))]
            expanded = ''.join(x*k for x, k in r)
            assert scan_runs(r, e) == scan(expanded, e)
            runs_checked += 1
        counts['random RLE vs streaming'] += runs_checked
    print(dict(counts))
    k = 2**11-11
    t = event(k, True)
    print(f'e=1, k={k}: j={t//2-1} returns; j={t//2} halts (RLE recheck)')
    for j in (t//2-1, t//2):
        assert (scan_runs(family_runs(k, j, True), True)[0]=='A') == (j==t//2)


if __name__ == '__main__':
    main()
