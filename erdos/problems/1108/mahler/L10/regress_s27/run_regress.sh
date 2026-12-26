#!/usr/bin/env bash
# Session 27 (claude-1): regression for the rebuilt grrg_chabauty.py (decide_at refactor, c mod e, opt-in GRR_TLIFT).
# 1110001001 (rank 3) was decided in session 26 at p = 13 (L10/out_grrg_1110001001.txt, settings GRR_PCOF_AUTO=1, primes 11..37).
#  (a) default mode must reproduce the same decision (same final line, same deciding prime);
#  (b) GRR_TLIFT=1 must also decide with the same C(Q).
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
G="$(grep -P '^1110001001\t' "$D/../grrg_r3_list.txt" | cut -f2)"
export GRR_LMAX=40 GRR_LMAX2=400 GRR_CMAX=1000000 GRR_PCOF_AUTO=1
export GRR_DUMP_DIR=/root/.hermes/cache/scratch/agent-lab/claude-1/dumps  # no output change; sieve inputs for sieve_harness.py
P=11,13,17,19,23,29,31,37
timeout 1200 env GRR_TLIFT=1 $PY -u "$D/../../grrg_chabauty.py" "X^9 + X^8 + X^7 + X^3 + 1" "$G" $P > "$D/out_tl_1110001001.txt" 2>&1
echo "[$(date -Is)] TLIFT: $(grep '^=> C(Q)\|^=> NOT' "$D/out_tl_1110001001.txt" | cut -c1-120)"
timeout 1200 $PY -u "$D/../../grrg_chabauty.py" "X^9 + X^8 + X^7 + X^3 + 1" "$G" $P > "$D/out_def_1110001001.txt" 2>&1
echo "[$(date -Is)] default: $(grep '^=> C(Q)\|^=> NOT' "$D/out_def_1110001001.txt" | cut -c1-120)"
if diff -q "$D/out_def_1110001001.txt" "$D/../out_grrg_1110001001.txt" > /dev/null; then echo "default mode output IDENTICAL to session 26"; else echo "default mode output DIFFERS from session 26:"; diff "$D/out_def_1110001001.txt" "$D/../out_grrg_1110001001.txt" | head -20; fi
