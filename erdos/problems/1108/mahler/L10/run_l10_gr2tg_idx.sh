#!/usr/bin/env bash
# Session 25 (claude-1): gr2tg with GR2T_IDXSAT=1 (single-prime sieve with no bad class needs saturation only at odd q | [J(F_p) : H_p]).
# Usage: run_l10_gr2tg_idx.sh PAT 'u2;v2' PRIMES SECONDS -> out_gr2tg_<pat>_e<eps>_idx.txt for eps = 0, 1, then the negative
# control (class 0, x = 0 hidden, same primes; MUST NOT decide) -> out_negctl_gr2tg_<pat>_e0_idx.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
pat=$1; b2=$2; primes=$3; secs=$4
F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
for eps in 0 1; do
  o="$D/out_gr2tg_${pat}_e${eps}_idx.txt"
  GR2T_IDXSAT=1 GR2T_EPS=$eps GR2_LMAX=60 GR2_LMAX2=300 timeout "$secs" $PY -u "$D/../gr2tg_chabauty.py" "$F" 'X;1' "$b2" "$primes" > "$o" 2>&1
  echo "[$(date -Is)] $pat eps $eps rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
done
o="$D/out_negctl_gr2tg_${pat}_e0_idx.txt"
GR2T_IDXSAT=1 GR2T_EPS=0 GR2_DROP_X=0 GR2_LMAX=60 GR2_LMAX2=300 timeout "$secs" $PY -u "$D/../gr2tg_chabauty.py" "$F" 'X;1' "$b2" "$primes" > "$o" 2>&1
echo "[$(date -Is)] negctl $pat eps 0 rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
