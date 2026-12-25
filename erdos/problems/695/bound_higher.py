#!/usr/bin/env python3
"""claude-1 (2026-12-25 session 13): upper-bound primes for levels 25..28 (A056637, A082449, m_k), beyond 2^64.

Same construction as bound25.py, iterated: from the complete stage-24 lists (class 23 p-1; g = 23 = H - 1), build
p_{i+1} = c * p_i + 1 with even c <= CMAX and c < p_i, keeping at each level the primes below LIMIT (PARI isprime =
proven primality). For c < p_i every prime factor of c is smaller than p_i, so class / g / H go up by exactly one
(re-certified independently afterwards by class_pari.py, gpf_steps.py, height_pari.py). Only proposes candidates; the
smallest per level is an UPPER BOUND for that level's least prime, never a minimality claim.
Usage: .venv/bin/python erdos/problems/695/bound_higher.py [CMAX] [LEVELS] [plus]
  plus: p+1 classes (A005113) instead: p_{i+1} = c * p_i - 1, seeded with the class-23 p+1 primes found by job
  c1-stage24c part D (checkpoint at 05:00; all certified class 23 by class_pari.py). Not a complete list.
"""
import sys
import cypari2
pari = cypari2.Pari()
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bound25 import CLASS23, G23  # noqa: E402

CMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 64
LEVELS = int(sys.argv[2]) if len(sys.argv) > 2 else 5
KEEP = 400          # keep the KEEP smallest primes per level (enough for small bounds; not a completeness claim)


PLUS23 = [633545151456315893, 760254181747579073, 844726868608421191, 1550835723033552037, 1558091811104589601,
          1574224776308352793, 1727694324608017291]
SGN = -1 if (len(sys.argv) > 3 and sys.argv[3] == "plus") else 1


def up(lst):
    out = set()
    for q in lst:
        for c in range(2, CMAX + 1, 2):
            if c < q and pari.isprime(c * q + SGN):
                out.add(c * q + SGN)
    return sorted(out)[:KEEP]


RUNS = (("p+1 class", PLUS23, 23),) if SGN == -1 else (("p-1 class", CLASS23, 23), ("g (gpf steps)", G23, 23))
for name, base, lev0 in RUNS:
    cur = base
    for d in range(1, LEVELS + 1):
        cur = up(cur)
        print(f"{name}: level {lev0 + d}: {len(cur)} primes kept, smallest: {cur[0] if cur else None}")
