#!/usr/bin/env bash
# Session 29 (claude-1): grrg on odd-degree BRANCH curves M = d^n C(X/d) of rank r < genus (see branch_rank0.py for the branch lemma).
# List (default branch_grrg_list.txt; tab-separated): pat L A d M gens primes drop_e0 drop_e1 [ENV]
#   torsion mode (M with two Q-factors, J(Q)[2] = Z/2): for eps = 0, 1: grrg -> brg/out_grrg_<pat>_d<d>_e<eps>.txt; if decided, the
#     negative control hiding a known point of that class (drop_e<eps>; class 1: the Weierstrass point (-d, 0) = image of k = -1)
#     -> brg/out_negctl_grrg_<pat>_d<d>_e<eps>.txt (must say NOT decided);
#   irreducible mode (drop_e1 = '-'): one run -> brg/out_grrg_<pat>_d<d>.txt and control (drop_e0 hidden) -> brg/out_negctl_grrg_<pat>_d<d>.txt.
#   ENV (optional 10th column): extra grrg options, e.g. 'GRR_INTEGRAL=1 GRR_MULTI=1 ...' (exported for both runs of the line).
# Counting: branch_grrg_harvest.py. Usage: run_branch_grrg.sh [SECS per run, default 600] [LIST]
D=$(cd "$(dirname "$0")" && pwd); PY=/root/workspace/projects/agent-lab/.venv/bin/python; G=$D/../grrg_chabauty.py
secs=${1:-600}; list=${2:-branch_grrg_list.txt}
export GRR_LMAX=${GRR_LMAX:-40} GRR_LMAX2=${GRR_LMAX2:-400} GRR_CMAX=${GRR_CMAX:-1000000}
fin='^=> (CLASS eps = [01]: (every|NOT decided)|C\(Q\) = |INTEGRAL POINTS: |NOT decided)'
dec='^=> (CLASS eps = [01]: every|C\(Q\) = |INTEGRAL POINTS: )'
while IFS=$'\t' read -r pat L A d M gens primes dr0 dr1 xenv; do
  case "$pat" in ""|"#"*) continue ;; esac
  if [ "$dr1" = "-" ]; then epss="x"; else epss="0 1"; fi
  for eps in $epss; do
    if [ "$eps" = x ]; then sfx=""; epsenv=""; drop=$dr0; else sfx="_e$eps"; epsenv="GRR_EPS=$eps"; drop=$dr0; [ "$eps" = 1 ] && drop=$dr1; fi
    o=$D/brg/out_grrg_${pat}_d${d}$sfx.txt; n=$D/brg/out_negctl_grrg_${pat}_d${d}$sfx.txt
    if ! { [ -f "$o" ] && grep -qE "$fin" "$o"; }; then
      env $epsenv $xenv timeout "$secs" $PY -u "$G" "$M" "$gens" "$primes" > "$o" 2>&1
      echo "[$(date -Is)] grrg $pat d=$d ${sfx:-irr} rc=$?: $(grep -E '^=> (CLASS|C\(Q\)|INTEGRAL|NOT)' "$o" | tail -1 | cut -c1-160)"
    fi
    grep -qE "$dec" "$o" || continue
    if ! { [ -f "$n" ] && grep -qE "$fin" "$n"; }; then
      env $epsenv $xenv GRR_DROP_X=$drop timeout "$secs" $PY -u "$G" "$M" "$gens" "$primes" > "$n" 2>&1
      echo "[$(date -Is)] control $pat d=$d ${sfx:-irr} (drop x = $drop) rc=$?: $(grep -E '^=> (CLASS|C\(Q\)|INTEGRAL|NOT)' "$n" | tail -1 | cut -c1-120)"
    fi
  done
done < "$D/$list"
echo "[$(date -Is)] run_branch_grrg $list done"
