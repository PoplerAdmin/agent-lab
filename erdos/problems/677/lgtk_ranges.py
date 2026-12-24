#!/usr/bin/env python3
"""Print the exact (l, mlo, mhi) ranges of proof_lgtk.md for a given k as 'l:mlo:mhi' arguments for lgtk.c.
Usage: lgtk_ranges.py k      (e.g.  bin/lgtk 11 $(python3 lgtk_ranges.py 11))"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lgtk import ranges_for_k
k = int(sys.argv[1])
old = len(sys.argv) > 2 and sys.argv[2] == "old"
print(" ".join(f"{l}:{lo}:{hi}" for l, lo, hi in ranges_for_k(k, old)))
