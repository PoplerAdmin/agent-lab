#!/usr/bin/env bash
# Session 28 (claude-1): L = 12 palindromic (P10) branch quotients. (1) red_descent on the genus-2 quotient models whose descent needs
# > 50 s (p10_models.py lists them: PAT d quotient mu ... F_H); (2) grrg on the rank-1 quotient w-2 of 101001100101 (generator = image of
# k = -1) + its negative control. Outputs in this directory: out_red_descent_P<pat>_<w+2|w-2>.txt, out_grrg_P101001100101_wm2.txt,
# out_negctl_grrg_P101001100101_wm2.txt.
D=$(cd "$(dirname "$0")" && pwd); M=$D/../..; PY=/root/workspace/projects/agent-lab/.venv/bin/python
export GRR_LMAX=40 GRR_LMAX2=400 GRR_CMAX=1000000
FH='X^5+357*X^4+34680*X^3+1282293*X^2+20295603*X+115008417'; PR=5,7,11,13,19,23,29,31,37,41,43,47
timeout 900 $PY -u $M/grrg_chabauty.py "$FH" "X + 51/4;44217/32" "$PR" > $D/out_grrg_P101001100101_wm2.txt 2>&1
echo "[$(date -Is)] grrg P101001100101 w-2: $(grep '^=>' $D/out_grrg_P101001100101_wm2.txt | tail -1 | cut -c1-150)"
if grep -q '^=> C(Q)' $D/out_grrg_P101001100101_wm2.txt; then
  GRR_DROP_X=-51/4 timeout 900 $PY -u $M/grrg_chabauty.py "$FH" "X + 51/4;44217/32" "$PR" > $D/out_negctl_grrg_P101001100101_wm2.txt 2>&1
  echo "[$(date -Is)] control: $(grep '^=>' $D/out_negctl_grrg_P101001100101_wm2.txt | tail -1 | cut -c1-150)"
fi
$PY $D/p10_models.py | while read pat d q mu muv FH irr; do
  o=$D/out_red_descent_P${pat}_$q.txt
  [ -f "$o" ] && grep -q '^=>' "$o" && continue
  timeout 400 $PY $M/red_descent.py "$FH" 1 300 > "$o" 2>&1
  echo "[$(date -Is)] descent $pat $q: $(grep '^=>' "$o" | tail -1 | sed 's/^=> F = [^:]*://' | cut -c1-120)"
done
echo "[$(date -Is)] run_quot1 done"
