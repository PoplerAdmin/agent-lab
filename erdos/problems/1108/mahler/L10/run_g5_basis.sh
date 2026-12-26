#!/usr/bin/env bash
# Session 30 (claude-1): genus-5 grrg torsion mode with a T-SHIFTED basis (L12/basis_t.py) over LIST lines
#   PAT <tab> GENS <tab> CTL0 <tab> CTL1
# Under this basis class 0 contains the known point x = CTL0 and class 1 the known point x = CTL1, so each class decision gets a real
# negative control (that point hidden; the control must NOT decide). Two rounds as run_g5_rounds.sh: suffix _b (grrg default sieve
# parameters), then _bt (GRR_TLIFT=1 + the wide L = 10 parameters) for classes not decided in round _b.
# Outputs L10/out_grrg_<PAT>_e<eps>_b[t].txt, controls L10/out_negctl_grrg_<PAT>_e<eps>_b[t].txt. l12_status.py's hook
# 'grrg(torsion, genus 5, T-shift basis)' combines only _b/_bt outputs whose generator lines agree (never with the standard-basis runs).
# Usage: run_g5_basis.sh LIST PART NPARTS SECS_ROUND1 SECS_ROUND2
D=$(cd "$(dirname "$0")" && pwd)
list=$1; part=$2; np=$3; s1=$4; s2=$5
export GRR_DUMP_DIR=${GRR_DUMP_DIR:-/root/.hermes/cache/scratch/agent-lab/claude-1/dumps}
fin='^=> CLASS eps = [01]: (every|NOT decided)'
dec='^=> CLASS eps = [01]: every'
for sfx in _b _bt; do
  if [ "$sfx" = _b ]; then secs=$s1; envs="GRR_LMAX=80 GRR_CMAX=400000 GRR_LMAX2=0"; else secs=$s2; envs="GRR_TLIFT=1 GRR_LMAX=40 GRR_LMAX2=400 GRR_CMAX=1000000"; fi
  i=0
  while IFS=$'\t' read -r pat gens c0 c1; do
    [ -n "$pat" ] || continue
    case "$pat" in "#"*) continue ;; esac
    i=$((i+1))
    [ $(( (i - 1) % np )) -eq "$part" ] || continue
    for eps in 0 1; do
      if [ "$eps" = 0 ]; then cdrop=$c0; else cdrop=$c1; fi
      ob="$D/out_grrg_${pat}_e${eps}_b.txt"; nb="$D/out_negctl_grrg_${pat}_e${eps}_b.txt"
      if [ "$sfx" = _bt ] && [ -f "$ob" ] && grep -qE "$dec" "$ob" && [ -f "$nb" ] && grep -q '^=> CLASS eps = [01]: NOT decided' "$nb"; then
        echo "[$(date -Is)] skip $pat e$eps (decided in round _b)"; continue
      fi
      o="$D/out_grrg_${pat}_e$eps$sfx.txt"; n="$D/out_negctl_grrg_${pat}_e$eps$sfx.txt"
      if ! { [ -f "$o" ] && grep -qE "$fin" "$o"; }; then
        env $envs GRR_EPS=$eps "$D/run_l10_grrg.sh" "${pat}_e$eps$sfx" "$pat" "$gens" "" "$secs" < /dev/null
      fi
      grep -qE "$dec" "$o" || break  # class not decided: the other class is pointless for now
      if ! { [ -f "$n" ] && grep -qE "$fin" "$n"; }; then
        env $envs GRR_EPS=$eps "$D/run_l10_grrg.sh" "${pat}_e$eps$sfx" "$pat" "$gens" "" "$secs" "$cdrop" < /dev/null
      fi
    done
  done < "$D/$list"
done
echo "[$(date -Is)] g5_basis $list part $part/$np done"
