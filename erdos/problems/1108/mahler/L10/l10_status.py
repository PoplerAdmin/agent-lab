#!/usr/bin/env python3
"""L = 10 status table (session 23): classify all 256 ten-digit patterns from the outputs in this directory.
Methods: Mihailescu (1000000001, x^9 + 1), red_branches (out_red_branches_L10.txt), elliptic curves (out_l10_reducible.txt,
out_l10_singular_ec.txt, out_cover_ec.txt, out_quartic_branches_L10.txt), gr1g / gr1tg / gr1t2g / gr2g Chabauty (out_gr1g_<pat>.txt / out_gr1tg_<pat>.txt / out_gr1t2g_<pat>.txt /
out_gr2g_<pat>.txt with a '=> C(Q)' line; gr2tg: out_gr2tg_<pat>_e0/e1.txt, both classes decided; conditional on the scan's rank bound). Open patterns are listed with factor degrees and the scan's rank bounds. Usage: l10_status.py"""
import ast
import os
import re
here = os.path.dirname(os.path.abspath(__file__))
scan = {}
for ln in open(f"{here}/out_l10_scan.txt"):
    m = re.match(r"pattern (\d+): (.*)", ln)
    if m:
        scan[m.group(1)] = m.group(2)
excl = {}
rb = open(f"{here}/out_red_branches_L10.txt").read()
for p in ast.literal_eval(re.search(r"EXCLUDED by Runge/congruence branches: (\[.*?\])", rb).group(1)):
    excl.setdefault(p, []).append("red_branches")
m = re.search(r"=> patterns treated: (\[.*?\]); with a square f\(k\), k >= 5: (\[.*?\])", open(f"{here}/out_l10_reducible.txt").read())
for p in set(ast.literal_eval(m.group(1))) - set(ast.literal_eval(m.group(2))):
    excl.setdefault(p, []).append("elliptic")
if "=> 1101111011: EXCLUDED" in open(f"{here}/out_l10_singular_ec.txt").read():
    excl.setdefault("1101111011", []).append("elliptic(singular)")
if os.path.exists(f"{here}/out_cover_ec.txt"):
    for m in re.finditer(r"^(\d{10}): E = .*\n.*-> EXCLUDED", open(f"{here}/out_cover_ec.txt").read(), re.M):
        excl.setdefault(m.group(1), []).append("elliptic(cover t = X^3)")
tors_seen = set()
for fn in sorted(os.listdir(here)):
    m = re.match(r"out_(gr1g|gr1tg|gr1t2g|gr2g)_(\d{10})(?:_wide|_wdisc|_idx)?\.txt$", fn)  # _wide, _wdisc, _idx: session 25 runs (GR1G_NMAX; GR1G_WDISC=1; GR2_IDXSAT=1)
    if m and re.search(r"^=> C\(Q\)", open(f"{here}/{fn}").read(), re.M):
        excl.setdefault(m.group(2), []).append(m.group(1))
    # session 26: grrg (rank r, irreducible F; grrg_chabauty.py) counts ONLY if its negative control (out_negctl_grrg_<pat>.txt)
    # exists and is NOT decided, and no point of the decided C(Q) has integral x >= 5
    m = re.match(r"out_grrg_(\d{10})(_b|_t|_i)?\.txt$", fn)  # _b: retry round (run_l10_grrg_list2.sh); _t: GRR_TLIFT round (list3, session 27)
    if m:
        txt_ = open(f"{here}/{fn}").read()
        mm = re.search(r"^=> C\(Q\) = \{inf\} \+ (\[.*?\]) \(conditional", txt_, re.M)
        # session 27, _i: GRR_INTEGRAL round (run_l10_grrg_list4.sh): the run claims only the points with x in Z, which is what Mahler needs
        integral_only = not mm
        mm = mm or re.search(r"^=> INTEGRAL POINTS: every point of C with x in Z is in (\[.*?\]) \(conditional", txt_, re.M)
        neg = f"{here}/out_negctl_grrg_{m.group(1)}{m.group(2) or ''}.txt"
        if mm and os.path.exists(neg) and re.search(r"^=> NOT decided", open(neg).read(), re.M):
            from fractions import Fraction
            xs = [Fraction(x) for x, y in ast.literal_eval(mm.group(1))]
            if not any(x.denominator == 1 and x >= 5 for x in xs):
                excl.setdefault(m.group(1), []).append("grrg(integral)" if integral_only else "grrg")
    # session 26: grrg torsion mode: BOTH classes decided, each with a control that is NOT decided, no integral x >= 5
    # session 27: a class may be decided in round '' or in the retry round _t (run_l10_grrg_tlist3.sh); each class claim stands alone
    m = re.match(r"out_grrg_(\d{10})_e[01](?:_t)?\.txt$", fn)
    if m and m.group(1) not in tors_seen:
        tors_seen.add(m.group(1))
        pat, ok, xs = m.group(1), True, []
        for e in (0, 1):
            found = None
            for sfx in ("", "_t"):
                fo, fn_ = f"{here}/out_grrg_{pat}_e{e}{sfx}.txt", f"{here}/out_negctl_grrg_{pat}_e{e}{sfx}.txt"
                mm = os.path.exists(fo) and re.search(rf"^=> CLASS eps = {e}: every (?:rational|INTEGRAL) point of class {e} is in \{{inf\}} \+ (\[.*?\]) \+ Weierstrass", open(fo).read(), re.M)  # INTEGRAL: GRR_INTEGRAL runs (session 27)
                if mm and os.path.exists(fn_) and re.search(r"^=> CLASS eps = \d: NOT decided", open(fn_).read(), re.M):
                    found = mm
                    break
            if not found:
                ok = False
                break
            xs += [x for x, y in ast.literal_eval(found.group(1))]
        if ok:
            from fractions import Fraction
            if not any(Fraction(x).denominator == 1 and Fraction(x) >= 5 for x in xs):
                excl.setdefault(pat, []).append("grrg(torsion)")  # some classes may be INTEGRAL-only claims (GRR_INTEGRAL), enough for Mahler
    # session 25: gr2t2g (three Q-factors, rank 2) decides a pattern only if ALL FOUR classes eps = 0..3 are decided
    m = re.match(r"out_gr2t2g_(\d{10})_e0\.txt$", fn)
    if m:
        ok = all(os.path.exists(f"{here}/out_gr2t2g_{m.group(1)}_e{e}.txt") and
                 re.search(rf"^=> CLASS eps = {e}: every rational point", open(f"{here}/out_gr2t2g_{m.group(1)}_e{e}.txt").read(), re.M)
                 for e in (0, 1, 2, 3))
        if ok:
            excl.setdefault(m.group(1), []).append("gr2t2g")
    # session 24: gr2tg (two Q-factors, rank 2) decides a pattern only if BOTH classes eps = 0, 1 are decided
    m = re.match(r"out_gr2tg_(\d{10})_e0\.txt$", fn)
    if m:
        ok = all(os.path.exists(f"{here}/out_gr2tg_{m.group(1)}_e{e}.txt") and
                 re.search(rf"^=> CLASS eps = {e}: every rational point", open(f"{here}/out_gr2tg_{m.group(1)}_e{e}.txt").read(), re.M)
                 or any(os.path.exists(f"{here}/out_gr2tg_{m.group(1)}_e{e}_{sfx}.txt") and  # session 25: GR2T_IDXSAT / GR2T_WDISC runs
                        re.search(rf"^=> CLASS eps = {e}: every rational point", open(f"{here}/out_gr2tg_{m.group(1)}_e{e}_{sfx}.txt").read(), re.M)
                        for sfx in ("idx", "wdisc"))
                 for e in (0, 1))
        if ok:
            excl.setdefault(m.group(1), []).append("gr2tg")
if os.path.exists(f"{here}/out_quartic_branches_L10.txt"):  # session 25: degree-4 sub-products, rank-0 branch curves (unconditional)
    mq = re.search(r"EXCLUDED \(all branches.*?\): \d+: (\[.*?\])", open(f"{here}/out_quartic_branches_L10.txt").read())
    for p in ast.literal_eval(mq.group(1)):
        excl.setdefault(p, []).append("quartic(rank 0)")
if os.path.exists(f"{here}/out_combine_branches_L10.txt"):  # session 25: branch-wise red_branches + quartic (unconditional)
    mc = re.search(r"combination.*?: \d+: (\[.*?\])", open(f"{here}/out_combine_branches_L10.txt").read())
    for p in ast.literal_eval(mc.group(1)):
        excl.setdefault(p, []).append("red_branches+quartic")
if os.path.exists(f"{here}/quot/out_quot_branches.txt"):  # session 28: quotients of the last open branch curve (quot/quot_branches.py)
    for m in re.finditer(r"^=> (\d{10}): EXCLUDED \((unconditional|conditional)", open(f"{here}/quot/out_quot_branches.txt").read(), re.M):
        excl.setdefault(m.group(1), []).append("quotient(rank-0 EC)" if m.group(2) == "unconditional" else "quotient(genus-2 grrg)")
import glob  # session 29: rank-0 odd-degree branch curves (branch_rank0.py; conditional on their dim Sel^2)
for bf in sorted(glob.glob(f"{here}/out_branch_rank0_L10_d*.txt")):
    for m in re.finditer(r"^=> (\d{10}): EXCLUDED \(conditional on dim Sel\^2 of the branch curves", open(bf).read(), re.M):
        excl.setdefault(m.group(1), []).append("branch-rank0")
# session 29: rank-1 branch curves via grrg torsion mode (branch_grrg_harvest.py: every branch of one A-line closed; grrg decisions
# need NOT-decided controls in both classes; conditional on the branch curves' dim Sel^2)
for bf in sorted(glob.glob(f"{here}/out_branch_grrg_L10.txt")):
    for m in re.finditer(r"^=> (\d{10}): EXCLUDED \(conditional on dim Sel\^2 of the branch curves", open(bf).read(), re.M):
        excl.setdefault(m.group(1), []).append("branch-grrg")
excl.setdefault("1000000001", []).append("Mihailescu")
allp = ["1" + format(i, "08b") + "1" for i in range(256)]
# session 30: UNCONDITIONAL Pell-orbit sieve (L12/pell_sieve.py): every branch q(k) = d a^2 of a positive definite quadratic factor q
# closed (d = 1 directly, d > 1 by the sieve on the Pell orbits, completeness of the orbits checked by brute force); outputs
# L12/out_pell_sieve*.txt, lines '<pattern>: EXCLUDED (unconditional: ...'. Counted only if the independent re-verification
# L12/check_pell.py (CF unit, Nagell-bound representatives, CRT-merge sieve; outputs L12/out_check_pell*.txt) also says
# '<pattern>: VERIFIED EXCLUDED'.
_cpv = set()
for _pf in sorted(glob.glob(f"{here}/../L12/out_check_pell*.txt")):
    _cpv |= set(re.findall(r"^(\d{10}): VERIFIED EXCLUDED$", open(_pf).read(), re.M))
for _pf in sorted(glob.glob(f"{here}/../L12/out_pell_sieve*.txt")):
    for _m in re.finditer(r"^(\d{10}): EXCLUDED \(unconditional: every branch of a quadratic factor closed\)", open(_pf).read(), re.M):
        if _m.group(1) in _cpv and "pell-sieve" not in excl.get(_m.group(1), []):
            excl.setdefault(_m.group(1), []).append("pell-sieve")
n_ex = sum(1 for p in allp if p in excl)
print(f"L = 10: {n_ex} of 256 patterns excluded for all k >= 5 (CLAIMED; Chabauty ones conditional on the descent rank bound)")
by = {}
for p in allp:
    for meth in excl.get(p, []):
        by[meth] = by.get(meth, 0) + 1
print("by method (a pattern may count under several):", by)
print("open patterns:")
for p in allp:
    if p not in excl:
        s = scan.get(p, "?")
        fd = re.search(r"factor degrees (\[[^\]]*\])", s)
        rk = re.search(r"\d+ <= rank J\(Q\) <= \d+", s)
        ix = re.search(r"integral x >= 5: (\[[^\]]*\])", s)
        print(f"  {p}: {fd.group(1) if fd else s[:40]}; {rk.group(0) if rk else '-'}; integral x >= 5 (height <= 300): {ix.group(1) if ix else '?'}")
