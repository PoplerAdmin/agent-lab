import sys, math
import cypari2
pari = cypari2.Pari()
src = open("erdos/problems/1108/mahler/L8r2/gr2_chabauty.py").read()
i = src.index("def PX(x):"); j = src.index("def curve_points(l):")
FQ = pari("X^7+X^4+1"); G = 3
exec(src[i:j])
B1 = Jac(FQ).reduce(pari.Pol(pari("X+1"), "X"), pari.Pol(pari(1), "X"))
B2 = Jac(FQ).reduce(pari.Pol(pari("X"), "X"), pari.Pol(pari(1), "X"))
S = [2, 3, 5, 7, 11, 13]
for l in [int(a) for a in sys.argv[1:]]:
    J = jac_mod(l); N = nJ(l)
    Ns = 1
    for q in S:
        while N % (Ns * q) == 0 and (N // Ns) % q == 0:
            Ns *= q
    c = N // Ns
    b1 = J.mul(c, J.reduce(*reduce_mod(B1, l))); b2 = J.mul(c, J.reduce(*reduce_mod(B2, l)))
    n1 = order(J, b1, Ns); n2 = order(J, b2, Ns)
    d1 = {}; P = J.ZERO
    for a in range(n1):
        d1[J.key(P)] = a; P = J.add(P, b1)
    T = J.ZERO; b0 = None
    for b in range(1, n2 + 1):
        T = J.add(T, b2)
        if J.key(T) in d1: b0 = b; break
    odd = lambda n: n // (2 ** (len(bin(n)) - len(bin(n).rstrip('0'))))
    print(f"l = {l}: #J = {N} = {pari.factor(N)}, S-part Ns = {Ns}, |c_s H| = {n1 * b0}; odd parts {odd(n1 * b0)} vs {odd(Ns)}: oddfull = {odd(n1 * b0) == odd(Ns)}")
