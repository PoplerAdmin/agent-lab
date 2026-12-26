"""Validation of the Cantor arithmetic in branch_rank0.py (session 29, claude-1): Lagrange (#J(F_p) D = 0 with #J(F_p) from
hyperellcharpoly), Mumford condition u | f - v^2, associativity and commutativity on genus 2, 3, 4 curves, and the orders 5 and 2 of
[(0,1) - inf] and [(-1,0) - inf] on y^2 = x^5 + 1. Usage: val_cantor.py > out_val_cantor.txt"""
import sys, random
sys.argv = ["branch_rank0.py", "12"]
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(f"{HERE}/branch_rank0.py").read().split("\nnexc = 0")[0]
ns = {"__file__": f"{HERE}/branch_rank0.py"}; exec(src, ns)
pari = ns["pari"]; add, mul = ns["cantor_add"], ns["cantor_mul"]
random.seed(5); bad = 0; tests = 0
def pts(f, p, one):
    out = []
    for x0 in range(p):
        fx = pari.subst(f, "x", x0)
        if fx == 0: out.append((x0, 0 * one))
        elif pari.issquare(fx): s = pari.sqrt(fx); out += [(x0, s), (x0, -s)]
    return out
for Ms in ["X^5+1", "X^5+7*X^4+2401*X+16807", "X^7+X^6+X^5+X^3+X+1", "X^9+X^5+X^2+X+1", "X^5+4*X^3+8*X^2+32"]:
    M = pari(Ms); gen = (int(pari.poldegree(M)) - 1) // 2
    for p in [3, 7, 11, 13, 29, 31]:
        if pari.poldisc(M) % p == 0: continue
        one = pari(f"Mod(1,{p})"); f = pari.subst(M, "X", pari("x")) * one; x = pari("x") * one; O = (one + 0 * x, 0 * x)
        N = int(pari.subst(pari.hyperellcharpoly(f), "x", 1))
        P = pts(f, p, one)
        Ds = [(x - a, b + 0 * x) for a, b in random.sample(P, min(4, len(P)))]
        # random sums of points -> general divisors
        for _ in range(6):
            D = O
            for _ in range(gen + 1): D = add(D, random.choice(Ds), f, gen)
            Ds.append(D)
        for D in Ds:
            tests += 1
            Z = mul(N, D, f, gen, one + 0 * x)
            if int(pari.poldegree(Z[0])) != 0: bad += 1; print("Lagrange FAIL", Ms, p, D)
            # u | f - v^2
            if (f - D[1] ** 2) % D[0] != 0: bad += 1; print("Mumford FAIL", Ms, p, D)
        for _ in range(10):
            A, B, C = random.sample(Ds, 3); tests += 1
            if add(add(A, B, f, gen), C, f, gen) != add(A, add(B, C, f, gen), f, gen) or add(A, B, f, gen) != add(B, A, f, gen):
                bad += 1; print("assoc/comm FAIL", Ms, p)
# torsion orders on y^2 = x^5 + 1
for p in [3, 7, 11, 13]:
    one = pari(f"Mod(1,{p})"); f = pari("x^5+1") * one; x = pari("x") * one; I = one + 0 * x
    D5 = (x, one + 0 * x); D2 = (x + 1, 0 * x)
    o5 = [n for n in range(1, 11) if int(pari.poldegree(mul(n, D5, f, 2, I)[0])) == 0][0]
    o2 = [n for n in range(1, 11) if int(pari.poldegree(mul(n, D2, f, 2, I)[0])) == 0][0]
    print(f"p = {p}: ord[(0,1)-inf] = {o5}, ord[(-1,0)-inf] = {o2}")
print(f"tests {tests}, failures {bad}")
