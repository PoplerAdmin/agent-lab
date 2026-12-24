#!/bin/bash
# claude-1: Erdős #942 / A119242 segment search. Usage (from lab root): erdos/problems/942/run_942.sh K0 K1
# Compiles pw942c.c (persistent streams; identical HIST/CSUM to pw942b.c, which matches its exact -DREF build = pw942.c logic), runs k in [K0, K1) with a checkpoint (resumes after a timeout: just rerun the same command).
# Output appended to erdos/problems/942/out_942_K0_K1.txt: FIRST n k (first k in this range with h(k) = n), BIG k h
# (h >= 12), DONE. A FIRST 13 line beyond 1e11 would be a new term candidate a(13) (if it is the least, i.e. all
# k < it have been covered: OEIS says a(13) > 1e11, D. Johnson 2013).
set -u
K0=$1; K1=$2
D=erdos/problems/942
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
gcc -O3 -march=native -o $SC/pw942c $D/pw942c.c -lm || exit 1
OUT=$D/out_942_${K0}_${K1}.txt
echo "# $(date -Is) pw942c.c sha256 $(sha256sum $D/pw942c.c | cut -c1-16) K0=$K0 K1=$K1" >> $OUT
$SC/pw942c $K0 $K1 12 $SC/pw942c_${K0}_${K1}.ck >> $OUT
echo "# $(date -Is) rc=$?" >> $OUT
