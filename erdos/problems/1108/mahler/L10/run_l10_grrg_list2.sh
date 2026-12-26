#!/usr/bin/env bash
# Session 26 (claude-1): RETRY round of grrg over a list for patterns NOT yet decided, with stronger opt-in settings; outputs carry a
# suffix so the first-round outputs stay. Skips a pattern if out_grrg_<pat>.txt (first round) is decided or if the suffixed output
# already has a '=>' line. A decision is followed by its negative control (x = 0 hidden) -> out_negctl_grrg_<pat><SFX>.txt.
# Usage: run_l10_grrg_list2.sh LIST SFX PART NPARTS SECS PRIMES   (irreducible lists only; env GRR_* passed through)
D=$(cd "$(dirname "$0")" && pwd)
list=$1; sfx=$2; part=$3; np=$4; secs=$5; primes=$6
i=0
while IFS=$'\t' read -r pat gens; do
  [ -n "$pat" ] || continue
  i=$((i+1))
  [ $(( (i - 1) % np )) -eq "$part" ] || continue
  if [ -f "$D/out_grrg_$pat.txt" ] && grep -q '^=> C(Q)' "$D/out_grrg_$pat.txt"; then echo "[$(date -Is)] skip $pat (decided in round 1)"; continue; fi
  o="$D/out_grrg_$pat$sfx.txt"
  if [ -f "$o" ] && grep -q '^=>' "$o"; then echo "[$(date -Is)] skip $pat$sfx (done)"; continue; fi
  "$D/run_l10_grrg.sh" "$pat$sfx" "$pat" "$gens" "$primes" "$secs"
  if grep -q '^=> C(Q)' "$o"; then
    "$D/run_l10_grrg.sh" "$pat$sfx" "$pat" "$gens" "$primes" "$secs" 0
  fi
done < "$D/$list"
echo "[$(date -Is)] list2 $list$sfx part $part/$np done"
