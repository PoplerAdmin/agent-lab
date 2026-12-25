#!/usr/bin/env bash
# Session 23 negative controls for the L = 10 gr1g / gr1tg / gr2g decisions: for every out_gr1g_<pat>.txt / out_gr1tg_<pat>.txt with a
# '=> C(Q)' line, rerun at the deciding prime only (the last 'trying p = N' line) with the known points x = 0 hidden
# (GR1G_DROP_X / GR1T_DROP_X = 0). Every control MUST print '=> NOT decided'. -> out_negctl_<script>_<pat>.txt, summary on stdout.
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
for f in "$D"/out_gr1g_1*.txt "$D"/out_gr1tg_1*.txt; do
  [ -e "$f" ] || continue
  grep -q '^=> C(Q)' "$f" || continue
  b=$(basename "$f" .txt); kind=${b#out_}; kind=${kind%%_*}; pat=${b##*_}
  p=$(grep -o '^trying p = [0-9]*' "$f" | tail -1 | awk '{print $4}')
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
  o="$D/out_negctl_${kind}_$pat.txt"
  if [ "$kind" = gr1g ]; then
    GR1G_DROP_X=0 GR1G_LMAX=70 timeout 900 $PY -u "$D/../gr1g_chabauty.py" "$F" "$p" > "$o" 2>&1
  else
    GR1T_DROP_X=0 GR1G_LMAX=70 timeout 900 $PY -u "$D/../gr1tg_chabauty.py" "$F" "$p" > "$o" 2>&1
  fi
  echo "[$(date -Is)] negctl $kind $pat (p = $p): $(grep '^=>' "$o" | tail -1 | cut -c1-60)"
done
# gr2g (rank 2): rerun at the deciding prime (last 'sieve for p = N' line) with the same B1, B2 and GR2_DROP_X=0
for f in "$D"/out_gr2g_1*.txt; do
  [ -e "$f" ] || continue
  grep -q '^=> C(Q)' "$f" || continue
  pat=$(basename "$f" .txt); pat=${pat##*_}
  p=$(grep -o '^sieve for p = [0-9]*' "$f" | tail -1 | awk '{print $5}')
  B1=$(grep '^B1 = ' "$f" | head -1 | sed -E 's/^B1 = \((.*), (.*)\)$/\1;\2/')
  B2=$(grep '^B2 = ' "$f" | head -1 | sed -E 's/^B2 = \((.*), (.*)\)$/\1;\2/')
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
  o="$D/out_negctl_gr2g_$pat.txt"
  GR2_DROP_X=0 GR2_LMAX=60 GR2_LMAX2=300 timeout 1500 $PY -u "$D/../gr2g_chabauty.py" "$F" "$B1" "$B2" "$p" > "$o" 2>&1
  echo "[$(date -Is)] negctl gr2g $pat (p = $p, B1 = $B1, B2 = $B2): $(grep '^=>' "$o" | tail -1 | cut -c1-60)"
done
