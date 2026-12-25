#!/usr/bin/env bash
# Session 23: gr1g_chabauty.py (gr1 + general trace log, any kernel shape) on the 19 IRREDUCIBLE L = 10 patterns with
# rank J(Q) <= 1 (out_l10_scan.txt, genus 4). Usage: run_l10_gr1g.sh PART NPARTS [LMAX] -> out_gr1g_<pattern>.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
part=$1; np=$2; lmax=${3:-70}; i=0
grep -E "<= rank J\(Q\) <= 1;" "$D/out_l10_scan.txt" | grep "factor degrees \[9\]" | while read -r _ pat rest; do
  pat=${pat%:}
  i=$((i+1)); [ $(( (i - 1) % np )) -eq "$part" ] || continue
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
  GR1G_LMAX=$lmax timeout 900 $PY -u "$D/../gr1g_chabauty.py" "$F" 3,5,7,11,13,17 > "$D/out_gr1g_$pat.txt" 2>&1
  echo "[$(date -Is)] $pat rc=$?: $(grep '^=>' "$D/out_gr1g_$pat.txt" | tail -1 | cut -c1-120)"
done
