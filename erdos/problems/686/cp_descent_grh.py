#!/usr/bin/env python3
"""GRH-conditional variant of cp_descent.py for exploration: executes cp_descent.py UNMODIFIED on disk, with only the
bnfcertify step replaced in memory (class group / units then rest on GRH via PARI bnfinit). Output is NOT a proof.
Usage: cp_descent_grh.py poly 'F(X)' [SEED]   (same arguments as cp_descent.py)
"""
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "cp_descent.py")).read()
old = 'cert = int(pari("bnfcertify(bnf)"))'
assert src.count(old) == 1
src = src.replace(old, 'cert = 1; print("bnfcertify SKIPPED: everything below is conditional on GRH")')
sys.argv = ["cp_descent.py"] + sys.argv[1:]
exec(compile(src, "cp_descent.py[grh]", "exec"), {"__name__": "__main__"})
