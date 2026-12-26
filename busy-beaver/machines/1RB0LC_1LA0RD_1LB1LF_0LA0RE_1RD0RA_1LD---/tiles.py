"""Head-first tile calculus for seed 105641. Strings are zero extended at infinity.
X excludes the occupied marker and runs leftwards. W runs rightwards from marker+1.
A row consumes its key. Pass output is prefixed on the *opposite* stack;
a stop also prefixes its second output on the unconsumed input. Raw costs count
only defined transitions. See NOTES.md for coordinates and a direct verifier.
"""
# Right: prefix -> (next control, new X prefix, new W prefix, cost)
RIGHT = {
    'D': {'0': ('L', '', '0', 1), '10': ('D', '01', '', 2),
          '110': ('B', '001', '', 3), '111': ('L', '', '110', 5)},
    'B': {'0': ('L', '', '1', 1), '10': ('L', '1', '1', 4),
          '110': ('D', '001', '', 3), '1110': ('B', '0001', '', 4),
          '1111': ('D', '0011', '', 10)}}
# Left: prefix -> (next control, new W prefix, new X prefix, cost)
LEFT = {'001': ('L', '110', '', 3), '1000': ('L', '1110', '', 6),
        '1001': ('L', '0110', '', 4), '1011': ('L', '1100', '', 8),
        '000': ('D', '', '001', 7), '01': ('D', '', '00', 5),
        '1010': ('D', '0', '001', 12), '11': ('F', '10', '', 2)}


def take(table, s):
    prefix = ''
    for bit in s + '0000':
        prefix += bit
        if prefix in table:
            return prefix, table[prefix]
    raise AssertionError('incomplete prefix code')


def step(x, w, q='D'):
    """One full phase; F includes the occupied head cell as its marker."""
    d = cost = 0
    while q in RIGHT:
        k, (q, a, b, t) = take(RIGHT[q], w)
        x, w, d, cost = a+x, b+w[len(k):], d+len(a), cost+t
    while q == 'L':
        k, (q, a, b, t) = take(LEFT, x)
        x, w, d, cost = b+x[len(k):], a+w, d-len(a), cost+t
    return x.rstrip('0'), w.rstrip('0'), q, d, cost


def left_hazard(x):
    """Halt of an immediate left response, without computing its outputs."""
    while True:
        k, (q, _, _, _) = take(LEFT, x)
        if q != 'L':
            return q == 'F'
        x = x[len(k):]


def gate(w):
    """Whether the right excursion in D exposes the ORIGINAL marker to L.

    G=ordinary D, B=ordinary B, M=B after an unmatched 1110. A closed gate
    can terminate the predicate computation immediately (not the raw TM).
    """
    q = 'D'
    while True:
        k, _ = take(RIGHT['B' if q == 'M' else q], w)
        w = w[len(k):]
        if q == 'D':
            if k != '110':
                return k != '10'
            q = 'B'
        elif k in ('0', '10'):
            return q == 'B' or k == '10'
        elif k == '1110':
            q = 'M'
        elif k == '110' and q == 'M':
            return False
        else:
            q = 'D'
