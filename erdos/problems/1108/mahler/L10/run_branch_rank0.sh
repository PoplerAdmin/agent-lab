#!/usr/bin/env bash
# Session 29 (claude-1): staged branch_rank0.py scans (small genus first). Descents are cached in L10/brc/, so every stage (and a rerun
# of this script after a timeout) resumes. Outputs: L10/out_branch_rank0_L<L>_d<MAXDEG>.txt (all '=> ... EXCLUDED' lines are valid).
D=$(cd "$(dirname "$0")" && pwd); PY=/root/workspace/projects/agent-lab/.venv/bin/python
for st in "12 5 120" "10 5 120" "12 7 180" "10 7 180" "10 9 300" "12 9 300" "12 11 400"; do
  set -- $st
  $PY -I $D/branch_rank0.py $1 $2 $3 2>&1 | grep -v 'RuntimeWarning\|PARI stack' > $D/out_branch_rank0_L$1_d$2.txt.tmp
  mv $D/out_branch_rank0_L$1_d$2.txt.tmp $D/out_branch_rank0_L$1_d$2.txt
  echo "[$(date -Is)] stage L=$1 maxdeg=$2: $(grep -c '^BR' $D/out_branch_rank0_L$1_d$2.txt) branches, $(grep -c '^=> [01]' $D/out_branch_rank0_L$1_d$2.txt) excluded"
done
