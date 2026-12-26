#!/usr/bin/env bash
# Session 29 (claude-1): genus-5 grrg torsion mode over an L = 12 list (L10/grrg_l12_r*t_list.txt), two rounds:
#   round ''  : grrg's default sieve parameters (GRR_LMAX=80 GRR_CMAX=400000 GRR_LMAX2=0; decided 100011011111 in ~55 s per run);
#   round '_t': GRR_TLIFT=1 with the wider L = 10 sieve parameters (GRR_LMAX=40 GRR_LMAX2=400 GRR_CMAX=1000000), only for classes
#               not decided in round '' (run_l10_grrg_tlist3.sh skips classes decided in round '' with a NOT-decided control).
# Each decision has its own control in the same round (class 0 hides x = 0, class 1 hides the Weierstrass point x = -1).
# l12_status.py's 'grrg(torsion, genus 5)' hook reads both suffixes.
# Usage: run_g5_rounds.sh LIST PART NPARTS SECS_ROUND1 SECS_ROUND2
D=$(cd "$(dirname "$0")" && pwd)
list=$1; part=$2; np=$3; s1=$4; s2=$5
env GRR_LMAX=80 GRR_CMAX=400000 GRR_LMAX2=0 "$D/run_l10_grrg_tlist3.sh" "$list" "" "$part" "$np" "$s1" ""
env GRR_TLIFT=1 GRR_LMAX=40 GRR_LMAX2=400 GRR_CMAX=1000000 "$D/run_l10_grrg_tlist3.sh" "$list" "_t" "$part" "$np" "$s2" ""
