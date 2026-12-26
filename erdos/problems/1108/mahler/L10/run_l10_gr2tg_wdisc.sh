#!/usr/bin/env bash
# Session 25 (claude-1): gr2tg with GR2T_WDISC=1 (non-rational Weierstrass-disc targets) and GR2T_IDXSAT=1, one class.
# Usage: run_l10_gr2tg_wdisc.sh PAT 'u2;v2' EPS DROPX SECONDS [PRIMES] -> out_gr2tg_<pat>_e<eps>_wdisc.txt; if decided, the negative
# control (known points with x = DROPX hidden, deciding prime only; MUST NOT decide; choose DROPX in class EPS, e.g. 0 for eps 0
# when B1 = [(0,1) - inf], -1 for eps 1 since T = [(-1,0) - inf]) -> out_negctl_gr2tg_<pat>_e<eps>_wdisc.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
pat=$1; b2=$2; eps=$3; dropx=$4; secs=$5; primes=${6:-13,11,7,5,3,17,19,23}
F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
o="$D/out_gr2tg_${pat}_e${eps}_wdisc.txt"
GR2T_WDISC=1 GR2T_IDXSAT=1 GR2T_EPS=$eps GR2_LMAX=60 GR2_LMAX2=300 timeout "$secs" $PY -u "$D/../gr2tg_chabauty.py" "$F" 'X;1' "$b2" "$primes" > "$o" 2>&1
echo "[$(date -Is)] $pat eps $eps rc=$?: $(grep '^=>' "$o" | tail -1 | cut -c1-120)"
if grep -q "^=> CLASS eps = $eps: every" "$o"; then
  p=$(grep -o '^Chabauty at p = [0-9]*' "$o" | tail -1 | awk '{print $5}')
  c="$D/out_negctl_gr2tg_${pat}_e${eps}_wdisc.txt"
  GR2T_WDISC=1 GR2T_IDXSAT=1 GR2T_EPS=$eps GR2_DROP_X=$dropx GR2_LMAX=60 GR2_LMAX2=300 timeout 900 $PY -u "$D/../gr2tg_chabauty.py" "$F" 'X;1' "$b2" "$p" > "$c" 2>&1
  echo "[$(date -Is)] negctl $pat eps $eps (p = $p, x = $dropx hidden) rc=$?: $(grep '^=>' "$c" | tail -1 | cut -c1-120)"
fi
