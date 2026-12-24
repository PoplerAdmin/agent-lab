"""Independent raw replay oracle; no macro code in the interpreter/section test."""
import argparse
from collections import Counter, deque
from itertools import product
import random

from return_map import INITIAL, MACHINE, advance


class Raw:
    def __init__(self, q='A', ones=(), h=0):
        self.rules = {(chr(65+i), b): row[3*b:3*b+3]
                      for i, row in enumerate(MACHINE.split('_')) for b in (0, 1)}
        self.q, self.ones, self.h, self.t = q, set(ones), h, 0

    def next_event(self, cap):
        window = deque(maxlen=3)
        t0 = self.t
        while True:
            qb = self.q, int(self.h in self.ones)
            ins = self.rules[qb]
            if ins == '---':
                return 'halt'
            if self.t - t0 >= cap:
                raise AssertionError('oracle did not reach an event in budget')
            window.append(qb)
            if ins[0] == '1':
                self.ones.add(self.h)
            else:
                self.ones.discard(self.h)
            self.h += 1 if ins[1] == 'R' else -1
            self.q = ins[2]
            self.t += 1
            if tuple(window) == (('D', 1), ('E', 1), ('F', 0)):
                return 'turn'


def decoded(L, S, x, halted=False):
    R = S if halted else 1 + (S << 2)
    return {x-i for i in range(L.bit_length()) if L & (1 << i)} | {
        x+1+i for i in range(R.bit_length()) if R & (1 << i)}


def check(raw, L, S, cases):
    mv = advance(L, S)
    di, ti = raw.h, raw.t
    event = raw.next_event(mv.dt+1)
    halted = mv.case == 'HALT'
    if not (raw.q == ('C' if halted else 'E') and (event == 'halt') == halted
            and raw.t == ti+mv.dt and raw.h == di+mv.dx
            and raw.ones == decoded(mv.L, mv.S, raw.h, halted)):
        raise AssertionError((L, S, mv, raw.t-ti, raw.h-di, event, raw.ones))
    cases[mv.case] += 1
    return mv


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--orbit', type=int, default=2000)
    ap.add_argument('--random', type=int, default=1000)
    args = ap.parse_args()
    counts = Counter()
    rng = random.Random(180739)
    for L, S in product(range(64), repeat=2):
        check(Raw('E', decoded(L, S, 0)), L, S, counts)
    for _ in range(args.random):
        a, k = rng.randrange(50), rng.randrange(60)
        # Deliberately long E and D traversals, not just short random words.
        L = (rng.getrandbits(100) << 2*a) | sum(1 << 2*i for i in range(a))
        S = (rng.getrandbits(100) << 2*k) | sum(rng.choice((1, 2)) << 2*i for i in range(k))
        check(Raw('E', decoded(L, S, 0)), L, S, counts)
    expected = {'110', '000', '11', '001c0', '001c1', 'HALT'}
    if set(counts) != expected:
        raise AssertionError(counts)
    print('arbitrary configurations:', sum(counts.values()), dict(sorted(counts.items())))
    raw = Raw()
    L, S, t, h = INITIAL
    if not (raw.next_event(100) == 'turn' and (raw.t, raw.h) == (t, h)
            and raw.ones == decoded(L, S, h)):
        raise AssertionError('incorrect entry from blank')
    counts.clear()
    for _ in range(args.orbit):
        mv = check(raw, L, S, counts)
        L, S = mv.L, mv.S
        if mv.case == 'HALT':
            break
    print('blank returns:', sum(counts.values()), 't:', raw.t, 'x:', raw.h,
          'ones:', len(raw.ones), 'cases:', dict(sorted(counts.items())))


if __name__ == '__main__':
    main()
