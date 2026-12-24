#!/usr/bin/env python3
"""(1) Carry lemma by direct simulation: D on the first cell of V = 1^d (exterior blank, arbitrary
junk far left is irrelevant since the excursion stays at >= p-1), all odd d <= 401, and even d with
random right parts.  (2) Blank orbit: 256 returns via the procedure, compared with the NOTES figures
(step 803,159, head -769, 642 data bits, e=0); the first 120 returns are also simulated directly."""
import random
from review_map import TRANS, procedure, compare

def run_carry(V):
    tape = {i: v for i, v in enumerate(V)}
    pos, st, steps = 0, "D", 0
    while pos >= 0:
        w, d, ns = TRANS[(st, tape.get(pos, 0))]; tape[pos] = w; pos += d; st = ns; steps += 1
        assert steps < 10**7
    hi = max([p for p, v in tape.items() if v == 1], default=-1)
    return st, pos, steps, [tape.get(p, 0) for p in range(0, hi + 1)]

for d in range(1, 402, 2):
    st, pos, steps, Tp = run_carry([1] * d)
    u, r = divmod(d, 4)
    if r == 1: exp = ("F", -1, 14 * u + 7, [1, 0, 1] + [1, 1, 0, 1] * u)
    else:      exp = ("D", -1, 14 * u + 11, [1, 0, 1, 0, 1] + [1, 1, 0, 1] * u)
    assert (st, pos, steps, Tp) == exp, (d, st, pos, steps, Tp)
print("carry lemma, odd d = 1..401: exit state, exit at p-1, cost 14u+7 / 14u+11 and output tails all match")
rng = random.Random(1)
for _ in range(3000):
    d = 2 * rng.randint(1, 60)
    rest = [rng.randint(0, 1) for _ in range(rng.randint(0, 30))]
    V = [1] * d + [0] + rest
    while V and V[-1] == 0: V.pop()
    st, pos, steps, Tp = run_carry(V)
    W = [1] * d + [1] + rest
    while W and W[-1] == 0: W.pop()
    assert (st, pos, steps, Tp) == ("E", -1, 2 * d + 1, W), (d, V, st, pos, steps)
print("carry lemma, even d (3000 random right parts, incl. exterior zero): exit E at p-1, cost 2d+1, only the first 0 flipped")

sec, total, head = ((0, 1), 0), 10, -4
for i in range(256):
    r = procedure(*sec)
    assert r[0] == "section"
    if i < 120: assert compare(*sec) == r
    total += r[1]; head += r[2]; sec = r[3]
print(f"blank orbit after 256 returns: step {total}, head {head}, data bits {len(sec[0])}, e={sec[1]}  "
      f"(NOTES: 803,159 / -769 / 642 / 0) -> {'AGREE' if (total, head, len(sec[0]), sec[1]) == (803159, -769, 642, 0) else 'DIFFER'}")
