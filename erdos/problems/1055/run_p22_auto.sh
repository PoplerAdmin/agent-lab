#!/usr/bin/env bash
# A005113(22) (p+1, R=22) in one job:
# 1. B := least class-22 prime <= XCAP found by the targeted search: reuse jobs/c2-sched-p22.log if it has finished,
#    otherwise run es_sched (R=22, X=XCAP, RATIO=4, J0=16). Certify B's class with verify_class.py.
# 2. Exhaustive es_prune2 1 22 X with X = B if found, else X = XCAP (memory cap for 2 GB: about 3.5e16).
#    With X = B, the level-22 minimum IS A005113(22). With X = XCAP and no hit, it proves a(22) > XCAP.
set -e
cd /root/workspace/projects/agent-lab
S=/root/.hermes/cache/scratch/agent-lab/claude-2
XCAP=35000000000000000
MINQ=2,13,37,73,1021,2917,15013,49681,532801,1065601,8524807,68198461,545587687,1704961513,23869461181,288310406533,1833174628057,3666349256113,65994286610033,764276710625653,2111817171521053
if [ -e jobs/c2-sched-p22.exit ] && grep -q '^# es_sched sign=+1 R=22' jobs/c2-sched-p22.log && grep -q '^level 22 ' jobs/c2-sched-p22.log; then
  SRC=jobs/c2-sched-p22.log; echo "using finished targeted search $SRC"
else
  SRC=$S/sched_p22_auto.txt; echo "running targeted search -> $SRC"
  RATIO=4 J0=16 MINQ=$MINQ $S/es_sched 1 22 $XCAP $S/ck_sched_p22_auto.bin > $SRC
fi
B=$(awk -v cap=$XCAP '/^class 22 prime/ { if ($4+0 <= cap+0) print $4 }' $SRC | sort -n | head -1)
if [ -n "$B" ]; then
  echo "least class-22 prime from targeted search <= XCAP: $B"
  .venv/bin/python erdos/problems/1055/verify_class.py 1 $B | tee /dev/stderr | grep -q "^$B: class 22;" || { echo "class certification FAILED for $B"; exit 1; }
  X=$B
else
  echo "no class-22 prime <= XCAP from targeted search; exhaustive run at the cap"
  X=$XCAP
fi
echo "== exhaustive es_prune2 1 22 $X"
$S/es_prune2_job_p22 1 22 $X $S/ck_p_a22p2_$X.bin
