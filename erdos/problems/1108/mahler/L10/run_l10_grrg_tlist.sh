#!/usr/bin/env bash
# Session 26 (claude-1): grrg TORSION mode (F = f0 f1, J(Q)[2] = Z/2) over grrg_r3t_list.txt (PAT<TAB>3 classes from find_gen3t.py,
# independent of T in J(Q)/2J(Q); with dim Sel^2 = 4 this gives rank 3). Both classes GRR_EPS = 0, 1 are needed; each decided
# class gets a negative control (known points with x = 0 hidden) that must NOT decide. Resumable (skips classes with a '=>'
# line). Part PART of NPARTS (round robin). Usage: run_l10_grrg_tlist.sh PART NPARTS [SECS_PER_RUN] [PRIMES]
D=$(cd "$(dirname "$0")" && pwd)
part=$1; np=$2; secs=${3:-1200}; primes=${4:-11,13,17,19,23,29,31,37}
i=0
while IFS=$'\t' read -r pat gens; do
  [ -n "$pat" ] || continue
  i=$((i+1))
  [ $(( (i - 1) % np )) -eq "$part" ] || continue
  for eps in 0 1; do
    o="$D/out_grrg_${pat}_e$eps.txt"
    if [ -f "$o" ] && grep -q '^=>.*CLASS' "$o"; then echo "[$(date -Is)] skip $pat e$eps (done)"; continue; fi
    GRR_EPS=$eps "$D/run_l10_grrg.sh" "${pat}_e$eps" "$pat" "$gens" "$primes" "$secs"
    grep -q '^=> CLASS eps = [01]: every' "$o" || break  # class not decided: the other class is pointless for now
    GRR_EPS=$eps "$D/run_l10_grrg.sh" "${pat}_e$eps" "$pat" "$gens" "$primes" "$secs" 0
  done
done < "$D/grrg_r3t_list.txt"
echo "[$(date -Is)] tpart $part/$np done"
