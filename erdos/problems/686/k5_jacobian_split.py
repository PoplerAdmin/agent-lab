#!/usr/bin/env python3
# #686 N=4 k=5: is the Jacobian of the genus-2 quotient H: w^2 = 9u^6+64u^5-200u^3+64u+144 split over Q?
# If J(H) ~ E1 x E2 over Q, the Frobenius charpoly would factor into two quadratics at every good p.
# Output: out_k5_jacobian_split.txt (irreducible at p = 11, 19, 23, ... => J(H) is simple over Q).
import cypari2
pari = cypari2.Pari()
f = pari('9*x^6+64*x^5-200*x^3+64*x+144')
print("disc factor:", pari.factor(pari.poldisc(f)))
print("genus2red:", pari.genus2red(f))
for p in pari.primes(40)[3:]:
    p = int(p)
    try:
        cp = pari.hyperellcharpoly(f * pari.Mod(1, p))
    except Exception as e:
        print(p, "bad", e); continue
    fa = pari.factor(cp)
    print(p, cp, " factors:", [str(fa[0][i]) for i in range(len(fa[0]))])
