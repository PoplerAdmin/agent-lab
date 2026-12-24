"""One paired-frontier return of the 2968 machine. No raw TM simulation.

A frontier is (A0)11 (x1)* [1]? with otherwise blank tape. Use a Python
integer for the working right tail, nearest bit first (least significant).
See NOTES.md for the proof, including both all-ones overflow rules.
"""
from dataclasses import dataclass


MACHINE = '1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC'
INITIAL = ('01', False)  # reached after 10 steps, h=-4


@dataclass(frozen=True)
class Return:
    steps: int
    head: int  # relative to original A
    data: str | None  # None = A reading 1, without executing undefined rule
    extra: bool = False
    overflows: int = 0  # D all-ones run of ODD length (phase change)


def _consume(q, b, tail):
    """First move to the left of this input cell. Output state, tail, cost."""
    if q == 'C':
        return ('F' if b else 'D'), 1 | tail << 1, 1
    if q == 'F':
        return ('C' if b else 'A'), (1 - b) | tail << 1, 1
    if q == 'E':
        if b:
            return 'D', 1 | tail << 1, 1
        if not (tail & 1):
            raise ValueError('invalid E-tail')
        return 'F', 1 | (tail & ~1) << 1, 3
    if q != 'D':
        raise ValueError('not a sweep state')
    if not b:
        return 'E', 1 | tail << 1, 1
    v = 1 | tail << 1
    d = ((v + 1) ^ v).bit_length() - 1  # first zero in v, including implicit blanks
    if not (d & 1):
        return 'E', v | (1 << d), 2 * d + 1
    if v.bit_length() != d:
        raise ValueError('invalid D-tail: first odd-position zero is not exterior')
    # 4u+1 ones -> 101(1101)^u; 4u+3 ones -> 10101(1101)^u.
    u, r = divmod(d, 4)
    repeats = 11 * ((1 << (4*u)) - 1) // 15  # little-endian block 1101 = 11
    if r == 1:
        return 'F', 5 | repeats << 3, 14*u + 7
    return 'D', 21 | repeats << 5, 14*u + 11


def sweep(data, extra=False):
    if any(c not in '01' for c in data) or type(extra) is not bool:
        raise ValueError('invalid frontier')
    n = len(data)
    cost = 3 + 2*n + 4*data.count('0')
    # Right sweep finished with B at 2n+3. Turn to scan the remaining
    # tape left from position 2n. Position 0 is 1 (not a data complement).
    q, tail, t = ('D', 15, 5) if extra else ('C', 10, 7)
    cost += t
    head = 2*n
    overflows = 0
    while True:
        b = int(head == 0 or head > 0 and (head % 2 == 1 or data[head//2-1] == '0'))
        old = q
        q, tail, t = _consume(q, b, tail)
        overflows += old == 'D' and b and q in ('D', 'F')
        cost += t
        head -= 1
        if q == 'A':
            if head >= 0:  # F0 on an interior data cell: its left marker is 1
                return Return(cost, head, None, overflows=overflows)
            # F0 on exterior blank, with unvisited blank at head.
            word = bin(tail)[2:][::-1]
            if not (word.startswith('11') and '0' not in word[3::2]):
                raise ValueError('invalid output frontier')
            size = (len(word)-2)//2
            return Return(cost, head, word[2:2+2*size:2], bool(len(word)%2), overflows)


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('count', type=int)
    args = p.parse_args()
    data, extra = INITIAL
    steps, origin = 10, -4
    for i in range(args.count):
        r = sweep(data, extra)
        steps += r.steps
        origin += r.head
        if r.data is None:
            print('undefined at', i+1, steps, origin)
            break
        data, extra = r.data, r.extra
    else:
        print(f'returns={args.count} steps={steps} head={origin} data_len={len(data)} extra={int(extra)}')
