#!/usr/bin/env python3
"""Session 27 (claude-1): offline harness for the grrg Mordell-Weil sieve.

grrg_chabauty.py with GRR_DUMP_DIR=dir writes, at every sieve_for(p) call, the sieve's numeric inputs (group tower data d, t,
e, |H|, Nneed, relations and the AJ hit coordinates for every sieve prime l; the bad and target classes at p) to a pickle.
This harness rebuilds the GData objects from such a dump and runs the REAL sieve_for / tlift_loop source, extracted from
../grr_part.py with ast (no copy), so different lift strategies and parameters can be tried in seconds instead of
re-running the 3-5 minute group setup.

Usage: sieve_harness.py DUMP.pkl [ENV=VALUE ...]     e.g.  sieve_harness.py d/1000000101_x_e-1_p11_pc.pkl GRR_TLIFT=1
Prints the sieve log and the result (moduli and effective filters, or None). Development tool only: decisions still come
from full grrg runs."""
import ast
import math
import os
import pickle
import sys
import time
import types

import numpy as np
import cypari2

pari = cypari2.Pari()
HERE = os.path.dirname(os.path.abspath(__file__))

dump = pickle.load(open(sys.argv[1], "rb"))
for kv in sys.argv[2:]:
    k, v = kv.split("=", 1)
    os.environ[k] = v


class GData:
    pass


data = {}
for l, dct in dump["data"].items():
    g = GData()
    for k, v in dct.items():
        if k != "hits":
            setattr(g, k, v)
    g.table = np.zeros(tuple(g.d), dtype=bool)
    if len(dct["hits"]):
        g.table[tuple(dct["hits"].T)] = True
    g.table_aff = None
    if "hits_aff" in dct:  # GRR_INTEGRAL dumps (session 27)
        g.table_aff = np.zeros(tuple(g.d), dtype=bool)
        if len(dct["hits_aff"]):
            g.table_aff[tuple(dct["hits_aff"].T)] = True
    data[l] = g

src = open(os.path.join(HERE, "..", "grr_part.py")).read()
tree = ast.parse(src)
want_f = {"canon", "filter_sound", "cof_table", "elem_order", "tlift_loop", "sieve_for"}
want_a = {"TLIFT", "TL_GMAX", "TL_MAXW", "TL_CHUNK", "TL_SAMPLE", "TL_SECS", "TL_MAXMOD", "TL_QSMALL", "TL_GFREE", "TL_SCMAX", "EFFECTIVE", "CUR_P"}
nodes = []
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name in want_f:
        nodes.append(node)
    elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in want_a for t in node.targets):
        nodes.append(node)
G = {"np": np, "math": math, "os": os, "time": time, "pari": pari, "R": dump["R"], "data": data, "SIEVE": dump["SIEVE"],
     "PCOF_ENV": dump["PCOF_ENV"], "INTEGRAL": dump.get("INTEGRAL", False), "__name__": "harness"}
exec(compile(ast.Module(body=nodes, type_ignores=[]), "grr_part.py(extract)", "exec"), G)
missing = want_f - set(G)
assert not missing, missing
p = dump["p"]
tgt = {tuple(c): None for c in dump["tgt"]}
bad = [tuple(int(x) for x in c) for c in zip(*np.nonzero(data[p].table)) if tuple(int(x) for x in c) not in tgt]
assert bad == [tuple(b) for b in dump["bad"]], "bad classes differ from the dump"
t0 = time.time()
res = G["sieve_for"](p, tgt, pcof=dump["pcof"])
print(f"RESULT p = {p}: {res}  ({time.time() - t0:.1f} s)")
