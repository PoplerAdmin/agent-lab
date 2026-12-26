"""Independent Erdős–Selfridge class check (written by the orchestrator, not a lab worker).
class+(p): p+1 has only prime factors 2,3 -> 1; else 1 + max class+(q) over prime q | p+1, q > 3.
class-(p): same with p-1.  Uses PARI factor() + isprime() (rigorous primality via APR-CL / ECPP)."""
import sys
from functools import lru_cache
import cypari2
pari = cypari2.Pari()

def make(sign):
    @lru_cache(None)
    def cls(p):
        assert pari.isprime(p)
        n = p + sign
        qs = [int(q) for q in pari.factor(n)[0]]
        big = [q for q in qs if q > 3]
        return 1 if not big else 1 + max(cls(q) for q in big)
    return cls

plus, minus = make(1), make(-1)
known_plus = [2,13,37,73,1021,2917,15013,49681,532801,1065601,8524807,68198461,545587687,1704961513,
              23869461181,288310406533,1833174628057,3666349256113,65994286610033,764276710625653,2111817171521053]
known_minus = [2,11,23,47,283,719,1439,2879,34549,138197,1266767,14920303,36449279,377982107,1432349099,
               22111003847,110874748763,619108107719,19811459447009,64750853277599,866284735109723]
# sanity: OEIS terms a(n) should have class n (offset 1)
print("OEIS A005113 classes:", [plus(p) for p in known_plus])
print("OEIS A056637 classes:", [minus(p) for p in known_minus])
for p, c, f in [(96798790790208113, 22, plus), (633545151456315893, 23, plus), (3101671446067104073, 24, plus),
                (2957807053316399, 22, minus), (94649825706124769, 23, minus), (693027787614237463, 24, minus),
                (4609551154974565799, 25, minus)]:
    print(p, "claimed class", c, "computed", f(p), "sign", "+" if f is plus else "-")
