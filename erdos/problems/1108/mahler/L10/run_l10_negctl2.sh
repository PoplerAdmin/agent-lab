#!/usr/bin/env bash
# Session 25 (claude-1): negative controls for every decided L = 10 Chabauty output, split into parts; replaces run_l10_negctl.sh.
# Changes vs run_l10_negctl.sh:
#   - PART NPARTS arguments (round robin over the work list), so the ~42 controls fit into several 1-hour jobs;
#   - a control whose output already has a '=>' line is skipped (rerun-safe; parts are assigned before skipping, so they stay stable);
#   - gr2g controls use the DECIDING prime (last 'Chabauty at p = N' line); the old script used the last 'sieve for p' line;
#   - gr2tg: class eps = 0 with x = 0 hidden (B1 = [(0,1) - inf] lies in class 0, so the run must not decide class 0).
# Every control hides the known points with x = 0 and reruns at the deciding prime only. EVERY control MUST end '=> NOT decided'
# (or with no '=> C(Q)' / '=> CLASS' line). Outputs: out_negctl_<kind>_<pat>.txt (gr2tg: out_negctl_gr2tg_<pat>_e0.txt).
# Usage: run_l10_negctl2.sh PART NPARTS
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
part=${1:-0}; np=${2:-1}; i=0
poly() { $PY -c "s='$1'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))"; }
done_already() { [ -e "$1" ] && grep -q '^=>' "$1"; }
for f in "$D"/out_gr1g_1*.txt "$D"/out_gr1tg_1*.txt "$D"/out_gr2g_1*.txt "$D"/out_gr2tg_1*_e0.txt; do
  [ -e "$f" ] || continue
  b=$(basename "$f" .txt); kind=${b#out_}; kind=${kind%%_*}
  [[ "$b" == *regress* ]] && continue
  case "$kind" in
    gr2tg) pat=${b#out_gr2tg_}; pat=${pat%_e0}
           grep -q '^=> CLASS eps = 0' "$f" || continue
           grep -q '^=> CLASS eps = 1' "$D/out_gr2tg_${pat}_e1.txt" 2>/dev/null || continue
           o="$D/out_negctl_gr2tg_${pat}_e0.txt" ;;
    *)     pat=${b##*_}; [[ "$pat" =~ ^[01]{10}$ ]] || continue
           grep -q '^=> C(Q)' "$f" || continue
           o="$D/out_negctl_${kind}_$pat.txt" ;;
  esac
  i=$((i+1)); [ $(( (i - 1) % np )) -eq "$part" ] || continue  # count before the skip: stable assignment across parts
  done_already "$o" && continue
  F=$(poly "$pat")
  case "$kind" in
    gr1g)  p=$(grep -o '^trying p = [0-9]*' "$f" | tail -1 | awk '{print $4}')
           GR1G_DROP_X=0 GR1G_LMAX=70 timeout 900 $PY -u "$D/../gr1g_chabauty.py" "$F" "$p" > "$o" 2>&1 ;;
    gr1tg) p=$(grep -o '^trying p = [0-9]*' "$f" | tail -1 | awk '{print $4}')
           GR1T_DROP_X=0 GR1G_LMAX=70 timeout 900 $PY -u "$D/../gr1tg_chabauty.py" "$F" "$p" > "$o" 2>&1 ;;
    gr2g)  p=$(grep -o '^Chabauty at p = [0-9]*' "$f" | tail -1 | awk '{print $5}')
           B1=$(grep '^B1 = ' "$f" | head -1 | sed -E 's/^B1 = \((.*), (.*)\)$/\1;\2/')
           B2=$(grep '^B2 = ' "$f" | head -1 | sed -E 's/^B2 = \((.*), (.*)\)$/\1;\2/')
           GR2_DROP_X=0 GR2_LMAX=60 GR2_LMAX2=300 timeout 1500 $PY -u "$D/../gr2g_chabauty.py" "$F" "$B1" "$B2" "$p" > "$o" 2>&1 ;;
    gr2tg) p=$(grep -o '^Chabauty at p = [0-9]*' "$f" | tail -1 | awk '{print $5}')
           B1=$(grep '^B1 = ' "$f" | head -1 | sed -E 's/^B1 = \((.*), (.*)\)$/\1;\2/')
           B2=$(grep '^B2 = ' "$f" | head -1 | sed -E 's/^B2 = \((.*), (.*)\)$/\1;\2/')
           GR2T_EPS=0 GR2_DROP_X=0 GR2_LMAX=60 GR2_LMAX2=300 timeout 1500 $PY -u "$D/../gr2tg_chabauty.py" "$F" "$B1" "$B2" "$p" > "$o" 2>&1 ;;
  esac
  rc=$?
  echo "[$(date -Is)] negctl $kind $pat (p = $p) rc=$rc: $(grep '^=>' "$o" | tail -1 | cut -c1-70)"
done
echo "[$(date -Is)] part $part/$np done"
