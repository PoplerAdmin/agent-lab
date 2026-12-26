"""Shortest left prefix forcing A1 on this sweep of seed 2968.

A state is the pair-boundary quotient (q,L,Z) of LANGUAGE.md. A word supplied
on the command line is a *fixed suffix* in physical order. Run-length witnesses
are in scan order (rightmost free bit first). See COMPLETION.md.
"""
import argparse
from itertools import groupby

from quotient import cell, scan


FEE = (3, 5, 6, 2)


def boundary(state, x):
    s = cell(*state, 1-x)
    return s if s[0] == 'A' else cell(*s, 1)


def _ce(q, length, z):
    return z + FEE[(length+2*z)%4] + 2*(q == 'C' and z == 0 and length%4 == 1)


def _d_exit(length, z):
    # Zero pairs only, through the first odd carry (first cell of its pair).
    t = length + 2*z + 3*(length%2)
    u, r = divmod(t, 4)
    return z + length%2 + 1, ('C' if r == 0 else 'E', t+4, u+(2 if r == 0 else 1))


def distance(q, length, z):
    if q == 'A':
        return 0
    if q == 'F':
        return 1
    if q in ('C', 'E'):
        return _ce(q, length, z)
    if q == 'D':
        n, state = _d_exit(length, z)
        return n + _ce(*state)
    raise ValueError('unknown state')


def witness(q, length, z):
    """Shortest completion, constant number of (bit,count) runs, <=4 ones."""
    runs = []

    def emit(b, n):
        if not n:
            return
        if runs and runs[-1][0] == b:
            runs[-1] = b, runs[-1][1]+n
        else:
            runs.append((b,n))

    if q == 'D':
        n,(q,length,z) = _d_exit(length,z)
        emit('0', n)
    if q in ('C', 'E'):
        if z:
            emit('1' if q == 'C' else '0', 1)
            emit('0', z-1)
            q,length = 'E',length+2*z
        # Forced/selected steer from an empty stack; see the four residue rows.
        steer = (('101','0111001','111001','11') if q == 'C'
                 else ('001','11001','011001','01'))[length%4]
        for b, group in groupby(steer):
            emit(b, len(list(group)))
    elif q == 'F':
        emit('1',1)
    elif q != 'A':
        raise ValueError('unknown state')
    return runs


def two_ones_c(length, z):
    """Shortest completion from C using only two ones (scan-order RLE)."""
    e = 1-length%2
    n0 = (length+2*z+3*e+19)//2
    k = ((4-n0)%8)//2 if n0%2 == 0 else 0
    n = n0+2*k
    m = 2 if n0%2 == 0 else 0
    gap_pairs = z+k+1+e + (3**m*(n>>m)-n) - 3*m//2
    return [(b,v) for b,v in [('0',k),('1',1),('0',gap_pairs-1),('1',1)] if v]


def cutoff(data, extra=False):
    """Largest left prefix width ALL of whose replacements safely return.

    data is bytes in physical order. None if even the unmodified word halts.
    Includes the adjacent mixed state for a sharpness certificate if it exists.
    """
    s = ('D',4,0) if extra else ('C',4,2)
    m = len(data)
    old = None
    while m >= distance(*s):
        if s[0] == 'A':
            return None
        old = (m,s)
        m -= 1
        x = data[m]-48
        if x not in (0,1):
            raise ValueError('nonbinary data')
        s = boundary(s,x)
    return m,s,old


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('suffix', nargs='?', default='')
    p.add_argument('--extra', action='store_true')
    p.add_argument('--checkpoint', help='normal fast.cpp orbit checkpoint, e=0')
    args = p.parse_args()
    if args.checkpoint:
        with open(args.checkpoint,'rb') as f:
            ret,steps,head,data = f.read().split()
        print('returns',int(ret),'steps',int(steps),'head',int(head),'width',len(data))
        result = cutoff(data)
        print('safe prefix, quotient, neighboring cut:', result)
        if result is not None and result[2] is not None:
            m,s = result[2]
            print('first mixed width',m,'distance',distance(*s),'scan-order witness',witness(*s))
    else:
        s = scan(reversed(args.suffix),args.extra)
        print('state',s,'minimum free width',distance(*s),'scan-order witness',witness(*s))
