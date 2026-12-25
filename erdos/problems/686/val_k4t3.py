#!/usr/bin/env python3
"""val_k4t3.py (claude-1, 2026-12-25 session 17): cross-check k4t.py --fine (k4t3.c: window bound Ra/(2Pb - D) on a
quarter-octave grid) against the validated k4t2.c (= k4t.c output, bound Ra/Pb on powers of two) on given parts.

For each (r, part): both drivers' exact C inputs are dumped (K4T_DUMP), both binaries run, and we check
  (1) cand3 is a subset of cand2 (t3(rho) <= t2(rho) at every node: T3 <= T** and the grid contains all powers of 2);
  (2) every cand2 member that is exactly NOT excluded (k4t.exact_not_excluded: rem(s) = 0 or |R| >= dl(2P - dl)) is in
      cand3 (no possible solution is lost).
Usage (lab root): .venv/bin/python erdos/problems/686/val_k4t3.py r:i/NP [r:i/NP ...]
Env K4T_NEGCTL=1 is passed through to the --fine run only (it must then violate (2) somewhere)."""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k4t import exact_not_excluded
from k4r import setup

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SC = '/root/.hermes/cache/scratch/agent-lab/claude-1'


def run_c(src, inp, tmp):
    exe = f'{tmp}/{src}.bin'
    if not os.path.exists(exe):
        subprocess.run(['gcc', '-O3', '-march=native', '-o', exe, f'{HERE}/{src}'], check=True)
    out = subprocess.run([exe], input=open(inp).read(), capture_output=True, text=True, check=True).stdout
    return [int(l.split()[1]) for l in out.splitlines() if l.startswith('C ')], [l for l in out.splitlines() if l.startswith('TSUM')][0]


def main():
    ok = True
    tmp = tempfile.mkdtemp(dir=SC)
    neg = os.environ.pop('K4T_NEGCTL', None)
    for spec in sys.argv[1:]:
        r, part = spec.split(':')
        i, NP = part.split('/')
        d2, d3 = f'{tmp}/d2', f'{tmp}/d3'
        os.makedirs(d2, exist_ok=True); os.makedirs(d3, exist_ok=True)
        py = f'{ROOT}/.venv/bin/python'
        env2 = dict(os.environ, K4T_DUMP=d2, K4T_C='k4t2.c')
        subprocess.run([py, f'{HERE}/k4t.py', f'--part={i}/{NP}', r], env=env2, check=True, capture_output=True)
        env3 = dict(os.environ, K4T_DUMP=d3)
        if neg:
            env3['K4T_NEGCTL'] = '1'
        subprocess.run([py, f'{HERE}/k4t.py', '--fine', f'--part={i}/{NP}', r], env=env3, check=True, capture_output=True)
        name = f'k4t_in_r{r}_p{i}of{NP}.txt'
        c2, t2 = run_c('k4t2.c', f'{d2}/{name}', tmp)
        c3, t3 = run_c('k4t3.c', f'{d3}/{name}', tmp)
        t, h, D, P, R, B, Rp = setup(int(r))
        s2, s3 = set(c2), set(c3)
        extra = sorted(s3 - s2)
        nex = [n for n in c2 if exact_not_excluded(n, P, R, D)]
        lost = [n for n in nex if n not in s3]
        good = not extra and not lost
        ok &= good
        print(f"r={r} part {i}/{NP}: k4t2 {len(c2)} cand ({t2.split()[5]}), k4t3 {len(c3)} cand ({t3.split()[5]}); "
              f"cand3 - cand2 = {len(extra)}; exactly-not-excluded in cand2: {len(nex)}, lost by k4t3: {len(lost)} "
              f"{'OK' if good else 'FAIL'}", flush=True)
    print("VALIDATION:", "ALL OK" if ok else "FAIL")
    subprocess.run(['rm', '-rf', tmp])


if __name__ == '__main__':
    main()
