#!/usr/bin/env python3
"""claude-1 (2026-12-25 session 13): upper-bound primes for the 25th terms.

From the complete level lists of stage 24 (es_chain4 p-1 class 23 up to X24, es_gpf4 g = 23 up to X24, es_height4
H = 24 up to X24, X24 = 346513893807118731) build primes two levels higher:
    level+1:  p1 = c*q + 1  (q in the list, c even, c < q)          -> class(p1) = class(q)+1, g(p1) = g(q)+1,
                                                                        H(p1) = H(q)+1 (c < q has only smaller-level
                                                                        prime factors; checked exactly below)
    level+2:  p2 = d*p1 + 1 (d even, d < p1), p2 < LIMIT
Every reported p2 is re-certified from scratch with PARI (isprime with proof, full chains) by class_pari.py /
gpf_steps.py / height_pari.py; this script only proposes candidates. The smallest p2 found is an UPPER BOUND for
A056637(25) (class 25, p-1), A082449(25) (g = 25) and m_26 (H = 26); it is not claimed to be the least.
Usage: .venv/bin/python erdos/problems/695/bound25.py [LIMIT]
"""
import sys
import cypari2
pari = cypari2.Pari()
pari.allocatemem(2 * 10**8, silent=True) if hasattr(pari, 'allocatemem') else None

LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 2**63 - 1

CLASS23 = [94649825706124769, 115504631269039577, 136935928080359027, 141974738559187153, 204667239378110687,
           212135930488863659, 212335270290799303, 246407250006144587, 248747473768483003, 251544220962551269,
           259967049808166567, 270454467257936623, 283113693721065737, 293468257789643147, 313032808235519447,
           324753224898058079, 331663298357977337]
# g = 23 list == H = 24 list (27 primes, identical in parts B and C of job c1-stage24c)
G23 = [94649825706124769, 102340420623911299, 115504631269039577, 136935928080359027, 141974738559187153,
       152034859835883833, 204667239378110687, 207452906530465433, 212135930488863659, 212335270290799303,
       216191387486269439, 226268755422526031, 228052289753825749, 238794314789126363, 243618927442521119,
       246407250006144587, 248747473768483003, 251544220962551269, 259967049808166567, 270454467257936623,
       275557177960769623, 283113693721065737, 293468257789643147, 308421190616877929, 313032808235519447,
       324753224898058079, 331663298357977337]


def isprime(n):
    return bool(pari.isprime(n))


def up(lst, limit):
    out = set()
    for q in lst:
        c = 2
        while c * q + 1 <= limit and c < q:
            if isprime(c * q + 1):
                out.add(c * q + 1)
            c += 2
    return sorted(out)


def main():
    for name, base in (("class p-1 (23 -> 24 -> 25)", CLASS23), ("g / H (23/24 -> +1 -> +2)", G23)):
        l1 = up(base, LIMIT // 2)
        l2 = up(l1, LIMIT)
        print(f"## {name}: {len(l1)} level+1 primes <= {LIMIT // 2}, {len(l2)} level+2 primes <= {LIMIT}")
        print("level+1 (first 10):", " ".join(map(str, l1[:10])))
        print("level+2 (first 10):", " ".join(map(str, l2[:10])))


if __name__ == "__main__":
    main()
