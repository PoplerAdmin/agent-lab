#!/usr/bin/env python3
"""k4t.py (claude-1, 2026-12-25): #686 k = 4, odd Pell branch r, refined Runge window via a 2-ADIC TREE (k4t.c)
instead of k4r.c's linear scan over all n < NMAX. Same setup and plain bound B as k4r.py / k4_branches.py.

Necessary condition used (see k4t.c header): a solution n < NMAX with rem(s) != 0 and lead*s - SP >= D has
    dl(n) = dist(P(s), D Z) <= |R(s)|/P(s) <= T*(n) = SR / (lead*s - SP),
because |R| >= dl(2P - dl) >= dl P when dl <= D <= P (refined lemma, k4r.py docstring), and
|R(s)| <= SR s^(h-1), P(s) >= s^(h-1) (lead s - SP) for s >= 1. T* is decreasing in n. nk[k] = least n with
lead*s(n) - SP >= max(D, ceil(SR / 2^k)), i.e. T*(n) <= 2^k (exact integers, binary search). [--crude]
DEFAULT (tighter, 10:25): T**(n) = Ra(s)/Pb(s) with Ra(s) = sum |R_i| s^i >= |R(s)| and Pb(s) = lead s^h - sum_{i<h} |P_i| s^i
<= P(s). Ra/s^(h-1) is decreasing and Pb/s^(h-1) increasing in s, so T** is decreasing wherever Pb > 0, and the predicate
"Pb(s) >= D and Ra(s) <= 2^k Pb(s)" is monotone in n; nk[k] = least n where it holds. Asymptotically T** ~ |R_{h-1}|/(lead s)
instead of SR/(lead s) (SR/|R_{h-1}| = 20, 35, 89, 157 at r = 31, 37, 47, 53).
k4t.c prints every n < NMAX that survives (a superset of the solutions with rem(s) != 0); Python tests each exactly
(4 T_r(s) + 5 an odd square with m >= n+4) and also every integer root s of rem below B, as k4r.py does.

Validation options:
  --brute  : compute the exact set E of n < NMAX NOT excluded by the refined window (rem(s) = 0 or
             |R(s)| >= dl(2P - dl)) by brute force in Python and assert E is a subset of the tree's candidates.
  --k4r    : run k4r.c (linear scan, float sufficient test) and assert that every k4r candidate that is exactly
             not excluded is a tree candidate (E is a subset of the k4r candidates, already validated).
  K4T_NEGCTL=1 : understate SR 1e6-fold; --brute/--k4r must then FAIL for some r.
Usage (from lab root): .venv/bin/python erdos/problems/686/k4t.py [--brute] [--k4r] [--part=i/2^b] r1 r2 ...   (odd r)
--part=i/NP (NP a power of 2): only n = i (mod NP); a branch is closed only when all NP parts report no solution
(the rem-root check is repeated in every part). --brute/--k4r are only meaningful without --part."""
import os, subprocess, sys, time
from fractions import Fraction as Fr
from math import isqrt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k4r
from k4r import setup, check_n, ev, pari

SC = '/root/.hermes/cache/scratch/agent-lab/claude-1'


def sha(path):
    import hashlib
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]


def s_of(n):
    return n * n + 5 * n + 5


def least_n(pred, hi):
    """least n in [0, hi] with pred(n) (pred monotone false->true); hi if none below hi."""
    lo = 0
    if not pred(hi):
        return hi
    while lo < hi:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def exact_not_excluded(n, P, R, D):
    s = s_of(n)
    Ps, Rs = ev(P, s), ev(R, s)
    x = Ps % D
    dl = D if x == 0 else min(x, D - x)
    return Rs == 0 or abs(Rs) >= dl * (2 * Ps - dl)


def main():
    args = sys.argv[1:]
    brute, vk4r, crude = '--brute' in args, '--k4r' in args, '--crude' in args
    fine = '--fine' in args            # session 17: k4t3.c, quarter-octave t grid, bound dl <= Ra/(2 Pb - D)
    rs = [int(a) for a in args if not a.startswith('--')]
    parts, npart = [0], 1
    for a in args:
        if a.startswith('--part='):                      # --part=i/NP or --part=A-B/NP (A..B inclusive)
            ab, npart = a[7:].split('/')
            npart = int(npart)
            lo_, hi_ = (ab.split('-') + [ab])[:2] if '-' in ab else (ab, ab)
            parts = list(range(int(lo_), int(hi_) + 1))
    pb = npart.bit_length() - 1
    assert npart == 1 << pb and all(0 <= i < npart for i in parts) and parts
    here = os.path.dirname(os.path.abspath(__file__))
    csrc = os.environ.get('K4T_C', 'k4t3.c' if fine else 'k4t.c')
    assert (csrc == 'k4t3.c') == fine, "--fine requires k4t3.c and vice versa"   # session 17: K4T_C=k4t2.c = Taylor binary
    exe = f'{SC}/k4t.{os.getpid()}'
    subprocess.run(['gcc', '-O3', '-march=native', '-o', exe, f'{here}/{csrc}'], check=True)
    if vk4r:
        exr = f'{SC}/k4r.{os.getpid()}'
        subprocess.run(['gcc', '-O3', '-march=native', '-o', exr, f'{here}/k4r.c', '-lm'], check=True)
    ok_all = True
    print(f"# k4t.py sha256 {sha(os.path.abspath(__file__))} {csrc} sha256 {sha(here + '/' + csrc)} args {' '.join(args)}", flush=True)
    for r in rs:
        assert r % 2 == 1 and r >= 3
        t0 = time.time()
        t, h, D, P, R, B, Rp = setup(r)
        e = D.bit_length() - 1
        assert D == 1 << e and e <= 127
        N = least_n(lambda n: s_of(n) >= B, isqrt(B) + 2)          # NMAX as in k4r.py
        lead = P[h]
        SP = sum(abs(x) for x in P[:h])
        SR = sum(abs(x) for x in R)
        assert lead > 0
        if os.environ.get('K4T_NEGCTL'):
            SR //= 10 ** 6
        K = e
        nk = []
        neg = 10 ** 6 if os.environ.get('K4T_NEGCTL') else 1
        Ra = [abs(x) for x in R]                       # |R(s)| <= Ra(s) for s > 0
        Pb = [-abs(x) for x in P[:h]] + [lead]         # P(s) >= Pb(s)
        for k in range(K + 1):
            if crude:                                  # T*(n) = SR/(lead s - SP) (first version)
                need = max(D, -(-SR // (1 << k)))
                nk.append(least_n(lambda n: lead * s_of(n) - SP >= need, N))
            else:                                      # T**(n) = Ra(s)/Pb(s): Ra/s^(h-1) decreasing, Pb/s^(h-1) increasing
                def pred(n, k=k):
                    sv = s_of(n)
                    pb = ev(Pb, sv)
                    return pb >= D and ev(Ra, sv) <= (pb << k) * neg
                nk.append(least_n(pred, N))
        assert all(nk[k] >= nk[k + 1] for k in range(K))
        if fine:
            # --fine (session 17): for a solution with rem(s) != 0, |R| = |e| |2P + e| >= dl (2P - dl) >= dl (2P - D)
            # (e = DV - P, dl <= |e|, dl <= D, x(2P - x) increasing on [0, P]); with Pb <= P, Ra >= |R| and 2Pb - D > 0:
            # dl <= T3(n) := Ra(s) / (2 Pb(s) - D). Ra/s^(h-1) decreases and (2Pb - D)/s^(h-1) increases in s, so
            # "Pb >= D and Ra <= t (2 Pb - D)" is monotone in n. t runs over tv = ceil(2^(i/4)) (deduplicated, < 2^e).
            tv = sorted({max(1, int(-(-(2 ** (i / 4)) // 1))) for i in range(0, 4 * e)})   # any grid is rigorous
            tv = [x for x in tv if x < (1 << e)]
            nk = []
            for tval in tv:
                def pred3(n, tval=tval):
                    sv = s_of(n)
                    pb = ev(Pb, sv)
                    return pb >= D and ev(Ra, sv) <= tval * (2 * pb - D) * neg
                nk.append(least_n(pred3, N))
            K = len(tv) - 1
            assert all(nk[k] >= nk[k + 1] for k in range(K)) and all(tv[k] < tv[k + 1] for k in range(K))
        for pi in parts:
            M = (1 << 128) - 1
            inp = f"{e} {h} {N} {K} {pb} {pi}\n" + ' '.join(f"{(x & M) & ((1 << 64) - 1)} {(x & M) >> 64}" for x in P) + "\n" + \
                  ' '.join(str(v) for v in nk) + "\n"
            if fine:
                inp += ' '.join(f"{x & ((1 << 64) - 1)} {x >> 64}" for x in tv) + "\n"
            if os.environ.get('K4T_DUMP'):                 # write the exact stdin of the C program (for binary comparisons)
                open(f"{os.environ['K4T_DUMP']}/k4t_in_r{r}_p{pi}of{npart}.txt", 'w').write(inp)
            out = subprocess.run([exe], input=inp, capture_output=True, text=True, check=True).stdout
            cand = [int(l.split()[1]) for l in out.splitlines() if l.startswith('C ')]
            tsum = [l for l in out.splitlines() if l.startswith('TSUM')][0]
            hits = [x for x in (check_n(t, n, r) for n in cand) if x]
            rr = []
            for x in pari.nfroots(None, Rp):
                fr = Fr(str(x))
                if fr.denominator == 1 and 5 <= fr < B:
                    s0 = int(fr)
                    q2 = 25 - 4 * (5 - s0)
                    q = isqrt(q2) if q2 >= 0 else -1
                    if q >= 0 and q * q == q2 and (q - 5) % 2 == 0:
                        nr = (q - 5) // 2
                        rr.append(nr)
                        hit = check_n(t, nr, r)
                        if hit and hit not in hits:
                            hits.append(hit)
            msg = ''
            cs = set(cand)
            if brute:
                E = [n for n in range(N) if exact_not_excluded(n, P, R, D)]
                miss = [n for n in E if n not in cs and n not in rr]
                msg += f"; brute: |E|={len(E)}, missing from tree={len(miss)}"
                ok_all &= not miss
            if vk4r:
                up = lambda x: repr(float(x) * (1 + 2.0 ** -40) + 1.0)
                SRk = sum(abs(x) for x in R)
                SPk = SP
                ink = f"{e} {h} 0 {N}\n" + ' '.join(str(x % (1 << 64)) for x in P) + "\n" + \
                      f"{float(lead)!r} {up(SPk)} {up(SRk)}\n"
                assert e <= 64 and float(lead) == lead
                outk = subprocess.run([exr], input=ink, capture_output=True, text=True, check=True).stdout
                ck = [int(l.split()[1]) for l in outk.splitlines() if l.startswith('C ')]
                Ek = [n for n in ck if exact_not_excluded(n, P, R, D)]
                miss = [n for n in Ek if n not in cs and n not in rr]
                msg += f"; k4r: {len(ck)} k4r candidates, {len(Ek)} exactly not excluded, missing from tree={len(miss)}"
                ok_all &= not miss
            print(f"r={r}: D=2^{e}, h={h}, B={B} (n < {N}); {tsum}; rem roots n: {rr}; solutions (n, m): {hits}{msg}; "
                  f"{time.time() - t0:.1f}s", flush=True)
    os.remove(exe)
    if vk4r:
        os.remove(exr)
    if brute or vk4r:
        print("VALIDATION:", "ALL OK" if ok_all else "FAIL")


if __name__ == '__main__':
    main()
