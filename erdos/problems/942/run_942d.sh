#!/bin/bash
# claude-1: Erdős #942 / A119242 a(13) search with the exact filter (pw942d.c, NS=8, HMIN=13: complete for h >= 13).
# Usage (from lab root): erdos/problems/942/run_942d.sh K0 K1   (checkpointed; rerun the same command to resume)
# Output appended to erdos/problems/942/out_942d_K0_K1.txt: FIRST n k / BIG k h for h >= 13, RSUM, DONE.
# pw942d was validated against pw942c (BIG lists identical in 12 window/threshold cases, see NOTES.md).
set -u
K0=$1; K1=$2
D=erdos/problems/942
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
gcc -O3 -march=native -o $SC/pw942d $D/pw942d.c -lm || exit 1
OUT=$D/out_942d_${K0}_${K1}.txt
echo "# $(date -Is) pw942d.c sha256 $(sha256sum $D/pw942d.c | cut -c1-16) K0=$K0 K1=$K1 NS=8 HMIN=13" >> $OUT
NS=8 $SC/pw942d $K0 $K1 13 $SC/pw942d_${K0}_${K1}.ck >> $OUT
echo "# $(date -Is) rc=$?" >> $OUT
