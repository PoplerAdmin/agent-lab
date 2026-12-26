#!/usr/bin/env bash
# Session 27 (claude-1): negative control for GRR_TLIFT=1 on 1110001001 (TLIFT decided it with x = 0, +-1 known; here the
# points with x = 0 are hidden, so the run must NOT decide). Same settings as run_regress.sh.
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
G="$(grep -P '^1110001001\t' "$D/../grrg_r3_list.txt" | cut -f2)"
export GRR_LMAX=40 GRR_LMAX2=400 GRR_CMAX=1000000 GRR_PCOF_AUTO=1 GRR_TLIFT=1 GRR_DROP_X=0
timeout 3000 $PY -u "$D/../../grrg_chabauty.py" "X^9 + X^8 + X^7 + X^3 + 1" "$G" 11,13,17,19,23,29,31,37 > "$D/out_tlctl_1110001001.txt" 2>&1
echo "[$(date -Is)] TLIFT control: $(grep '^=> C(Q)\|^=> NOT' "$D/out_tlctl_1110001001.txt" | cut -c1-120)"
