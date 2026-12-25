#!/usr/bin/env python3
"""k4r.py (claude-1, 2026-12-25 session 16): odd Pell branches r of #686 k = 4 (P(m,4) = a^2 P(n,4)) with the REFINED
Runge window, so that much larger r can be closed than with k4_branches.py (which checks every n below the plain
Runge bound directly; r = 29 needed n up to 2e7 and the job timed out there).

Setup (k4_branches.py): s = n^2+5n+5, a solution needs w^2 = 4 T_r(s) + 5 (w = 2m+5, m >= n+4); with Y = 2n+5,
V = Y w satisfies V^2 = f_r(s) = (4s+5)(4T_r(s)+5), deg f_r = r+1 even with square leading coefficient for odd r.
G = polynomial part of sqrt(f_r), rem = f_r - G^2 (deg rem < h = (r+1)/2), D = lcm of denominators of G (a power of
2), P = D G, R = D^2 rem; then (D V)^2 = P(s)^2 + R(s).
REFINED WINDOW (same lemma as erdos/problems/1108/mahler/runge_odd2.c): put e = D V - P(s). Then R(s) = e (2 P(s) + e)
and e = -P(s) (mod D), because D V is a multiple of D. If R(s) != 0 then e != 0, so |e| >= dl(s) := (D if D | P(s), else
min(r, D - r) with r = P(s) mod D). With V >= 0: if e > 0, R >= dl(2P+dl); if e < 0 then -P <= e <= -dl and -e(2P+e)
is concave in e, so |R| >= min(dl(2P-dl), P^2) = dl(2P-dl). Hence a solution with R(s) != 0 needs
|R(s)| >= dl(s) (2 P(s) - dl(s)).
k4r.c scans n < NMAX (s < B, B = the plain Runge bound of k4_branches.py, certified by exact PARI polsturm; for s >= B
the plain window already excludes everything and rem has no root there). It prints the n NOT excluded by a
conservative sufficient form of that inequality. Python checks every printed n exactly (4 T_r(s) + 5 square?), plus
every integer root s of rem below B (where the window says nothing).
--verify: additionally re-checks EVERY excluded n exactly with big integers (|R(s)| < dl(2P - dl) and R(s) != 0), to
validate the C scan; feasible for r <= 23.
Usage (from lab root): .venv/bin/python erdos/problems/686/k4r.py [--verify] [--part=i/np] r1 r2 ...   (odd r)
--part=i/np scans only the i-th of np contiguous n ranges (the rem-root check is repeated in every part); a branch is
closed only when all np parts report no solution."""
import os, subprocess, sys
from fractions import Fraction as Fr
from math import isqrt, lcm
import cypari2
pari = cypari2.Pari()
sys.setrecursionlimit(10000)


def cheb_T(r):
    a, b = [1], [0, 1]
    for _ in range(r - 1):
        c = [0] + [2 * x for x in b]
        for i, x in enumerate(a):
            c[i] -= x
        a, b = b, c
    return b


def ev(p, s):
    v = 0
    for c in reversed(p):
        v = v * s + c
    return v


def mul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            out[i + j] += x * y
    return out


def topoly(cs):
    return pari('Pol([' + ','.join(str(c) for c in reversed(cs)) + '])')


def setup(r):
    t = cheb_T(r)
    w4 = [4 * c for c in t]
    w4[0] += 5
    f = mul([5, 4], w4)
    d = len(f) - 1
    h = d // 2
    F = list(reversed(f))
    g = [Fr(0)] * (h + 1)
    g[0] = Fr(isqrt(f[-1]))
    assert g[0] ** 2 == f[-1]
    for k in range(1, h + 1):
        g[k] = (F[k] - sum(g[i] * g[k - i] for i in range(1, k))) / (2 * g[0])
    G = list(reversed(g))
    G2 = mul(G, G)
    rem = [Fr(f[i]) - (G2[i] if i < len(G2) else 0) for i in range(len(f))]
    D = 1
    for c in G:
        D = lcm(D, c.denominator)
    assert D & (D - 1) == 0, "D must be a power of 2"
    P = [int(c * D) for c in G]
    R = [int(c * D * D) for c in rem]
    assert all(Fr(x) == c * D for x, c in zip(P, G)) and all(Fr(x) == c * D * D for x, c in zip(R, rem))
    assert all(x == 0 for x in R[h:]) and any(R)
    R = R[:h]
    # plain Runge bound B exactly as in k4_branches.py: Q+- = P +- R > 0 on [B, oo), rem has no root >= B
    Qp = topoly([a + (R[i] if i < h else 0) for i, a in enumerate(P)])
    Qm = topoly([a - (R[i] if i < h else 0) for i, a in enumerate(P)])
    roots = [x for Q in (Qp, Qm) for x in pari.polrootsreal(Q)]
    B = max(5, int(pari.ceil(max(roots))) + 1 if roots else 5)
    for Q in (Qp, Qm):
        assert int(pari.polsturm(Q, pari(f'[{B}, +oo]'))) == 0 and pari.subst(Q, 'x', B) > 0
    Rp = topoly(R)
    assert int(pari.polsturm(Rp, pari(f'[{B}, +oo]'))) == 0 and pari.subst(Rp, 'x', B) != 0
    return t, h, D, P, R, B, Rp


def check_n(t, n, r):
    s = n * n + 5 * n + 5
    v = 4 * ev(t, s) + 5
    w = isqrt(v)
    if w * w == v and (w - 5) % 2 == 0 and (w - 5) // 2 >= n + 4:
        return (n, (w - 5) // 2)
    return None


def main():
    args = sys.argv[1:]
    verify = '--verify' in args
    rs = [int(a) for a in args if not a.startswith('--')]
    part, npart = 0, 1
    for a in args:
        if a.startswith('--part='):
            part, npart = map(int, a[7:].split('/'))
    here = os.path.dirname(os.path.abspath(__file__))
    sc = '/root/.hermes/cache/scratch/agent-lab/claude-1'
    exe = f'{sc}/k4r.{os.getpid()}'
    subprocess.run(['gcc', '-O3', '-march=native', '-o', exe, f'{here}/k4r.c', '-lm'], check=True)
    for r in rs:
        assert r % 2 == 1 and r >= 3
        t, h, D, P, R, B, Rp = setup(r)
        e = D.bit_length() - 1
        lo, hi = 0, isqrt(B) + 2                       # least n with n^2+5n+5 >= B
        while lo < hi:
            mid = (lo + hi) // 2
            if mid * mid + 5 * mid + 5 >= B:
                hi = mid
            else:
                lo = mid + 1
        nmax = lo
        lead = P[h]
        SP = sum(abs(x) for x in P[:h])
        SR = sum(abs(x) for x in R)
        assert lead >= D > 0          # needed for dl <= D <= lead in the sufficient test (k4r.c)
        up = lambda x: repr(float(x) * (1 + 2.0 ** -40) + 1.0)
        if os.environ.get('K4R_NEGCTL'):           # negative control: understate SR 1e6-fold; --verify must FAIL
            SR //= 10 ** 6
        n0, n1 = nmax * part // npart, nmax * (part + 1) // npart     # contiguous n range of this part
        inp = f"{e} {h} {n0} {n1}\n" + ' '.join(str(x % (1 << 64)) for x in P) + "\n" + f"{float(lead)!r} {up(SP)} {up(SR)}\n"
        assert float(lead) == lead, "lead must be exact in double"
        out = subprocess.run([exe], input=inp, capture_output=True, text=True, check=True).stdout
        cand = [int(l.split()[1]) for l in out.splitlines() if l.startswith('C ')]
        ksum = [l for l in out.splitlines() if l.startswith('KSUM')][0]
        hits = [x for x in (check_n(t, n, r) for n in cand) if x]
        # integer roots of rem below B (the window says nothing there): s0 = n^2+5n+5 ?
        rr = []
        for x in pari.nfroots(None, Rp):
            fr = Fr(str(x))
            if fr.denominator == 1 and 5 <= fr < B:
                s0 = int(fr)
                q2 = 25 - 4 * (5 - s0)
                q = isqrt(q2) if q2 >= 0 else -1
                if q >= 0 and q * q == q2 and (q - 5) % 2 == 0 and (q - 5) // 2 >= 0:
                    nr = (q - 5) // 2          # (was 'n0', which shadowed the part's range start used by --verify)
                    rr.append(nr)
                    hit = check_n(t, nr, r)
                    if hit and hit not in hits:
                        hits.append(hit)
        msg = ''
        if verify:
            cs = set(cand)
            bad = 0
            for n in range(n0, n1):
                if n in cs:
                    continue
                s = n * n + 5 * n + 5
                Ps, Rs = ev(P, s), ev(R, s)
                rr_ = Ps % D
                dl = D if rr_ == 0 else min(rr_, D - rr_)
                if not (Rs != 0 and abs(Rs) < dl * (2 * Ps - dl)):
                    bad += 1
            msg = f"; verify: {n1 - n0 - len(cs)} exclusions re-checked exactly, {bad} wrong"
            assert bad == 0 or os.environ.get('K4R_NEGCTL'), msg
        print(f"r={r} part {part}/{npart}: D=2^{e}, h={h}, plain bound B = {B} (n < {nmax}); {ksum}; rem roots s=n^2+5n+5 below B: {rr}; "
              f"solutions (n, m): {hits}{msg}", flush=True)
    os.remove(exe)


if __name__ == '__main__':
    main()
