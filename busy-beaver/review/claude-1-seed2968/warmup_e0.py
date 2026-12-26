#!/usr/bin/env python3
"""claude-1 review (2026-12-26): pair-boundary (q,L,Z) states of the e=0 warm-up in LANGUAGE.md, from my own quotient
(same rules as lang_sim.c quotient(), which matches the literal TM at every checkpoint for all words of length <= 20).
Prints the state after each data bit (read right to left) of the suffix s = 0000111 preceded by 0^7 1^k, k = 0, 1, 2."""
def step(q, L, Z, b):
    if q == 'C': return ('F' if b else 'D', L + 1, Z)
    if q == 'F': return ('C', L + 1, Z + 1) if b else ('A', L, Z)
    if q == 'E': return ('D', L + 1, Z) if b else ('F', L + 1, Z + 1)
    if q == 'D':
        if not b: return ('E', L + 1, Z)
        if Z > 0: return ('E', L + 1, Z - 1)
        d = L + 1
        if d % 2 == 0: return ('E', L + 2, Z)
        if d % 4 == 1: return ('F', d + 2, (d - 1) // 4 + 1)
        return ('D', d + 2, (d - 3) // 4 + 2)
def pairs(x, e):
    st = ('D', 4, 0) if e else ('C', 4, 2)
    out = []
    for xb in reversed(x):
        for b in (1 - int(xb), 1):
            st = step(*st, b)
            if st[0] == 'A': return out + ['A']
        out.append(st)
    return out
print("suffix 0000111, e=0:", pairs("0000111", 0))
print("claimed:            E(6,1), C(8,3), E(10,2), E(12,1), E(14,0), E(17,0), D(21,6)")
for k in range(3):
    print(f"0^7 1^{k} s:", pairs("0" * 7 + "1" * k + "0000111", 0)[-1], "(claimed D with Z=0, L = 36 + 2k =", 36 + 2 * k, ")")
print("e=1, 1^k:", [pairs("1" * k, 1)[-1] if k else ('D', 4, 0) for k in range(4)], "(claimed D, L = 4 + 2k, Z = 0)")
