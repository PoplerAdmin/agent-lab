#!/usr/bin/env bash
# Session 25 (claude-1): gr2t2g_chabauty.py (rank 2, three Q-factors, J(Q)[2] = (Z/2)^2, dim Sel^2 = 4) on the [1, 4, 4] L = 10
# patterns. A pattern is decided only if ALL FOUR classes eps = 0..3 print '=> CLASS eps = e: every rational point ...'.
# Usage: run_l10_gr2t2g.sh PAT 'B2u;B2v' SECONDS_PER_CLASS EPS...  -> out_gr2t2g_<pat>_e<eps>.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
pat=$1; B2=$2; secs=$3; shift 3
F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
for eps in "$@"; do
  o="$D/out_gr2t2g_${pat}_e$eps.txt"
  GR2T_EPS=$eps GR2_LMAX=60 GR2_LMAX2=300 timeout "$secs" $PY -u "$D/../gr2t2g_chabauty.py" "$F" 'X;1' "$B2" 13,11,7,5,3,17,19,23 > "$o" 2>&1
  echo "[$(date -Is)] $pat eps $eps rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
done
