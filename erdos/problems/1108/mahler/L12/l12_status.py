#!/usr/bin/env python3
"""L = 12 REDUCIBLE patterns: status table from the output files (session 28, claude-1; earlier totals were assembled by hand in NOTES).
Sources (all CLAIMED; unconditional unless noted):
  red_branches  out_red_branches_L12.txt  'pattern P: ... EXCLUDED'
  elliptic      out_l12_reducible_ec.txt  '=> patterns treated: [...]; with a square f(k), k >= 5: []' (all treated patterns excluded)
  quartic       out_quartic_branches_L12.txt  'EXCLUDED (all branches of one A closed ...): n: [...]'
  combination   out_combine_branches_L12.txt  'pattern P: all branches of A = ... closed'
  quotient / Mihailescu  ../L10/quot/out_quot_branches_L12.txt  '=> P: EXCLUDED (...)'
  branch-rank0  ../L10/out_branch_rank0_L12_d*.txt  '=> P: EXCLUDED (...)' (session 29; conditional on the branch curves' dim Sel^2)
Usage: l12_status.py   (prints the count and the open reducible patterns)"""
import ast
import os
import re
import cypari2

pari = cypari2.Pari()
here = os.path.dirname(os.path.abspath(__file__))
excl = {}
for m in re.finditer(r"^pattern (\d{12}): .*EXCLUDED", open(f"{here}/out_red_branches_L12.txt").read(), re.M):
    excl.setdefault(m.group(1), []).append("red_branches")
m = re.search(r"=> patterns treated: (\[.*?\]); with a square f\(k\), k >= 5: (\[.*?\])", open(f"{here}/out_l12_reducible_ec.txt").read())
bad = set(ast.literal_eval(m.group(2)))
for p in ast.literal_eval(m.group(1)):
    if p not in bad:
        excl.setdefault(p, []).append("elliptic")
mq = re.search(r"EXCLUDED \(all branches.*?\): \d+: (\[.*?\])", open(f"{here}/out_quartic_branches_L12.txt").read())
for p in ast.literal_eval(mq.group(1)):
    excl.setdefault(p, []).append("quartic")
for m in re.finditer(r"^pattern (\d{12}): all branches of A = .* closed", open(f"{here}/out_combine_branches_L12.txt").read(), re.M):
    excl.setdefault(m.group(1), []).append("combination")
qf = f"{here}/../L10/quot/out_quot_branches_L12.txt"
if os.path.exists(qf):
    for m in re.finditer(r"^=> (\d{12}): EXCLUDED \((.*)\)", open(qf).read(), re.M):
        excl.setdefault(m.group(1), []).append("Mihailescu" if "Mihailescu" in m.group(2) else
                                               ("quotient(rank-0 EC)" if m.group(2).startswith("unconditional") else
                                                "quotient(genus-2 rank 0)" if "rank 0" in m.group(2) else "quotient(genus-2 grrg)"))
import glob
for bf in sorted(glob.glob(f"{here}/../L10/out_branch_rank0_L12_d*.txt")):
    for m in re.finditer(r"^=> (\d{12}): EXCLUDED \(conditional on dim Sel\^2 of the branch curves", open(bf).read(), re.M):
        excl.setdefault(m.group(1), []).append("branch-rank0")
# session 29: rank-1 branch curves via grrg torsion mode (branch_grrg_harvest.py: every branch of one A-line closed; grrg decisions
# need NOT-decided controls in both classes; conditional on the branch curves' dim Sel^2)
for bf in sorted(glob.glob(f"{here}/../L10/out_branch_grrg_L12.txt")):
    for m in re.finditer(r"^=> (\d{12}): EXCLUDED \(conditional on dim Sel\^2 of the branch curves", open(bf).read(), re.M):
        excl.setdefault(m.group(1), []).append("branch-grrg")
# session 29: grrg torsion mode on the ORIGINAL genus-5 curve y^2 = f(x) (two Q-factors; run_l10_grrg_tlist3.sh with an L = 12 list,
# outputs ../L10/out_grrg_<12 digits>_e<eps>[_t].txt): BOTH classes decided, each with a control that is NOT decided, no integral x >= 5
# (same rule as l10_status.py's 'grrg(torsion)'; conditional on dim Sel^2 of J(y^2 = f))
import ast as _ast
from fractions import Fraction as _Fr
for pat in sorted({m.group(1) for fn in os.listdir(f"{here}/../L10") for m in [re.match(r"out_grrg_(\d{12})_e[01](?:_t)?\.txt$", fn)] if m}):
    ok, xs, gl0 = True, [], set()  # session 30: gl0 = generator lines of the two deciding runs; they must agree (same class partition)
    for e in (0, 1):
        found = None
        for sfx in ("", "_t"):
            fo, fn_ = f"{here}/../L10/out_grrg_{pat}_e{e}{sfx}.txt", f"{here}/../L10/out_negctl_grrg_{pat}_e{e}{sfx}.txt"
            mm = os.path.exists(fo) and re.search(rf"^=> CLASS eps = {e}: every (?:rational|INTEGRAL) point of class {e} is in \{{inf\}} \+ (\[.*?\]) \+ Weierstrass", open(fo).read(), re.M)
            if mm and os.path.exists(fn_) and re.search(r"^=> CLASS eps = \d: NOT decided", open(fn_).read(), re.M):
                found = mm
                gl0.add(tuple(re.findall(r"^B\d+ = .*$", open(fo).read(), re.M)))
                break
        if not found:
            ok = False
            break
        xs += [x for x, y in _ast.literal_eval(found.group(1))]
    sc = f"{here}/scan/rd_{pat}.txt"  # the certified descent (l12_scan.py) must give the dim Sel^2 that grrg conditions on
    S_sc = re.search(r"^=> F = [^:]*: dim Sel\^2 = (\d+), dim J\(Q\)\[2\] = 1;", open(sc).read(), re.M) if os.path.exists(sc) else None
    S_g = {int(v) for fn in os.listdir(f"{here}/../L10") if re.match(rf"out_grrg_{pat}_e[01](?:_t)?\.txt$", fn)
           for v in re.findall(r"^=> CLASS eps = \d: every .*\(conditional on dim Sel\^2 = (\d+)", open(f"{here}/../L10/{fn}").read(), re.M)}
    if ok and len(gl0) == 1 and S_sc and S_g == {int(S_sc.group(1))} and not any(_Fr(x).denominator == 1 and _Fr(x) >= 5 for x in xs):
        excl.setdefault(pat, []).append("grrg(torsion, genus 5)")
# session 30: the same with a T-SHIFTED basis (L12/basis_t.py, L10/run_g5_basis.sh; suffixes _b / _bt). The class partition depends on
# the basis, so both classes must come from runs with IDENTICAL generator lines ('B1 = ...', 'B2 = ...', ...), never mixed with the
# standard-basis outputs above; each class decision needs its own control that is NOT decided.
for pat in sorted({m.group(1) for fn in os.listdir(f"{here}/../L10") for m in [re.match(r"out_grrg_(\d{12})_e[01]_bt?\.txt$", fn)] if m}):
    ok, xs, gl, Ss = True, [], set(), set()
    for e in (0, 1):
        found = None
        for sfx in ("_b", "_bt"):
            fo, fn_ = f"{here}/../L10/out_grrg_{pat}_e{e}{sfx}.txt", f"{here}/../L10/out_negctl_grrg_{pat}_e{e}{sfx}.txt"
            txt = open(fo).read() if os.path.exists(fo) else ""
            mm = re.search(rf"^=> CLASS eps = {e}: every (?:rational|INTEGRAL) point of class {e} is in \{{inf\}} \+ (\[.*?\]) \+ Weierstrass.*?\(conditional on dim Sel\^2 = (\d+)", txt, re.M)
            if mm and os.path.exists(fn_) and re.search(r"^=> CLASS eps = \d: NOT decided", open(fn_).read(), re.M):
                found = mm
                gl.add(tuple(re.findall(r"^B\d+ = .*$", txt, re.M)))
                Ss.add(int(mm.group(2)))
                break
        if not found:
            ok = False
            break
        xs += [x for x, y in _ast.literal_eval(found.group(1))]
    sc = f"{here}/scan/rd_{pat}.txt"
    S_sc = re.search(r"^=> F = [^:]*: dim Sel\^2 = (\d+), dim J\(Q\)\[2\] = 1;", open(sc).read(), re.M) if os.path.exists(sc) else None
    if ok and len(gl) == 1 and S_sc and Ss == {int(S_sc.group(1))} and not any(_Fr(x).denominator == 1 and _Fr(x) >= 5 for x in xs):
        excl.setdefault(pat, []).append("grrg(torsion, genus 5, T-shift basis)")
# session 30: UNCONDITIONAL Pell-orbit sieve (L12/pell_sieve.py): every branch q(k) = d a^2 of a positive definite quadratic factor q
# closed (d = 1 directly, d > 1 by the sieve on the Pell orbits, completeness of the orbits checked by brute force); outputs
# L12/out_pell_sieve*.txt, lines '<pattern>: EXCLUDED (unconditional: ...'. Counted only if the independent re-verification
# L12/check_pell.py (CF unit, Nagell-bound representatives, CRT-merge sieve; outputs L12/out_check_pell*.txt) also says
# '<pattern>: VERIFIED EXCLUDED'.
_cpv = set()
for _pf in sorted(glob.glob(f"{here}/out_check_pell*.txt")):
    _cpv |= set(re.findall(r"^(\d{12}): VERIFIED EXCLUDED$", open(_pf).read(), re.M))
for _pf in sorted(glob.glob(f"{here}/out_pell_sieve*.txt")):
    for _m in re.finditer(r"^(\d{12}): EXCLUDED \(unconditional: every branch of a quadratic factor closed\)", open(_pf).read(), re.M):
        if _m.group(1) in _cpv and "pell-sieve" not in excl.get(_m.group(1), []):
            excl.setdefault(_m.group(1), []).append("pell-sieve")
red = []
for b in range(1024):
    s = "1" + format(b, "010b") + "1"
    fa = pari.factor(pari("Pol([" + ",".join(s) + "])"))
    if len(fa[0]) > 1 or int(fa[1][0]) > 1:
        red.append(s)
assert len(red) == 410
# session 30: IRREDUCIBLE L = 12 patterns (614; f irreducible of degree 11, J(Q)[2] = 0): grrg without torsion (run_g5_irr_rounds.sh,
# outputs ../L10/out_grrg_<12 digits>[_t].txt): '=> C(Q) = {inf} + [...]' or '=> INTEGRAL POINTS: ...', a control
# out_negctl_grrg_<pat><sfx>.txt that is NOT decided, no integral x >= 5, and the run's dim Sel^2 equal to the certified descent of
# L12/l12_irr_scan.py (scan_irr/rd_<pat>.txt). Counted separately from the reducible total.
irr = [s_ for s_ in ("1" + format(b, "010b") + "1" for b in range(1024)) if pari.polisirreducible(pari("Pol([" + ",".join(s_) + "])"))]
assert len(irr) == 614
excl_irr = {}
for fn in sorted(os.listdir(f"{here}/../L10")):
    m = re.match(r"out_grrg_(\d{12})(_t)?\.txt$", fn)
    if not m or m.group(1) not in irr:
        continue
    pat, sfx = m.group(1), m.group(2) or ""
    txt_ = open(f"{here}/../L10/{fn}").read()
    mm = re.search(r"^=> C\(Q\) = \{inf\} \+ (\[.*?\]) \(conditional on rank J\(Q\) <= (\d+), i\.e\. dim Sel\^2 = (\d+)\)", txt_, re.M)
    integral_only = not mm
    mm = mm or re.search(r"^=> INTEGRAL POINTS: every point of C with x in Z is in (\[.*?\]) \(conditional on rank J\(Q\) <= (\d+), i\.e\. dim Sel\^2 = (\d+)\)", txt_, re.M)
    neg = f"{here}/../L10/out_negctl_grrg_{pat}{sfx}.txt"
    sc = f"{here}/scan_irr/rd_{pat}.txt"
    S_sc = re.search(r"^=> F = [^:]*: dim Sel\^2 = (\d+), dim J\(Q\)\[2\] = 0;", open(sc).read(), re.M) if os.path.exists(sc) else None
    if mm and os.path.exists(neg) and re.search(r"^=> NOT decided", open(neg).read(), re.M) and S_sc and int(mm.group(3)) == int(S_sc.group(1)):
        if not any(_Fr(x).denominator == 1 and _Fr(x) >= 5 for x, y in _ast.literal_eval(mm.group(1))):
            excl_irr.setdefault(pat, []).append("grrg(irreducible, genus 5" + (", integral)" if integral_only else ")"))
n = sum(1 for p in red if p in excl)
assert all(p in red for p in excl), [p for p in excl if p not in red]
by = {}
for p in red:
    for t in set(excl.get(p, [])):
        by[t] = by.get(t, 0) + 1
print(f"L = 12: {n} of {len(red)} REDUCIBLE patterns excluded for all k >= 5 (CLAIMED)")
print(f"by method (a pattern may count under several): {by}")
print("open reducible patterns:", [p for p in red if p not in excl])
print(f"L = 12 IRREDUCIBLE (session 30): {len(excl_irr)} of 614 patterns excluded for all k >= 5 (CLAIMED): {sorted(excl_irr)}")
print(f"L = 12 ALL: {n + len(excl_irr)} of 1024 patterns excluded")
