#!/usr/bin/env bash
# Session 30 (claude-1): genus-5 grrg (NO torsion: irreducible F of degree 11, J(Q)[2] = 0) over an L = 12 list LIST
# (PAT <tab> gens), two rounds via run_l10_grrg_list3.sh: round '' with grrg's default sieve parameters (as run_g5_rounds.sh),
# then round '_t' (GRR_TLIFT=1 + wide parameters) for patterns not decided in round ''. Each decision gets a control hiding x = 0
# (list3's control), which must NOT decide. Outputs L10/out_grrg_<PAT>[_t].txt, L10/out_negctl_grrg_<PAT>[_t].txt; counted by the
# l12_status.py hook 'grrg (irreducible, genus 5)'.
# Usage: run_g5_irr_rounds.sh LIST PART NPARTS SECS_ROUND1 SECS_ROUND2
D=$(cd "$(dirname "$0")" && pwd)
list=$1; part=$2; np=$3; s1=$4; s2=$5
env GRR_LMAX=80 GRR_CMAX=400000 GRR_LMAX2=0 "$D/run_l10_grrg_list3.sh" "$list" "" "$part" "$np" "$s1" ""
env GRR_TLIFT=1 GRR_LMAX=40 GRR_LMAX2=400 GRR_CMAX=1000000 "$D/run_l10_grrg_list3.sh" "$list" "_t" "$part" "$np" "$s2" ""
