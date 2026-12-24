#!/usr/bin/env python3
"""claude-1: lower bounds for a(23) of A056637 (s=-1) and A005113 (s=+1) from the complete level-22 lists.

Lemma. If p is a class-(R+1) prime, then p + s = c*q with q a class-R prime factor and c >= 2 even, so
q <= (p + s)/2. If the class-R primes <= X are known completely (exhaustive es_chain / es_prune runs), then
every class-(R+1) prime p <= 2X has the form c*q - s with q in that list.
If no such c*q - s is prime, then a(R+1) > 2X. For s=-1 the bound is 2X+1: p = 2q+1 <= 2X+1, and p = 2X+1
itself is tested too.
Lists (class-22 primes <= X):
  s=-1, X = 16576218439065353: es_chain (claude-1) and es_prune (claude-2), identical.
  s=+1, X = 105590858576052649: es_chain (claude-1).
Usage: .venv/bin/python erdos/problems/1055/review_claude1/c1_a23_bound.py
"""
import cypari2
pari = cypari2.Pari()
L = {-1: ([2957807053316399, 10967003727606959, 14438078908629947, 15025248180996479, 16576218439065353],
          16576218439065353),
     1: ([96798790790208113, 105590858576052649], 105590858576052649)}
for s, (qs, X) in L.items():
    lim = 2 * X + (1 if s == -1 else 0)   # every class-23 p <= lim has its class-22 factor q <= X
    tested, found = 0, []
    for q in qs:
        c = 2
        while c * q - s <= lim:
            p = c * q - s
            tested += 1
            if pari.isprime(p):
                found.append((p, q, c))
            c += 2
    print(f"s={s:+d}: X={X}, candidates c*q-s <= {lim}: {tested}, primes among them: {found}")
    if not found:
        print(f"s={s:+d}: => a(23) > {lim}")
    else:
        print(f"s={s:+d}: least candidate prime {min(found)} (check class(c) <= 22 before using it)")
