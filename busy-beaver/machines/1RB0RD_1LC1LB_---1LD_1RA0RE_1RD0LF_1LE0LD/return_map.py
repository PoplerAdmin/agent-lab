"""Seed 180739: arithmetic left-turn to left-turn map. See NOTES.md.

Bits in each half-word are little-endian (the nearest bit has weight 1).
L includes the E cell going left. Immediately to its right is 10 followed
by S going right. At HALT the state is C, L includes its 0 cell and S is
ALL of its right half, without the implicit 10. All arithmetic is exact.
"""
from typing import NamedTuple

MACHINE = '1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD'
INITIAL = (9, 1, 14, 2)  # L, S, executed raw transitions, head


class Move(NamedTuple):
    L: int
    S: int
    dt: int
    dx: int
    case: str


def v2(n):
    return (n & -n).bit_length() - 1  # n > 0


def rep(n):
    return ((1 << (2*n)) - 1) // 3  # little-endian word (10)^n


REV_COMP = bytes(255 - int(f'{i:08b}'[::-1], 2) for i in range(256))


def mixed(P, T):
    """Transfer (flipped, reversed) the longest even-aligned mixed-pair prefix."""
    pairs = (T.bit_length() + 1) // 2
    bad = (~(T ^ (T >> 1)) & rep(pairs)) | (1 << (2*pairs))
    n = v2(bad)  # even: count of bits, not pairs
    if n:
        size = (n + 7) // 8
        chunk = (T % (1 << n)).to_bytes(size, 'little').translate(REV_COMP)
        P = (P << n) | (int.from_bytes(chunk, 'big') >> (8*size - n))
    return P, T >> n, n


def advance(L, S):
    if min(L, S) < 0:
        raise ValueError('negative tape encoding')
    a = v2(3*L + 1) // 2  # maximal prefix (10)^a in L
    W = L >> (2*a)
    n = 2*(a + 1)
    p = rep(a + 1)
    if not W & 1:  # (10)^a 0 U
        P, T = ((W | 1) << n) | p, S
        dt, dx = 4*a + 3, 3
    elif not W & 4:  # (10)^a 110 U
        return Move(W >> 3, (S << (n+1)) | (p << 1) | 1,
                    2*a + 9, -2*a - 3, '110')
    else:  # (10)^a 111 U: a D sweep starts with 10 (01)^(a+1)
        P, T = (((W >> 3) << 2 | 1) << n) | (2*p), S << 1
        dt, dx = 4*a + 6, 2
    P, T, n = mixed(P, T)
    dt += n
    dx += n
    if T & 1:  # 11
        return Move(P, T >> 2, dt+3, dx-1, '11')
    V = T >> 3
    if not T & 4:  # 000
        return Move(P, (V << 1) | 1, dt+7, dx-1, '000')
    # 001, P = 1^j 0 b c U, b is the bit on which C is called.
    j = v2(P+1)
    rest = P >> (j+1)
    if not rest & 1:
        return Move(rest, ((V+1) << (j+4))-1, dt+j+6, dx-j-2, 'HALT')
    if rest & 2:  # c=1
        return Move(rest >> 2, ((V+1) << (j+4))-1, dt+j+10, dx-j-4, '001c1')
    return Move(((rest >> 2) << 2) | 2, ((V+1) << (j+2))-1,
                dt+j+12, dx-j-2, '001c0')
