#!/usr/bin/env bash
# Session 25 (claude-1): gr2g with GR2_WDISC=1 (Weierstrass-disc targets) and GR2_IDXSAT=1 (index-only saturation for a
# single-prime sieve). Usage: run_l10_gr2g_wdisc.sh PAT 'u2;v2' SECONDS [PRIMES] -> out_gr2g_<pat>_wdisc.txt; if it decides, the
# negative control (x = 0 hidden, deciding prime only, same env; MUST NOT decide) -> out_negctl_gr2g_<pat>_wdisc.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
pat=$1; b2=$2; secs=$3; primes=${4:-3,5,7,11,13,17,19,23}
F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
o="$D/out_gr2g_${pat}_wdisc.txt"
GR2_WDISC=1 GR2_IDXSAT=1 GR2_LMAX=${GR2_LMAX:-60} GR2_LMAX2=${GR2_LMAX2:-300} timeout "$secs" $PY -u "$D/../gr2g_chabauty.py" "$F" 'X;1' "$b2" "$primes" > "$o" 2>&1
echo "[$(date -Is)] $pat rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
if grep -q '^=> C(Q)' "$o"; then
  p=$(grep -o '^Chabauty at p = [0-9]*' "$o" | tail -1 | awk '{print $5}')
  c="$D/out_negctl_gr2g_${pat}_wdisc.txt"
  GR2_WDISC=1 GR2_IDXSAT=1 GR2_DROP_X=0 GR2_LMAX=${GR2_LMAX:-60} GR2_LMAX2=${GR2_LMAX2:-300} timeout 800 $PY -u "$D/../gr2g_chabauty.py" "$F" 'X;1' "$b2" "$p" > "$c" 2>&1
  echo "[$(date -Is)] negctl $pat (p = $p) rc=$?: $(grep '^=>' "$c" | tail -1 | cut -c1-120)"
fi
