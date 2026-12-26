#!/usr/bin/env bash
# Session 26 (claude-1): grrg TORSION mode (F = f0 f1, J(Q)[2] = Z/2) over the list LIST (PAT<TAB>classes from find_gen3t.py,
# independent of T in J(Q)/2J(Q); rank = number of classes when dim Sel^2 = that + 1). Both classes GRR_EPS = 0, 1 are needed; each decided
# class gets a negative control (known points with x = 0 hidden) that must NOT decide. Resumable (skips classes with a '=>'
# line). Part PART of NPARTS (round robin). Usage: run_l10_grrg_tlist2.sh LIST PART NPARTS [SECS_PER_RUN] [PRIMES]   (tlist2: session 26 end, list as argument)
D=$(cd "$(dirname "$0")" && pwd)
list=$1; part=$2; np=$3; secs=${4:-1200}; primes=${5:-11,13,17,19,23,29,31,37}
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
done < "$D/$list"
echo "[$(date -Is)] tlist2 $list part $part/$np done"
