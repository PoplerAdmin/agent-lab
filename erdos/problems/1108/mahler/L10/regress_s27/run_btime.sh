#!/usr/bin/env bash
# Session 27 (claude-1): timing test of the feeder_s27 B-round settings (TLIFT + LMAX 60 BSGS + S-primary to LMAX2 + primes to 53)
# on the stuck pattern 1100010001; every output line gets a unix timestamp so the setup cost per sieve prime can be read off.
# Usage: run_btime.sh LMAX2   -> regress_s27/out_btime_1100010001_L2<LMAX2>.txt
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
G="$(grep -P '^1100010001\t' "$D/../grrg_r3_list.txt" | cut -f2)"
export GRR_TLIFT=1 GRR_TL_SECS=400 GRR_PCOF_AUTO=1 GRR_WDISC=1 GRR_NMAX=8000000 GRR_BSGS_OPS=1500000 GRR_LMAX=60 GRR_LMAX2=$1 GRR_TABMAX=300000000 GRR_CMAX=1000000
export GRR_DUMP_DIR=/root/.hermes/cache/scratch/agent-lab/claude-1/dumps_b
timeout 3300 $PY -u "$D/../../grrg_chabauty.py" "X^9 + X^8 + X^4 + 1" "$G" 11,13,17,19,23,29,31,37,41,43,47,53 2>&1 | while IFS= read -r line; do echo "$(date +%s) $line"; done > "$D/out_btime_1100010001_L2$1.txt"
