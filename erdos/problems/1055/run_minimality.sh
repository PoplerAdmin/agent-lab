#!/usr/bin/env bash
# Exhaustive minimality of the newest OEIS terms with es_prune (level R is complete up to X = the OEIS value;
# the reported level-R minimum must equal it). A005113(16..19) come from the unpruned job es1055p-1e14 and
# A056637(1..18) / A005113(1..15) from the 1e12 runs. Also re-checks the pruning against es1055p-1e14 (R=19, X=1e14).
set -e
B=/root/.hermes/cache/scratch/agent-lab/claude-2/es_prune_job_m22
echo "== p+1 R=19 X=1e14 (compare class-19 list with unpruned es1055p-1e14)"; $B 1 19 100000000000000 | grep -E '^level 19|^class 19|^#'
for a in "-1 19 19811459447009" "-1 20 64750853277599" "-1 21 866284735109723" "1 20 764276710625653" "1 21 2111817171521053"; do
  set -- $a; echo "== sign $1 R=$2 X=$3"; $B $1 $2 $3 | grep -E "^level $2 |^class $2 |^#"
done
