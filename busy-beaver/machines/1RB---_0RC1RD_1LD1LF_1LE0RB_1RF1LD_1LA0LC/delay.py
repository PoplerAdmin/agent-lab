"""Construct seed-2968 sections halting on any prescribed sweep t+1.

Words and returned sections are physical data (left to right). No claim about
the blank orbit. See DELAY.md. `python3 delay.py 0101` describes the construction;
use --word to emit its entire initial data word.
"""
import argparse
from dataclasses import dataclass


def reservoir(w):
    """Normal rule with an unlimited supply of trailing zero data bits.

    w must have finite support; drop trailing zeros in the result. The second
    result is the number of zero bits consumed to the right of w.rstrip('0').
    """
    w = w.rstrip('0')
    p = w.count('1') & 1
    out = ['0'] * p
    debt = spill = 0
    for c in w:
        x = int(c)
        if p:
            out.append('0' if spill else '1')
            debt += 1
            spill = 0
        else:
            assert not spill
            out.append('1' if debt else '0')
            spill = int(x and debt < 2)
            debt = max(0, debt-1-x)
        p ^= x
    assert p == spill == 0
    return ''.join(out)+'1'*debt, debt


def two(w, stride):
    assert len(w) <= stride
    return w+'0'*(stride-len(w))+w


def pulse(t):
    """Return normalized data words of an isolated even^t, odd orbit."""
    if t < 0:
        raise ValueError('negative delay')
    rows = ['1']
    for _ in range(t):
        stride = max(map(len, rows))
        rows = [two(w, stride) for w in rows]
        rows.append(reservoir(rows[-1])[0])
    assert all(w.count('1')%2==0 for w in rows[:-1]) and rows[-1].count('1')%2 == 1
    return rows


def orbit(w, t):
    rows = [w.rstrip('0')]
    for _ in range(t):
        rows.append(reservoir(rows[-1])[0])
    return rows


def trace_seed(trace, prefix):
    """Left packet with the requested parities under the padded rule."""
    if any(x not in '01' for x in trace+prefix):
        raise ValueError('nonbinary trace or prefix')
    w = prefix+'1'
    for j, bit in enumerate(trace):
        left = orbit(w, j)
        if left[-1].count('1')%2 != int(bit):
            offset = max(map(len, left))
            w = w.ljust(offset, '0')+pulse(j)[0]
    rows = orbit(w, len(trace))
    assert ''.join(str(v.count('1')%2) for v in rows[:-1]) == trace
    return rows


@dataclass(frozen=True)
class Slice:
    # W_j,k = init_left 0^(space+j) init_right 0^(padding+k).
    init_left: str
    space: int
    init_right: str
    padding: int
    # After the programmed returns: left 0^(gap+j) right 0^(blanks+k).
    left: str
    gap: int
    right: str
    blanks: int

    def word(self, j, k):
        if j < 0 or k < 0:
            raise ValueError('negative run length')
        return self.init_left+'0'*(self.space+j)+self.init_right+'0'*(self.padding+k)

    def event(self, k):
        """(N, m, T): F-producing odd carry on gap tape cell T (1-based)."""
        if k < 0:
            raise ValueError('negative column')
        b = self.blanks+k
        p, z = 0, 2+b
        for c in reversed(self.right):
            p ^= int(c)
            z += -1 if p else 1+int(c)
            assert z > 0
        assert p
        length = 4+2*(len(self.right)+b)
        n = length//2+z+11
        assert n%2 == 0
        m = (n & -n).bit_length()-1
        return n, m, 2*(z+2) + 2*((n>>m)*3**m-n)-3*m

    def stable(self, k):
        """(j0, halt): for all j >= j0 the terminal outcome is halt."""
        _, m, event = self.event(k)
        halt = m%2 == 0
        # C on the returning branch needs enough fresh zeros for all of left.
        # A halt in F needs only the next data one (left ends in one).
        return max(0,(event+1)//2+(0 if halt else len(self.left))-self.gap), halt


def family(trace, prefix=''):
    t = len(trace)
    left = trace_seed(trace, prefix)
    rows = pulse(t)
    stride = max(map(len, rows))
    if rows[-1].count('1')%4 != 3:
        rows = [w.ljust(stride, '0')*2+w for w in rows]
    assert rows[-1].count('1')%4 == 3
    # At time i the right packet starts at offset + sum(trace[:i]) + j.
    offset = max(map(len, left))
    # Cover the separate reservoirs for the early returns. At t also leave
    # at least len(U) zero bits after the right packet, to protect its scan.
    pad = max([0, 2*len(rows[-1])-len(rows[0])-2*t] +
              [len(v)-len(rows[0])-2*i for i,v in enumerate(rows)])
    return Slice(left[0], offset-len(left[0]), rows[0], pad, left[-1],
                 offset+trace.count('1')-len(left[-1]), rows[-1],
                 len(rows[0])+pad+2*t-len(rows[-1]))


def program(trace, prefix=''):
    s = family(trace, prefix)
    # N(k) = N(0)+2k. Select valuation 2, guaranteeing a terminal halt.
    k = ((4-s.event(0)[0])%8)//2
    j, halt = s.stable(k)
    assert halt
    return s.word(j,k)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('trace', help='0 = head -2, 1 = head -4; then A1')
    p.add_argument('--prefix', default='')
    p.add_argument('--word', action='store_true')
    args = p.parse_args()
    w = program(args.trace, args.prefix)
    print(f'trace={args.trace} initial_length={len(w)} ones={w.count("1")}')
    if args.word:
        print(w)
