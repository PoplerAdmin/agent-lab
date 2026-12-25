#!/bin/bash
# claude-1 (session 10): Erdős #942 / A119242 search with pw942f.c (pw942e.c + exact fixed-point part A, 64-byte scan).
# Validated against pw942e by val_942f.sh (out_val_942f.txt, 14/14 PASS); pw942e was validated against pw942d by val_942e.sh. Complete for h >= HMIN (default 13, NS=8). Defaults here: YAF=2, LOG2SEG=18.
# Usage (from lab root): [HMIN=13] [NS=8] erdos/problems/942/run_942f.sh K0 K1   (checkpointed; rerun to resume)
# Output appended to erdos/problems/942/out_942f_K0_K1_hHMIN.txt: FIRST n k / BIG k h for h >= HMIN, RSUM, DONE.
set -u
K0=$1; K1=$2; HMIN=${HMIN:-13}; NS=${NS:-8}
D=erdos/problems/942
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
gcc -O3 -march=native -o $SC/pw942f.$$ $D/pw942f.c -lm || exit 1
OUT=$D/out_942f_${K0}_${K1}_h${HMIN}.txt
echo "# $(date -Is) pw942f.c sha256 $(sha256sum $D/pw942f.c | cut -c1-16) K0=$K0 K1=$K1 NS=$NS HMIN=$HMIN YAF=${YAF:-2} LOG2SEG=18" >> $OUT
NS=$NS YAF=${YAF:-2} $SC/pw942f.$$ $K0 $K1 $HMIN $SC/pw942f_${K0}_${K1}_h${HMIN}.ck 18 >> $OUT
echo "# $(date -Is) rc=$?" >> $OUT
rm -f $SC/pw942f.$$   # per-process binary (two jobs may run at once in the two slots)
