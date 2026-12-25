"""Decision of a SINGLE paired sweep for seed 2968 (not the blank orbit).

Read the data bits from right to left. Keep only the state, finite tail length
and number of zeros in that tail. No tape, raw steps or next section stored.
See LANGUAGE.md for the quotient proof and the non-context-free slice.
"""


def cell(q, length, zeros, bit):
    """Quotient of a first passage to the next cell on the left (NOTES.md)."""
    if q == 'C':
        return ('F' if bit else 'D'), length+1, zeros
    if q == 'F':
        return ('C' if bit else 'A'), length+1, zeros+bit
    if q == 'E':
        return ('D' if bit else 'F'), length+1, zeros+1-bit
    if q != 'D':
        raise ValueError('not a sweep state')
    if not bit:
        return 'E', length+1, zeros
    if zeros:
        return 'E', length+1, zeros-1
    d = length+1
    if d % 2 == 0:
        return 'E', d+1, 0
    u, r = divmod(d, 4)
    return ('F', d+2, u+1) if r == 1 else ('D', d+2, u+2)


def scan(reverse_bits, extra=False):
    """Accept an iterator (no input copy); return quotient before marker or A.

    If A is returned, the next transition is undefined on an interior 1.
    If not, the marker and exterior always lead to a fresh blank section.
    """
    s = ('D', 4, 0) if extra else ('C', 4, 2)
    for x in reverse_bits:
        if x not in ('0', '1'):
            raise ValueError('nonbinary data')
        s = cell(*s, int(x == '0'))
        if s[0] == 'A':
            return s
        s = cell(*s, 1)
    return s


def _ones_on_tape(s, count):
    """A literal stream of count copies of tape bit 1 (data-zero run)."""
    while count:
        q, length, zeros = s
        if q in ('C', 'F'):
            # C1 F1 or F1 C1: one new zero per two cells.
            pairs, last = divmod(count, 2)
            s = q, length+2*pairs, zeros+pairs
            return cell(*s, 1) if last else s
        if q == 'E' or not zeros or count == 1:
            s = cell(*s, 1)
            count -= 1
        else:  # D1 E1 across a real zero, then back to D
            pairs = min(count//2, zeros)
            s = 'D', length+2*pairs, zeros-pairs
            count -= 2*pairs
    return s


def _zero_one_pairs(s, count):
    """A stream of count copies of tape bits 0,1 (data-one run)."""
    while count:
        q, length, zeros = s
        if q == 'D':  # D0 E1, no zeros lost or added
            return 'D', length+2*count, zeros
        if q == 'F':
            return cell(*s, 0)
        if count >= 2 and (q == 'E' or zeros):
            # E->C pushes two, C->E consumes one. Both orders are normal
            # unless the C->E comes first with an empty reservoir.
            pairs = count//2
            s = q, length+4*pairs, zeros+pairs
            count -= 2*pairs
        else:
            s = cell(*cell(*s, 0), 1)
            count -= 1
    return s


def scan_runs(reverse_runs, extra=False):
    """Same output as scan; (data bit, run length) pairs in right-to-left order."""
    s = ('D', 4, 0) if extra else ('C', 4, 2)
    for x, n in reverse_runs:
        if x not in ('0', '1') or type(n) is not int or n < 0:
            raise ValueError('expected a bit and a nonnegative run length')
        s = _ones_on_tape(s, 2*n) if x == '0' else _zero_one_pairs(s, n)
        if s[0] == 'A':
            break
    return s
