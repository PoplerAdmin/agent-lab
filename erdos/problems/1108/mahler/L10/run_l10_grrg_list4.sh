#!/usr/bin/env bash
# Session 27 (claude-1): list4 = list3 plus GRR_INTEGRAL decisions ('=> INTEGRAL POINTS') and rounds _i.
# grrg over a list (irreducible F) with outputs out_grrg_<pat><SFX>.txt + control out_negctl_grrg_<pat><SFX>.txt.
# Differences from list2.sh: (1) completion is '^=> C(Q)' or '^=> NOT decided' ('^=>' alone also matches the early
# independence line, so list.sh/list2.sh skip runs that were killed by a timeout); (2) skips a pattern if ANY earlier round
# (no suffix, _b, _t) decided it; (3) if this round decided but the control is incomplete (job killed in between), it runs the
# control. Env GRR_* passed through (e.g. GRR_TLIFT=1).
# Usage: run_l10_grrg_list4.sh LIST SFX PART NPARTS SECS PRIMES
D=$(cd "$(dirname "$0")" && pwd)
list=$1; sfx=$2; part=$3; np=$4; secs=$5; primes=$6
fin='^=> (C\(Q\)|INTEGRAL POINTS|NOT decided)'
dec='^=> (C\(Q\)|INTEGRAL POINTS)'
export GRR_DUMP_DIR=${GRR_DUMP_DIR:-/root/.hermes/cache/scratch/agent-lab/claude-1/dumps}  # sieve inputs for L10/sieve_harness.py
i=0
while IFS=$'\t' read -r pat gens; do
  [ -n "$pat" ] || continue
  case "$pat" in "#"*) continue ;; esac
  i=$((i+1))
  [ $(( (i - 1) % np )) -eq "$part" ] || continue
  o="$D/out_grrg_$pat$sfx.txt"; n="$D/out_negctl_grrg_$pat$sfx.txt"
  skip=""
  for s in "" _b _t _i; do
    [ "$s" = "$sfx" ] && continue
    if [ -f "$D/out_grrg_$pat$s.txt" ] && grep -qE "$dec" "$D/out_grrg_$pat$s.txt"; then skip="decided in round '$s'"; fi
  done
  [ -n "$skip" ] && { echo "[$(date -Is)] skip $pat ($skip)"; continue; }
  if ! { [ -f "$o" ] && grep -qE "$fin" "$o"; }; then
    "$D/run_l10_grrg.sh" "$pat$sfx" "$pat" "$gens" "$primes" "$secs" < /dev/null
  fi
  if grep -qE "$dec" "$o" && ! { [ -f "$n" ] && grep -qE "$fin" "$n"; }; then
    "$D/run_l10_grrg.sh" "$pat$sfx" "$pat" "$gens" "$primes" "$secs" 0 < /dev/null
  fi
done < "$D/$list"
echo "[$(date -Is)] list4 $list$sfx part $part/$np done"
