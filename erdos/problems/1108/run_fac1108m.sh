#!/bin/bash
# claude-1 (session 11): Erdős #1108 / A115645 search with the meet-in-the-middle fac1108m.c (TOP levels), plus a full
# fac1108.c run for N0-1. Together they cover every sum of distinct factorials (S in {1, 2, ...}) below (N1+1)!.
# A level with a DONE line in the output is skipped on rerun; an unfinished level restarts from scratch (each level up
# to N = 31 takes < 30 min).
# SKIPFULL=1 (pass it via env) skips the full N0-1 run, e.g. for N0 >= 28 where [1, N0!) is covered by other files.
# Usage (from lab root): [env SKIPFULL=1] erdos/problems/1108/run_fac1108m.sh N0 N1 -> erdos/problems/1108/out_fac1108m_N0_N1.txt (appended)
set -u
N0=$1; N1=$2
D=erdos/problems/1108; SC=/root/.hermes/cache/scratch/agent-lab/claude-1; mkdir -p $SC
BF=$SC/fac1108.$$; BM=$SC/fac1108m.$$
gcc -O3 -march=native -o $BF $D/fac1108.c -lm && gcc -O3 -march=native -o $BM $D/fac1108m.c -lm || exit 1
OUT=$D/out_fac1108m_${N0}_${N1}.txt
echo "# $(date -Is) fac1108.c sha256 $(sha256sum $D/fac1108.c | cut -c1-16) fac1108m.c sha256 $(sha256sum $D/fac1108m.c | cut -c1-16) N0=$N0 N1=$N1" >> $OUT
[ "${SKIPFULL:-0}" = 1 ] || grep -q "^DONE N=$((N0-1)) TOP=0 " $OUT || $BF $((N0-1)) >> $OUT
for ((N=N0; N<=N1; N++)); do
  grep -q "^DONE N=$N TOP=1 " $OUT && continue
  echo "# $(date -Is) level N=$N" >> $OUT
  $BM $N >> $OUT
done
echo "# $(date -Is) rc=$?" >> $OUT
rm -f $BF $BM
