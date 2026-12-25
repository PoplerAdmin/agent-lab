#!/usr/bin/env python3
"""Consistency check of the 2-descent behind Lemma 7 (proof_k4_squares.md): run cp_descent.py UNMODIFIED in poly mode for
C_b: y^2 = u^5 + 8(5u^2-20u+16)^2, keep its globals, and test the images of the known rational divisor classes:
  E = [u^2 - 12u + 16, 120u - 192]  -> (-1)^2 U(theta) = theta^2 - 12 theta + 16  (must be in Sel, and not a square in L)
  D = [(1,3) - inf] = -2E           -> 1 - theta (x0 - theta at x0 = 1; must be in Sel and a square in L)
A rational class whose image fails a local condition would expose a bug in the local images.
Usage: cb_selcheck.py
"""
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "cp_descent.py")).read()
sys.argv = ["cp_descent.py", "poly", "X^5+8*(5*X^2-20*X+16)^2", "1"]
g = {"__name__": "__cp_descent__"}
try:
    exec(compile(src, "cp_descent.py", "exec"), g)
except SystemExit:
    pass
print("dim Sel^2 =", g["dimsel"])
for name, elt in [("E", "t^2-12*t+16"), ("D", "1-t"), ("E+D=-E", "lift(Mod((t^2-12*t+16)*(1-t), %s))" % g["FPOL"])]:
    cond = g["conditions"](elt)
    print(f"image of {name}: {elt}: local condition vector {cond} -> in Sel: {all(b == 0 for b in cond)}; "
          f"square in L: {g['is_square_L'](elt)}")
