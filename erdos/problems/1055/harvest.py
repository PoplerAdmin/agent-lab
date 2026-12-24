#!/usr/bin/env python3
"""Harvest an es_dfs job log for Erdős #1055.

Copies the log to out/, checks every level minimum independently (verify_class.cls) against the OEIS
terms, flags new terms, and prints the p_{R+1} prediction from the class-R primes in the log.
Usage (lab root): .venv/bin/python erdos/problems/1055/harvest.py jobs/es1055m-1e16.log
"""
import sys, os, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_class as vc
from growth import predict_next

log = sys.argv[1]
txt = open(log).read()
m = re.search(r'# es_dfs sign=([+-]\d) R=(\d+) X=(\d+)', txt)
if not m:
    sys.exit("not an es_dfs log")
sign, R, X = int(m.group(1)), int(m.group(2)), int(m.group(3))
if '# tests=' not in txt:
    print("WARNING: run not finished (no final '# tests=' line); minima below are partial")
dst = os.path.join(HERE, 'out', f"dfs_{'plus' if sign > 0 else 'minus'}_R{R}_X{X}.txt")
shutil.copy(log, dst); print("copied to", dst)
vc.SIGN = sign
sys.setrecursionlimit(10000)
oeis = vc.OEIS[sign]
for mm in re.finditer(r'^level +(\d+) Y=(\d+) K=\d+ count=(\d+) min=(\d+)', txt, re.M):
    j, Y, cnt, mn = map(int, mm.groups())
    known = oeis[j - 1] if j <= len(oeis) else None
    if cnt == 0:
        note = f"none <= {Y}" + (f" (consistent: a({j})={known} > Y)" if known and known > Y else
                                 (" ** CONTRADICTS OEIS **" if known else " => a(%d) > %d (new bound)" % (j, Y)))
    else:
        c = vc.cls(mn) if vc.is_prime(mn) else None
        ok = (c == j)
        if known is None:
            note = f"min={mn} class={c} {'OK' if ok else 'FAIL'}  ** NEW TERM a({j}) = {mn} (CLAIMED; needs review) **"
        else:
            note = f"min={mn} class={c} {'OK' if ok else 'FAIL'} " + ("= OEIS, minimality confirmed" if mn == known else f"** DIFFERS from OEIS a({j})={known} **")
    print(f"level {j:2d}: count={cnt} {note}")
for r in (R - 1, R):
    qs = [int(v) for v in re.findall(rf'^class {r} prime (\d+)', txt, re.M)]
    if qs:
        print(f"class-{r} primes listed: {len(qs)} (complete up to Y_{r}); heuristic prediction for a({r+1}):", end=' ')
        predict_next(qs, X=X if r == R - 1 else 2 * X)
