#!/usr/bin/env bash
# Session 29 (claude-1): grrg (torsion mode, J(Q)[2] = Z/2) on rank-1 odd-degree BRANCH curves M = d^n C(X/d) (see branch_rank0.py for
# the branch lemma). List: branch_grrg_list.txt (pat L A d M gens primes drop_e0 drop_e1). For each branch and class eps = 0, 1:
# grrg -> brg/out_grrg_<pat>_d<d>_e<eps>.txt; if decided, the negative control hiding a known point of that class (drop_e<eps>; class 1:
# the Weierstrass point (-d, 0) = image of k = -1) -> brg/out_negctl_grrg_<pat>_d<d>_e<eps>.txt (must say NOT decided).
# Counting: branch_grrg_harvest.py. Usage: run_branch_grrg.sh [SECS per run, default 600]
D=$(cd "$(dirname "$0")" && pwd); PY=/root/workspace/projects/agent-lab/.venv/bin/python; G=$D/../grrg_chabauty.py
secs=${1:-600}
export GRR_LMAX=${GRR_LMAX:-40} GRR_LMAX2=${GRR_LMAX2:-400} GRR_CMAX=${GRR_CMAX:-1000000}
fin='^=> CLASS eps = [01]: (every|NOT decided)'; dec='^=> CLASS eps = [01]: every'
while IFS=$'\t' read -r pat L A d M gens primes dr0 dr1; do
  case "$pat" in ""|"#"*) continue ;; esac
  for eps in 0 1; do
    o=$D/brg/out_grrg_${pat}_d${d}_e$eps.txt; n=$D/brg/out_negctl_grrg_${pat}_d${d}_e$eps.txt
    if ! { [ -f "$o" ] && grep -qE "$fin" "$o"; }; then
      GRR_EPS=$eps timeout "$secs" $PY -u "$G" "$M" "$gens" "$primes" > "$o" 2>&1
      echo "[$(date -Is)] grrg $pat d=$d e$eps rc=$?: $(grep '^=> CLASS' "$o" | tail -1 | cut -c1-160)"
    fi
    grep -qE "$dec" "$o" || continue
    drop=$dr0; [ "$eps" = 1 ] && drop=$dr1
    if ! { [ -f "$n" ] && grep -qE "$fin" "$n"; }; then
      GRR_EPS=$eps GRR_DROP_X=$drop timeout "$secs" $PY -u "$G" "$M" "$gens" "$primes" > "$n" 2>&1
      echo "[$(date -Is)] control $pat d=$d e$eps (drop x = $drop) rc=$?: $(grep '^=> CLASS' "$n" | tail -1 | cut -c1-120)"
    fi
  done
done < "$D/branch_grrg_list.txt"
echo "[$(date -Is)] run_branch_grrg done"
