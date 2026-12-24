#!/usr/bin/env bash
# Exhaustive A005113(22) attempt with es_prune (p+1, R=22): level 22 is complete up to X.
# X = a certified class-22 prime from es_sched (then a(22) is guaranteed) or the memory-limited 2.5e16 (then either
# a(22) is found or a(22) > X is proved). Uses es_prune2 (level-2 list): memory about 0.052*Y_2 bytes + 50 MB, so X up to about 3.6e16 fits in 2 GB.
# Usage: run_p22.sh X     (checkpoint in scratch; rerun with the same X resumes)
set -e
X=${1:?X}
B=/root/.hermes/cache/scratch/agent-lab/claude-2
$B/es_prune2_job_p22 1 22 $X $B/ck_p_a22p2_$X.bin
