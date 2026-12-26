#!/usr/bin/env bash
# Session 25 (claude-1): one gr2g run with a long timeout, for rank-2 patterns whose session-24 run proved rank J(Q) = 2 but was
# killed by the 1500 s per-pattern timeout during Chabauty. The previous output is kept as out_gr2g_<pat>_to1500.txt.
# Usage: run_l10_gr2g_one.sh PAT 'B2u;B2v' SECONDS [PRIMES]  -> out_gr2g_<pat>.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
pat=$1; B2=$2; secs=$3; primes=${4:-3,5,7,11,13,17,19,23}
F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
o="$D/out_gr2g_$pat.txt"
[ -f "$o" ] && ! grep -q '^=> C(Q)' "$o" && mv "$o" "$D/out_gr2g_${pat}_to1500.txt"
GR2_LMAX=${GR2_LMAX:-60} GR2_LMAX2=${GR2_LMAX2:-300} timeout "$secs" $PY -u "$D/../gr2g_chabauty.py" "$F" "X;1" "$B2" "$primes" > "$o" 2>&1
echo "[$(date -Is)] $pat (B2 = $B2) rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
