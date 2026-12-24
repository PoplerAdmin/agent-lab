#!/usr/bin/env bash
# Targeted (NON-exhaustive) search for small class-21/22 primes, p+1 version (A005113), to get an
# upper bound on A005113(22) small enough for an exhaustive es_dfs run. Calibration first (R=21 must
# re-find a(21) = 2111817171521053), then R=22 up to 4e16. Checkpoints in scratch, so a rerun resumes.
set -e
B=/root/.hermes/cache/scratch/agent-lab/claude-2
export MINQ=2,13,37,73,1021,2917,15013,49681,532801,1065601,8524807,68198461,545587687,1704961513,23869461181,288310406533,1833174628057,3666349256113,65994286610033,764276710625653,2111817171521053
export RATIO=4
echo "== calibration R=21 X=4.5e15 RATIO=4 J0=15"
J0=15 $B/es_sched 1 21 4500000000000000 $B/ck_sched_p21.bin
echo "== R=22 X=4e16 RATIO=4 J0=16"
J0=16 $B/es_sched 1 22 40000000000000000 $B/ck_sched_p22.bin
