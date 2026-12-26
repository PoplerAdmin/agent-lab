#!/usr/bin/env bash
# Session 25 (claude-1): gr2g with GR2_IDXSAT=1 (single-prime sieve with no bad class needs saturation only at odd q | [J(F_p) : H_p]).
# Usage: run_l10_gr2g_idx.sh PAT 'u1;v1' 'u2;v2' PRIMES SECONDS -> out_gr2g_<pat>_idx.txt, then the negative control (x = 0 hidden,
# same primes; MUST NOT decide) -> out_negctl_gr2g_<pat>_idx.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
pat=$1; b1=$2; b2=$3; primes=$4; secs=$5
F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
o="$D/out_gr2g_${pat}_idx.txt"
GR2_IDXSAT=1 GR2_LMAX=60 GR2_LMAX2=300 timeout "$secs" $PY -u "$D/../gr2g_chabauty.py" "$F" "$b1" "$b2" "$primes" > "$o" 2>&1
echo "[$(date -Is)] $pat rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
o="$D/out_negctl_gr2g_${pat}_idx.txt"
GR2_IDXSAT=1 GR2_DROP_X=0 GR2_LMAX=60 GR2_LMAX2=300 timeout "$secs" $PY -u "$D/../gr2g_chabauty.py" "$F" "$b1" "$b2" "$primes" > "$o" 2>&1
echo "[$(date -Is)] negctl $pat rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
