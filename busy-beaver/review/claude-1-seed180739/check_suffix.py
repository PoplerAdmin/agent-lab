#!/usr/bin/env python3
"""claude-1: check two premises of the birth lemma (seed 180739 NOTES) by simulation, using check_turnmap's simulator.
 (i) after every non-110 return, S' = 1^i + (a suffix of S) for some i >= 0 (suffix taken with the zero tail);
 (ii) in a 110 return, S' contains an occurrence of 0001 not lying wholly in its S part iff S starts with 001.
Usage: python3 check_suffix.py MAXLEN   (it also re-runs check_turnmap with size 0, which prints the blank-orbit lines)"""
import sys, itertools
sys.argv = [sys.argv[0], '0', '0'] + sys.argv[1:]
MAX = int(sys.argv[3]) if len(sys.argv) > 3 else 12
import importlib.util, os
spec = importlib.util.spec_from_file_location('ct', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_turnmap.py'))
ct = importlib.util.module_from_spec(spec); spec.loader.exec_module(ct)
words = [()] + [tuple(w) for k in range(1, MAX + 1) for w in itertools.product((0, 1), repeat=k) if w[-1] == 1]
def is_110(L):
    a = 0
    while ct.get(L, 2 * a) == 1 and ct.get(L, 2 * a + 1) == 0: a += 1
    return (ct.get(L, 2 * a), ct.get(L, 2 * a + 1), ct.get(L, 2 * a + 2)) == (1, 1, 0), a
n1 = bad1 = n2 = bad2 = 0
for L in words:
    for S in words:
        if len(L) + len(S) > MAX: continue
        r = ct.simulate(L, S)
        if r[0] != 'SEC': continue
        Sn = list(r[4]); f, a = is_110(L)
        if not f:
            n1 += 1; ok = False
            for i in range(len(Sn) + 1):
                if all(b == 1 for b in Sn[:i]):
                    rest = Sn[i:]
                    for k in range(len(S) + 1):
                        if ct.strip(S[k:]) == ct.strip(rest): ok = True; break
                if ok: break
            bad1 += not ok
        else:
            n2 += 1; pre = 1 + 2 * (a + 1)          # S' = 1 (10)^(a+1) S
            assert Sn[:pre] == [1] + [1, 0] * (a + 1) or ct.strip(Sn) == ct.strip([1] + [1, 0] * (a + 1) + list(S))
            full = ''.join(map(str, Sn)) + '0000'
            new = any(full[p:p + 4] == '0001' for p in range(0, pre))   # occurrence starting before the S part
            bad2 += new != (''.join(map(str, S)) + '000').startswith('001')
print(f"(i) non-110 returns: {n1} checked, {bad1} violations; (ii) 110 returns: {n2} checked, {bad2} violations (|L|+|S| <= {MAX})")
