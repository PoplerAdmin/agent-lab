#!/usr/bin/env python3
"""[2,5] patterns, branch d = 13: q(k) = 13 a^2 AND r(k) = 13 b^2 must hold simultaneously (f = q r, Res(q, r) = 13).
Joint congruence test: for a modulus m, is there k mod m with q(k) = 13 a^2 and r(k) = 13 b^2 mod m solvable in a, b?
If not for some m, the branch has no integer solution.
Branch d = 1 needs q(k) = a^2 with q = x^2 + 1 or x^2 + x + 1: impossible for k >= 1 since k^2 < q(k) < (k + 1)^2 (printed).
Usage: l8_25_joint.py"""
PATS = {"10100001": ([1, 1, 1], [1, -1, 1, 0, -1, 1]), "11101011": ([1, 0, 1], [1, 1, 0, -1, 1, 1]),
        "10000101": ([1, 1, 1], [1, -1, 0, 1, -1, 1]), "11010111": ([1, 0, 1], [1, 1, -1, 0, 1, 1])}


def ev(c, k):
    v = 0
    for a in c:
        v = v * k + a
    return v


def f(pat, k):
    return sum(int(ch) * k ** (7 - i) for i, ch in enumerate(pat))


MODS = [8, 16, 32, 64, 128, 9, 27, 81, 5, 25, 125, 7, 49, 11, 121, 13, 169, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53]
for pat, (q, r) in PATS.items():
    assert all(ev(q, k) * ev(r, k) == f(pat, k) for k in range(-5, 6)), pat
    for d in (1, 13):
        obst = None
        for m in MODS:
            sq = {(x * x) % m for x in range(m)}
            ok = any((ev(q, k) - d * 0) % m in {(d * s) % m for s in sq} and ev(r, k) % m in {(d * s) % m for s in sq}
                     for k in range(m))
            if not ok:
                obst = m
                break
        print(f"pattern {pat}, d = {d}: q = {q}, r = {r} (coefficients, leading first): "
              + (f"joint congruence obstruction mod {obst} -> branch CLOSED" if obst else "no joint obstruction for these moduli"))
for pat, (q, r) in PATS.items():
    assert q in ([1, 0, 1], [1, 1, 1])
    assert all(k * k < ev(q, k) < (k + 1) ** 2 for k in range(1, 10**4))  # and in general: q(k) - k^2 in {1, k + 1} < 2k + 1
    print(f"pattern {pat}, d = 1: q(k) = k^2 + {q[1]}k + 1 lies strictly between k^2 and (k+1)^2 for k >= 1 -> branch CLOSED")
