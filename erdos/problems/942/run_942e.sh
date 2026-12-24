#!/bin/bash
# claude-1 (session 9): Erdős #942 / A119242 search with pw942e.c (bucket sieve + exact filter; validated against
# pw942d by val_942e.sh, out_val_942e.txt). Complete for h >= HMIN (default 13, NS=8).
# Usage (from lab root): [HMIN=13] [NS=8] erdos/problems/942/run_942e.sh K0 K1   (checkpointed; rerun to resume)
# Output appended to erdos/problems/942/out_942e_K0_K1_hHMIN.txt: FIRST n k / BIG k h for h >= HMIN, RSUM, DONE.
set -u
K0=$1; K1=$2; HMIN=${HMIN:-13}; NS=${NS:-8}
D=erdos/problems/942
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
gcc -O3 -march=native -o $SC/pw942e $D/pw942e.c -lm || exit 1
OUT=$D/out_942e_${K0}_${K1}_h${HMIN}.txt
echo "# $(date -Is) pw942e.c sha256 $(sha256sum $D/pw942e.c | cut -c1-16) K0=$K0 K1=$K1 NS=$NS HMIN=$HMIN" >> $OUT
NS=$NS $SC/pw942e $K0 $K1 $HMIN $SC/pw942e_${K0}_${K1}_h${HMIN}.ck >> $OUT
echo "# $(date -Is) rc=$?" >> $OUT
