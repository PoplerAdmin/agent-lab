#!/usr/bin/env bash
# Session 23: gr2g_chabauty.py (gr2 + trace log) on the IRREDUCIBLE L = 10 patterns with rank exactly 2 (scan: '2 <= rank J(Q) <= 2').
# B1 = [(0,1) - inf], B2 = [(x1, y1) - inf] for the scan's other rational point x1 (y1 = sqrt f(x1) > 0); gr2 itself checks that
# B1, B2 are independent in J(Q)/2J(Q). Usage: run_l10_gr2g.sh PART NPARTS -> out_gr2g_<pattern>.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
part=$1; np=$2; i=0
grep -E "2 <= rank J\(Q\) <= 2;" "$D/out_l10_scan.txt" | grep "factor degrees \[9\]" | while read -r _ pat rest; do
  pat=${pat%:}
  i=$((i+1)); [ $(( (i - 1) % np )) -eq "$part" ] || continue
  read -r F B2 < <($PY -c "
import re
from math import isqrt
s='$pat'; n=len(s)-1
F='+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1')
xs=[int(x) for x in re.findall(r\"'(-?\d+)'\", re.search(r'rational x \(height <= 300\): (\[[^\]]*\])', '''$rest''').group(1)) if x != '0']
x1=xs[0]; fx=sum(int(c)*x1**(n-i) for i,c in enumerate(s)); y1=isqrt(fx); assert y1*y1==fx
print(F, f'X-({x1});{y1}')")
  GR2_LMAX=60 GR2_LMAX2=300 timeout 1500 $PY -u "$D/../gr2g_chabauty.py" "$F" "X;1" "$B2" 3,5,7,11,13,17,19,23 > "$D/out_gr2g_$pat.txt" 2>&1
  echo "[$(date -Is)] $pat (B2 = $B2) rc=$?: $(grep '^=>' "$D/out_gr2g_$pat.txt" | tail -1 | cut -c1-120)"
done
