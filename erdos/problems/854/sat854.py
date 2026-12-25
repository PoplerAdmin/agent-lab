#!/usr/bin/env python3
"""claude-1 (session 11): decide "is g a gap between consecutive integers coprime to p_n#?" with a SAT solver.

Encoding (direct, written from the definition):
  g is such a gap  <=>  there is an x with gcd(x, P) = gcd(x+g, P) = 1 and gcd(x+i, P) > 1 for 0 < i < g, P = p_n#
                   <=>  there are residues c_p = (-x) mod p, one per prime p <= p_n, such that
                        c_p != 0 and c_p != g mod p   (offsets 0 and g are not hit by p), and
                        every offset i in [1, g-1] satisfies i = c_p (mod p) for at least one p.
  (Given the c_p, x is recovered by the CRT; conversely any x gives such residues.)
  Boolean v(p,c) for every prime p <= p_n and allowed c in [0,p) \\ {0, g mod p}; clauses:
    ALO_p : OR_c v(p,c)                          (exactly one residue per prime, with AMO_p)
    AMO_p : at most one v(p,c)                   (pairwise, or sequential counter with -amo seq)
    COV_i : OR_{p} v(p, i mod p)  for 1 <= i <= g-1   (literal omitted when that residue is forbidden)
  No symmetry breaking unless -sym is given (then: lexicographic reflection breaking on the first prime with a
  non-self-symmetric residue choice, see below), so UNSAT answers of the plain encoding need no extra argument.

Output: "GAP n g YES x" (x from the CRT; independently checkable with check_wit854.py) or "GAP n g NO" or
"GAP n g UNKNOWN" (time limit). Optional: -cnf FILE writes the DIMACS formula (for external solvers / DRAT proofs).
Usage: python sat854.py n g [-solver cd19] [-amo pair|seq] [-sym] [-cnf FILE] [-limit SECONDS]
"""
import sys, time, threading
from math import prod

def primes_upto_count(n):
    ps, q = [], 2
    while len(ps) < n:
        if all(q % d for d in range(2, int(q ** 0.5) + 1)): ps.append(q)
        q += 1
    return ps

def build(n, g, amo='pair', sym=False):
    ps = primes_upto_count(n)
    var = {}
    nv = 0
    for p in ps:
        for c in range(p):
            if c != 0 and c != g % p:
                nv += 1; var[(p, c)] = nv
    cls = []
    for p in ps:
        lits = [var[(p, c)] for c in range(p) if (p, c) in var]
        if not lits:
            return ps, var, None, nv          # prime p cannot avoid both 0 and g: impossible (only when p | g ... p = 2 never)
        cls.append(lits)
        if amo == 'pair':
            for a in range(len(lits)):
                for b in range(a + 1, len(lits)):
                    cls.append([-lits[a], -lits[b]])
        else:  # sequential counter (Sinz), aux vars s_1..s_{k-1}
            k = len(lits)
            if k > 1:
                s = list(range(nv + 1, nv + k)); nv += k - 1
                cls.append([-lits[0], s[0]])
                for t in range(1, k - 1):
                    cls.append([-lits[t], s[t]]); cls.append([-s[t - 1], s[t]]); cls.append([-lits[t], -s[t - 1]])
                cls.append([-lits[k - 1], -s[k - 2]])
    for i in range(1, g):
        cls.append([var[(p, i % p)] for p in ps if (p, i % p) in var])
    if sym:
        # reflection i -> g-i maps a solution (c_p) to (g - c_p mod p). For the first prime q whose allowed
        # residues are not all self-symmetric, require c_q <= (g - c_q) mod q (keeps one of each mirror pair).
        for q in ps:
            opts = [c for c in range(q) if (q, c) in var]
            if any((g - c) % q != c for c in opts):
                for c in opts:
                    if (g - c) % q < c:
                        cls.append([-var[(q, c)]])
                break
    return ps, var, cls, nv

def crt_x(ps, res):
    P = prod(ps); x = 0
    for p in ps:
        M = P // p
        x = (x + (-res[p]) % p * M * pow(M, -1, p)) % P
    return x

def main():
    a = sys.argv[1:]
    n, g = int(a[0]), int(a[1])
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    solver_name = opt('-solver', 'cd19'); amo = opt('-amo', 'pair'); limit = float(opt('-limit', '0'))
    t0 = time.time()
    ps, var, cls, nv = build(n, g, amo, '-sym' in a)
    if cls is None:
        print(f"GAP {n} {g} NO (trivially: some prime has no allowed residue)"); return
    if '-cnf' in a:
        with open(opt('-cnf', ''), 'w') as f:
            f.write(f"p cnf {nv} {len(cls)}\n")
            for c in cls: f.write(' '.join(map(str, c)) + ' 0\n')
    from pysat.solvers import Solver
    with Solver(name=solver_name, bootstrap_with=cls) as S:
        timer = None
        if limit > 0:
            timer = threading.Timer(limit, lambda: S.interrupt()); timer.start()
            r = S.solve_limited(expect_interrupt=True)
        else:
            r = S.solve()
        if timer: timer.cancel()
        dt = time.time() - t0
        st = S.accum_stats() if hasattr(S, 'accum_stats') else {}
        if r is True:
            m = set(l for l in S.get_model() if l > 0)
            res = {}
            for (p, c), v in var.items():
                if v in m: res.setdefault(p, c)
            x = crt_x(ps, res)
            print(f"GAP {n} {g} YES {x} sat854 {solver_name} {dt:.1f}s", flush=True)
        elif r is False:
            print(f"GAP {n} {g} NO sat854 {solver_name} amo={amo} sym={'-sym' in a} vars={nv} clauses={len(cls)} {dt:.1f}s {st}", flush=True)
        else:
            print(f"GAP {n} {g} UNKNOWN sat854 {solver_name} limit {limit}s {st}", flush=True)

if __name__ == '__main__':
    main()
