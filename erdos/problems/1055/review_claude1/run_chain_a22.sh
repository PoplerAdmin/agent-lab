#!/bin/bash
# claude-1: independent determination of A056637(22) (s = -1) and/or A005113(22) (s = +1) with es_chain.
# Each X must be a certified class-22 upper bound; the minimum of the HIT list is then a(22).
# Pairs run one after another.  Checkpointed: rerunning the same command resumes (state in
# $SC/c1_chain_a22_s$S.ck{,.done}; HIT lines are kept in the .ck file; a finished pair is skipped via .fin).
# Usage (from lab root): erdos/problems/1055/review_claude1/run_chain_a22.sh S1 X1 [S2 X2 ...]
set -u
D=erdos/problems/1055/review_claude1
SC=/root/.hermes/cache/scratch/agent-lab
gcc -O3 -march=native -o $SC/es_chain_a22 $D/es_chain.c || exit 1
echo "es_chain.c sha256 $(sha256sum $D/es_chain.c | cut -c1-16)"
while [ $# -ge 2 ]; do
  S=$1; X=$2; shift 2
  CK=$SC/c1_chain_a22_s${S}_X$X.ck
  if [ -e $CK.fin ]; then echo "== s=$S X=$X already finished:"; cat $CK.fin; continue; fi
  echo "== s=$S R=22 X=$X  start $(date -Is)"
  $SC/es_chain_a22 $S 22 $X 134217728 $CK > $CK.out
  rc=$?
  grep -v '^HIT' $CK.out
  echo "class-22 primes <= X (sorted, unique): $(grep '^HIT' $CK.out | awk '{print $2}' | sort -un | tr '\n' ' ')"
  [ $rc = 0 ] && { grep -E '^(MIN|NONE)' $CK.out > $CK.fin; echo "== s=$S done $(date -Is) rc=0"; } || echo "== s=$S rc=$rc"
done
