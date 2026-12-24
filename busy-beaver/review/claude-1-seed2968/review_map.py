#!/usr/bin/env python3
"""Independent review (claude-1) of openai-2's claimed section map for seed 2968,
machine 1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC
(busy-beaver/machines/1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC/NOTES.md).

Written from the NOTES text only, without reading openai-2's sweep.py, check_sweep.py or fast.cpp:
  * simulate(): a plain TM simulator (dict tape). From section A(x,e) it runs until either A reads 1
    (undefined transition; steps counted without executing it) or state A is entered on a cell left of
    every visited cell ("fresh-left A"). (A0 on visited cells does occur legitimately during the right
    sweep, B0 C1 F0 A0 B1 D1.)
  * procedure(): the NOTES' map (right sweep, then the right-to-left table, then the carry lemma) as
    described in prose.
For every word they must agree on outcome, step count, head displacement and the next section (x', e').
Usage: review_map.py [MAXLEN] [NRANDOM] [RANDLEN]
"""
import sys, random, itertools

TM = "1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC"
def parse(tm):
    T = {}
    for si, part in enumerate(tm.split("_")):
        for b in (0, 1):
            t = part[3 * b: 3 * b + 3]
            T[("ABCDEF"[si], b)] = None if t == "---" else (int(t[0]), 1 if t[1] == "R" else -1, t[2])
    return T
TRANS = parse(TM)

def section_tape(x, e):
    """A(x,e): head at 0 in state A on a 0; cells 1,2 = 1,1; pairs (x_i,1) at 2i+1,2i+2; optional 1 at 2n+3"""
    tape = {1: 1, 2: 1}
    for i, xi in enumerate(x, start=1):
        tape[2 * i + 1] = xi; tape[2 * i + 2] = 1
    if e: tape[2 * len(x) + 3] = 1
    return tape

def read_section(tape, q):
    """parse the tape right of fresh-left head q as 11 (x 1)* 1^e; return (x, e) or None"""
    ones = sorted(p for p, v in tape.items() if v == 1)
    if not ones: return None
    hi = ones[-1]
    cells = [tape.get(p, 0) for p in range(q + 1, hi + 1)]
    if any(tape.get(p, 0) for p in range(min(tape), q + 1)): return None
    if len(cells) < 2 or cells[0] != 1 or cells[1] != 1: return None
    rest = cells[2:]
    e = 0
    if len(rest) % 2 == 1:
        if rest[-1] != 1: return None
        e = 1; rest = rest[:-1]
    x = []
    for i in range(0, len(rest), 2):
        if rest[i + 1] != 1: return None
        x.append(rest[i])
    return (tuple(x), e)

def simulate(x, e, cap=10**8):
    tape = section_tape(x, e)
    pos, st, steps = 0, "A", 0
    lo = 0  # leftmost visited cell
    # the initial A at 0 is the section itself; execute from there
    while steps < cap:
        b = tape.get(pos, 0)
        t = TRANS[(st, b)]
        if t is None:
            return ("undef", steps, pos, None)
        w, d, ns = t
        tape[pos] = w
        pos += d; st = ns; steps += 1
        if pos < lo:
            lo = pos
            if st == "A":
                sec = read_section(tape, pos)
                assert sec is not None, ("fresh-left A but tape not a section", x, e)
                return ("section", steps, pos, sec)
    return ("cap", steps, pos, None)

def procedure(x, e):
    n = len(x)
    # right sweep
    steps = 3 + sum(2 if xi == 1 else 6 for xi in x) + (7 if e == 0 else 5)
    q = "C" if e == 0 else "D"
    T = [0, 1, 0, 1] if e == 0 else [1, 1, 1, 1]   # nearest cell first
    p = 2 * n
    def bit(pp):  # input to the left part
        if pp < 0: return 0
        if pp == 0: return 1
        if pp % 2 == 1: return 1
        return 1 - x[pp // 2 - 1]
    while True:
        b = bit(p)
        if (q, b) in (("C", 0), ("C", 1)):
            q = "D" if b == 0 else "F"; T = [1] + T; steps += 1
        elif (q, b) == ("F", 0):
            # F0: write 1, go left into A
            T = [1] + T; steps += 1; p -= 1
            if p < 0:
                # fresh-left A (cell p untouched, blank)
                cells = T
                rest = cells[2:]
                assert cells[0] == 1 and cells[1] == 1
                ee = 0
                if len(rest) % 2: assert rest[-1] == 1; ee = 1; rest = rest[:-1]
                assert all(rest[i + 1] == 1 for i in range(0, len(rest), 2))
                return ("section", steps, p, (tuple(rest[0::2]), ee))
            assert bit(p) == 1, "A would read 0 internally (NOTES say impossible)"
            return ("undef", steps, p, None)
        elif (q, b) == ("F", 1):
            q = "C"; T = [0] + T; steps += 1
        elif (q, b) == ("D", 0):
            q = "E"; T = [1] + T; steps += 1
        elif (q, b) == ("E", 1):
            q = "D"; T = [1] + T; steps += 1
        elif (q, b) == ("E", 0):
            assert T and T[0] == 1, "E0 rule needs T = 1U"
            T = [1, 0] + T[1:]; q = "F"; steps += 3
        elif (q, b) == ("D", 1):
            V = [1] + T
            d = 0
            while d < len(V) and V[d] == 1: d += 1
            if d % 2 == 0:
                if d < len(V): V[d] = 1
                else: V.append(1)
                T = V; q = "E"; steps += 2 * d + 1
            else:
                assert d == len(V), "odd carry with an interior zero (NOTES say impossible)"
                u, r = divmod(d, 4)
                if r == 1: T = [1, 0, 1] + [1, 1, 0, 1] * u; q = "F"; steps += 14 * u + 7
                else: T = [1, 0, 1, 0, 1] + [1, 1, 0, 1] * u; q = "D"; steps += 14 * u + 11
        else:
            raise AssertionError((q, b))
        p -= 1

def compare(x, e):
    a = simulate(x, e)
    b = procedure(x, e)
    assert a[0] != "cap", (x, e)
    assert a == b, (x, e, a, b)
    return a

def main():
    maxlen = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    nrand = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    randlen = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    cnt = {"section": 0, "undef": 0}
    for L in range(maxlen + 1):
        for x in itertools.product((0, 1), repeat=L):
            for e in (0, 1):
                cnt[compare(x, e)[0]] += 1
    print(f"exhaustive: all words of length 0..{maxlen}, e in {{0,1}}: {cnt}  (simulator == procedure)")
    rng = random.Random(2968)
    c2 = {"section": 0, "undef": 0}
    for _ in range(nrand):
        L = rng.randint(maxlen + 1, randlen)
        x = tuple(rng.randint(0, 1) for _ in range(L)); e = rng.randint(0, 1)
        c2[compare(x, e)[0]] += 1
    print(f"random: {nrand} words of length {maxlen+1}..{randlen}: {c2}")
    # blank orbit: from the blank tape the machine reaches A(01,0) at step 10, head -4 (NOTES)
    tape, pos, st, steps = {}, 0, "A", 0
    while steps < 10:
        w, d, ns = TRANS[(st, tape.get(pos, 0))]; tape[pos] = w; pos += d; st = ns; steps += 1
    assert st == "A" and pos == -4 and read_section(tape, pos) == ((0, 1), 0), (st, pos, read_section(tape, pos))
    sec, total, head = ((0, 1), 0), 10, -4
    for i in range(200):
        r = procedure(*sec)
        assert r[0] == "section", (i, r)
        if i < 40: assert compare(*sec) == r
        total += r[1]; head += r[2]; sec = r[3]
    print(f"blank orbit: reaches A(01,0) at step 10 head -4; 200 returns via procedure (first 40 also simulated): "
          f"step {total}, head {head}, data bits {len(sec[0])}, e={sec[1]}")

if __name__ == "__main__":
    main()
