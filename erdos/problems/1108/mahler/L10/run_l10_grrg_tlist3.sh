#!/usr/bin/env bash
# Session 27 (claude-1): grrg TORSION mode (F = f0 f1, J(Q)[2] = Z/2) over LIST, retry round with suffix SFX (e.g. _t with GRR_TLIFT=1).
# Outputs out_grrg_<pat>_e<eps><SFX>.txt + controls out_negctl_grrg_<pat>_e<eps><SFX>.txt. A class eps is skipped if ANY round ('' or
# SFX) already decided it; completion is '^=> CLASS eps = .: (every|NOT decided)'; a decided class whose control is incomplete gets
# its control run. l10_status.py combines classes decided in different rounds (each class claim stands alone).
# Usage: run_l10_grrg_tlist3.sh LIST SFX PART NPARTS SECS PRIMES      (env GRR_* passed through)
D=$(cd "$(dirname "$0")" && pwd)
list=$1; sfx=$2; part=$3; np=$4; secs=$5; primes=$6
export GRR_DUMP_DIR=${GRR_DUMP_DIR:-/root/.hermes/cache/scratch/agent-lab/claude-1/dumps}
fin='^=> CLASS eps = [01]: (every|NOT decided)'
dec='^=> CLASS eps = [01]: every'
i=0
while IFS=$'\t' read -r pat gens; do
  [ -n "$pat" ] || continue
  case "$pat" in "#"*) continue ;; esac
  i=$((i+1))
  [ $(( (i - 1) % np )) -eq "$part" ] || continue
  for eps in 0 1; do
    o0="$D/out_grrg_${pat}_e$eps.txt"; n0="$D/out_negctl_grrg_${pat}_e$eps.txt"
    if [ -f "$o0" ] && grep -qE "$dec" "$o0" && [ -f "$n0" ] && grep -q '^=> CLASS eps = [01]: NOT decided' "$n0"; then
      echo "[$(date -Is)] skip $pat e$eps (decided in round '')"; continue
    fi
    o="$D/out_grrg_${pat}_e$eps$sfx.txt"; n="$D/out_negctl_grrg_${pat}_e$eps$sfx.txt"
    if ! { [ -f "$o" ] && grep -qE "$fin" "$o"; }; then
      GRR_EPS=$eps "$D/run_l10_grrg.sh" "${pat}_e$eps$sfx" "$pat" "$gens" "$primes" "$secs" < /dev/null
    fi
    grep -qE "$dec" "$o" || break  # class not decided: the other class is pointless for now
    if ! { [ -f "$n" ] && grep -qE "$fin" "$n"; }; then
      # session 28 (08:15): the class-1 control hides the class-1 Weierstrass point x = -1 when (x+1) | f and [(0,1) - inf] is a generator:
      # then (0,+-1) lie in class 0, so hiding x = 0 cannot affect class 1 (as found for 10001101 in session 22 and for 1001001111 e1_t, whose
      # x = 0 control decided: out_negctl_grrg_1001001111_e1_t_drop0.txt). Otherwise x = 0 as before.
      cdrop=0
      if [ "$eps" = 1 ] && [ "$(python3 -c "s='$pat'; print(sum((-1)**(len(s)-1-i)*int(c) for i,c in enumerate(s)))")" = 0 ] \
         && printf '%s\n' "$gens" | tr '|' '\n' | grep -qx 'X - (0);1'; then cdrop=-1; fi
      GRR_EPS=$eps "$D/run_l10_grrg.sh" "${pat}_e$eps$sfx" "$pat" "$gens" "$primes" "$secs" "$cdrop" < /dev/null
    fi
  done
done < "$D/$list"
echo "[$(date -Is)] tlist3 $list$sfx part $part/$np done"
