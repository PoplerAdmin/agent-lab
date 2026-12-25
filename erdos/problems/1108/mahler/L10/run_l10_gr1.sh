#!/usr/bin/env bash
# gr1 (irreducible, dim Sel^2 = 1) / gr1t (two Q-factors, dim Sel^2 = 2, J[2] = Z/2) on the L = 10 patterns with rank <= 1 from
# out_l10_scan.txt (genus 4; gr1's log cases and the ord <= 40000 sieve cap are limiting, see NOTES 'Next ideas').
# Usage: run_l10_gr1.sh PART NPARTS   (per-pattern cap 300 s) -> out_gr1_<pattern>.txt / out_gr1t_<pattern>.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
part=$1; np=$2; i=0
grep -E "1 <= rank J\(Q\) <= 1|0 <= rank J\(Q\) <= 1" "$D/out_l10_scan.txt" | while read -r _ pat rest; do
  pat=${pat%:}
  i=$((i+1)); [ $(( (i - 1) % np )) -eq "$part" ] || continue
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
  case "$rest" in
    *"factor degrees [9]"*) timeout 300 $PY "$D/../gr1_chabauty.py" "$F" > "$D/out_gr1_$pat.txt" 2>&1; o="$D/out_gr1_$pat.txt" ;;
    *"dim J[2] = 1"*) timeout 300 $PY "$D/../gr1t_chabauty.py" "$F" > "$D/out_gr1t_$pat.txt" 2>&1; o="$D/out_gr1t_$pat.txt" ;;
    *) echo "$pat: skipped (more than two factors)"; continue ;;
  esac
  echo "[$(date -Is)] $pat: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
done
