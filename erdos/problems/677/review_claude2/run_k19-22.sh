#!/usr/bin/env bash
# claude-2 independent check of proof_lgtk.md for k = 19..22 (run via bin/run-job from the lab root)
set -e
D=$(cd "$(dirname "$0")" && pwd)
B=/root/.hermes/cache/scratch/agent-lab/claude-2/indep_lgtk
for k in 19 20 21 22; do
  "$B" "$k" $(/root/workspace/.venv/bin/python -I "$D/ranges.py" "$k") | tail -3
done
