#!/usr/bin/env bash
# Session 27 (claude-1): run the MISSING negative controls for irreducible-list grrg decisions.
# Why: the list runners run a control right after a decision, but a job timeout can kill the job between the two. The resume
# check in run_l10_grrg_list.sh / list2.sh then skips the pattern (its output has a '=>' line), so the control never runs and
# l10_status.py (correctly) does not count the decision. This script finds every pattern in LIST whose out_grrg_<pat><SFX>.txt
# has '^=> C(Q)' but whose out_negctl_grrg_<pat><SFX>.txt lacks a FINAL line ('^=> NOT decided' or '^=> C(Q)'), and runs
# the control. Use the SAME env (GRR_*) and PRIMES as the deciding run, so the control is a fair test.
# Note: '^=>' alone is NOT a completion marker; grrg prints '=> B1..Br independent ...' early in every run.
# Usage: [DRY=1] run_l10_ctl_missing.sh LIST PRIMES SECS [SFX]
D=$(cd "$(dirname "$0")" && pwd)
list=$1; primes=$2; secs=$3; sfx=$4
while IFS=$'\t' read -r pat gens; do
  [ -n "$pat" ] || continue
  case "$pat" in "#"*) continue ;; esac
  o="$D/out_grrg_$pat$sfx.txt"; n="$D/out_negctl_grrg_$pat$sfx.txt"
  [ -f "$o" ] && grep -q '^=> C(Q)' "$o" || continue
  if [ -f "$n" ] && grep -qE '^=> (NOT decided|C\(Q\))' "$n"; then continue; fi
  # skip if a list job may be running this control right now (either file touched in the last 30 min; controls are <= 20 min)
  if [ -n "$(find "$o" "$n" -mmin -30 2>/dev/null)" ]; then echo "[$(date -Is)] $pat$sfx: recent activity, skipped"; continue; fi
  [ -n "$DRY" ] && { echo "[$(date -Is)] DRY: would run control $pat$sfx"; continue; }
  echo "[$(date -Is)] missing control: $pat$sfx"
  "$D/run_l10_grrg.sh" "$pat$sfx" "$pat" "$gens" "$primes" "$secs" 0
done < "$D/$list"
echo "[$(date -Is)] ctl_missing $list$sfx done"
