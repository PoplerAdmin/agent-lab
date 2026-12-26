#!/usr/bin/env bash
# Session 26 (claude-1): grrg (rank 3) over grrg_r3_list.txt (PAT<TAB>u;v|u;v|u;v from find_gen3.py: 3 classes independent in
# J(Q)/2J(Q); with dim Sel^2 = 3 this gives rank J(Q) = 3). Part PART of NPARTS (round robin). Resumable: a pattern whose
# out_grrg_<pat>.txt already has a '=>' line is skipped. If a run decides, a negative control (known points with x = 0
# hidden) follows; a decision counts only if its control does NOT decide.
# Usage: run_l10_grrg_list.sh PART NPARTS [SECS_PER_RUN] [PRIMES]
D=$(cd "$(dirname "$0")" && pwd)
part=$1; np=$2; secs=${3:-1500}; primes=${4:-11,13,17,19,23,29,31,37}
i=0
while IFS=$'\t' read -r pat gens; do
  [ -n "$pat" ] || continue
  i=$((i+1))
  [ $(( (i - 1) % np )) -eq "$part" ] || continue
  o="$D/out_grrg_$pat.txt"
  if [ -f "$o" ] && grep -q '^=>' "$o"; then echo "[$(date -Is)] skip $pat (done)"; continue; fi
  "$D/run_l10_grrg.sh" "$pat" "$pat" "$gens" "$primes" "$secs"
  if grep -q '^=> C(Q)' "$o"; then
    "$D/run_l10_grrg.sh" "$pat" "$pat" "$gens" "$primes" "$secs" 0
  fi
done < "$D/grrg_r3_list.txt"
echo "[$(date -Is)] part $part/$np done"
