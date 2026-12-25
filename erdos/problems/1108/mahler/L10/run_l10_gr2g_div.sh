#!/usr/bin/env bash
# Session 23: L = 10 IRREDUCIBLE patterns with 1 <= rank J(Q) <= 2 (dim Sel^2 = 2) and a degree-2 divisor from divsearch2.py
# (L10/out_divsearch2_B40.txt). For each candidate B2 = (u, v) in turn, gr2g first checks independence of B1 = [(0,1) - inf] and
# B2 in J(Q)/2J(Q) (which then proves rank J(Q) = 2) and aborts quickly if they are dependent; the first independent B2 gets the full
# rank-2 Chabauty + sieve run. Usage: run_l10_gr2g_div.sh PART NPARTS -> out_gr2g_<pattern>.txt (+ out_gr2g_<pattern>_dep<i>.txt)
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
part=$1; np=$2; i=0
for pat in $(cat "$D/gr2d_patterns.txt"); do  # frozen copy of the irreducible 1 <= rank <= 2 patterns (out_l10_status.txt, 21:58)
  line=$(grep "^$pat: " "$D/out_divsearch2_B40.txt"); [ -n "$line" ] || continue
  i=$((i+1)); [ $(( (i - 1) % np )) -eq "$part" ] || continue
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
  j=0
  while read -r B2; do
    [ -n "$B2" ] || continue
    j=$((j+1)); o="$D/out_gr2g_$pat.txt"
    GR2_LMAX=60 GR2_LMAX2=300 timeout 1500 $PY -u "$D/../gr2g_chabauty.py" "$F" "X;1" "$B2" 3,5,7,11,13,17,19,23 > "$o" 2>&1
    if grep -q "not independent" "$o"; then mv "$o" "$D/out_gr2g_${pat}_dep$j.txt"; continue; fi
    echo "[$(date -Is)] $pat (B2 = $B2): $(grep '^=>' "$o" | tail -1 | cut -c1-120)"; break
  done < <($PY -c "
import ast, sys
line = '''$line'''
for u, v in ast.literal_eval(line.split(': ', 2)[2]): print(f'{u};{v}')")
done
