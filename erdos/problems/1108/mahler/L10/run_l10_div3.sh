#!/usr/bin/env bash
# Session 25 (claude-1): rank-2 Chabauty with a DEGREE-3 second generator from divsearch3.py (L10/out_divsearch3_B25.txt).
# Irreducible F -> gr2g_chabauty.py; F = (X + 1) * g (two Q-factors, J(Q)[2] = Z/2) -> gr2tg_chabauty.py for eps = 0 and 1.
# The candidates are tried in turn; one that is dependent on B1 (and T) in J(Q)/2J(Q) aborts quickly and is kept as
# out_<script>_<pat>_d3dep<j>.txt. The first independent candidate gets the full run (proves rank J(Q) = 2 given the scan's Sel^2).
# Usage: run_l10_div3.sh PAT SECONDS_PER_RUN [CANDIDATE_FILE]  -> out_gr2g_<pat>.txt or out_gr2tg_<pat>_e<0|1>.txt
# (CANDIDATE_FILE default out_divsearch3_B25.txt; out_divsearch4_B6.txt holds degree-4 candidates, same line format)
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
pat=$1; secs=${2:-1600}; cfile=${3:-out_divsearch3_B25.txt}
F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
red=$($PY -c "
import cypari2; pari = cypari2.Pari(); print(int(pari.matsize(pari.factor(pari('$F')))[0]))")
line=$(grep "^$pat: " "$D/$cfile")
j=0
while read -r B2; do
  [ -n "$B2" ] || continue
  j=$((j+1))
  if [ "$red" = 1 ]; then
    o="$D/out_gr2g_$pat.txt"
    GR2_LMAX=60 GR2_LMAX2=300 timeout "$secs" $PY -u "$D/../gr2g_chabauty.py" "$F" "X;1" "$B2" 3,5,7,11,13,17,19,23 > "$o" 2>&1
    if grep -q "not independent" "$o"; then mv "$o" "$D/out_gr2g_${pat}_d3dep$j.txt"; continue; fi
    echo "[$(date -Is)] gr2g $pat (B2 = $B2): $(grep '^=>' "$o" | tail -1 | cut -c1-120)"; break
  else
    dep=0
    for eps in 0 1; do
      o="$D/out_gr2tg_${pat}_e$eps.txt"
      GR2T_EPS=$eps GR2_LMAX=60 GR2_LMAX2=300 timeout "$secs" $PY -u "$D/../gr2tg_chabauty.py" "$F" "X;1" "$B2" 13,11,7,5,3,17,19,23 > "$o" 2>&1
      if grep -q "not independent" "$o"; then mv "$o" "$D/out_gr2tg_${pat}_d3dep$j.txt"; dep=1; break; fi
      echo "[$(date -Is)] gr2tg $pat eps $eps (B2 = $B2): $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
    done
    [ $dep = 1 ] && continue
    break
  fi
done < <($PY -c "
import ast
line = '''$line'''
for u, v in ast.literal_eval(line.split(': ', 2)[2]): print(f'{u};{v}')")
