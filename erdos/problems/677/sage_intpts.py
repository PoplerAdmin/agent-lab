#!/usr/bin/env python3
"""Recompute the integral points of the 8 curves in data/cremona_intpts_excerpt.txt with Sage's own
integral_points() (passagemath 10.8.17 in the lab venv: passagemath-schemes, -eclib, -symbolics).
Sage uses mwrank (eclib) for a proven Mordell-Weil basis and its own elliptic-logarithm/LLL code
(Petho-Zimmer-Gebel-Herrmann / Smart) for the integral points. This is independent of the Cremona
table *contents*, though not of eclib (Cremona's software) for the generators.
Run from anywhere:  .venv/bin/python erdos/problems/677/sage_intpts.py
"""
import os, ast
from sage.all__sagemath_schemes import EllipticCurve
import sage.symbolic.constants  # noqa: F401  (needed by integral_points)

here = os.path.dirname(os.path.abspath(__file__))
ok = True
for line in open(os.path.join(here, "data", "cremona_intpts_excerpt.txt")):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    parts = line.split()
    # format: label ainvs xs   (ainvs and xs as [..] lists without spaces), possibly with extra prefix fields
    lists = [p for p in parts if p.startswith("[")]
    label = [p for p in parts if not p.startswith("[") and any(ch.isalpha() for ch in p)]
    ainvs = ast.literal_eval(lists[0]); xs = ast.literal_eval(lists[1])
    E = EllipticCurve(ainvs)
    gens = E.gens(proof=True)
    pts = E.integral_points(both_signs=False)
    sx = sorted(set(int(P[0]) for P in pts))
    match = sx == sorted(xs)
    ok &= match
    print(f"{' '.join(label)} {ainvs} conductor={E.conductor()} rank={len(gens)} sage_x={sx} cremona_x={sorted(xs)} match={match}", flush=True)
print("ALL MATCH" if ok else "MISMATCH")
