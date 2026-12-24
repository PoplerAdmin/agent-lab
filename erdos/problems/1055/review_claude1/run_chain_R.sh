#!/bin/bash
# claude-1: exhaustive level-R search with es_chain (own pruned DFS) for one or more (S, X) pairs.
# Prints every class-R prime <= X; the minimum is a(R) if any is found, otherwise a(R) > X.
# Generalises run_chain_a22.sh (kept unchanged for reproducibility of the a(22) runs).
# Checkpointed: rerunning the same command resumes (state in $SC/c1_chain_R${R}_s$S_X$X.ck{,.done};
# HIT lines are kept in the .ck file; a finished pair is skipped via .fin).
# Usage (from lab root): erdos/problems/1055/review_claude1/run_chain_R.sh R S1 X1 [S2 X2 ...]
set -u
D=erdos/problems/1055/review_claude1
SC=/root/.hermes/cache/scratch/agent-lab
R=$1; shift
gcc -O3 -march=native -o $SC/es_chain_R$R $D/es_chain.c || exit 1
echo "es_chain.c sha256 $(sha256sum $D/es_chain.c | cut -c1-16)"
while [ $# -ge 2 ]; do
  S=$1; X=$2; shift 2
  CK=$SC/c1_chain_R${R}_s${S}_X$X.ck
  if [ -e $CK.fin ]; then echo "== s=$S R=$R X=$X already finished:"; cat $CK.fin; continue; fi
  echo "== s=$S R=$R X=$X  start $(date -Is)"
  $SC/es_chain_R$R $S $R $X 134217728 $CK > $CK.out
  rc=$?
  grep -v '^HIT' $CK.out
  echo "class-$R primes <= X (sorted, unique): $(grep '^HIT' $CK.out | awk '{print $2}' | sort -un | tr '\n' ' ')"
  [ $rc = 0 ] && { grep -E '^(MIN|NONE)' $CK.out > $CK.fin; echo "== s=$S done $(date -Is) rc=0"; } || echo "== s=$S rc=$rc"
done
