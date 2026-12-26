#!/usr/bin/env bash
# Session 26 (claude-1): one grrg_chabauty.py run (rank r = number of '|'-separated classes).
# Usage: run_l10_grrg.sh TAG PAT 'u1;v1|u2;v2|...' PRIMES SECONDS [DROPX]  -> out_grrg_<TAG>.txt
#   DROPX set => negative control (GRR_DROP_X=DROPX), output out_negctl_grrg_<TAG>.txt; it must NOT decide.
# Env passed through: GRR_LMAX (default 40), GRR_LMAX2 (default 400), GRR_CMAX (default 1000000), GRR_MAXCAND.
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
tag=$1; pat=$2; B=$3; primes=$4; secs=$5; dropx=$6
F=$($PY -c "s='$pat'; n=len(s)-1; print(' + '.join((f'X^{n-i}' if n-i > 1 else ('X' if n-i == 1 else '1')) for i,c in enumerate(s) if c=='1'))")
export GRR_LMAX=${GRR_LMAX:-40} GRR_LMAX2=${GRR_LMAX2:-400} GRR_CMAX=${GRR_CMAX:-1000000}
if [ -n "$dropx" ]; then
  o="$D/out_negctl_grrg_$tag.txt"
  GRR_DROP_X=$dropx timeout "$secs" $PY -u "$D/../grrg_chabauty.py" "$F" "$B" "$primes" > "$o" 2>&1
else
  o="$D/out_grrg_$tag.txt"
  timeout "$secs" $PY -u "$D/../grrg_chabauty.py" "$F" "$B" "$primes" > "$o" 2>&1
fi
echo "[$(date -Is)] grrg $tag $pat F = $F dropx=$dropx rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-150)"
