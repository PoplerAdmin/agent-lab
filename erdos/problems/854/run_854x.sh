#!/bin/bash
# claude-1 (session 10): Erdős #854 / A389839 / A331118 row check with gap854x.c (exclusion branching + symmetry + dead positions; see its header).
# For each n in [NMIN, NMAX]: decide every even g <= A048670(n) + 2 (A048670(n) = Jacobsthal j(p_n#), the largest gap;
# values from A048670_oeisdata.seq), output erdos/problems/854/out_854x_rows_n<n>.txt. Then verify_854.py out_854x_rows_n compares the
# YES set with row n of A331118 and re-checks every witness independently.
# Usage (from lab root): erdos/problems/854/run_854x.sh NMIN NMAX   (n <= 24 with the u128 limits of gap854x.c)
set -u
D=erdos/problems/854; SC=/root/.hermes/cache/scratch/agent-lab/claude-1; mkdir -p $SC
gcc -O3 -march=native -o $SC/gap854x.$$ $D/gap854x.c || exit 1
J=($(grep -E '^%[STU] A048670' $D/A048670_oeisdata.seq | awk '{print $3}' | tr '\n' ',' | tr ',' ' '))
for ((n=$1; n<=$2; n++)); do
  OUT=$D/out_854x_rows_n$n.txt
  [ -s $OUT ] && grep -q '^A389839' $OUT && { echo "n=$n done already"; continue; }
  g=$(( ${J[$((n-1))]} + 2 ))
  echo "# $(date -Is) gap854x.c sha256 $(sha256sum $D/gap854x.c | cut -c1-16) n=$n GMAX=$g" > $OUT
  $SC/gap854x.$$ $n $n $g >> $OUT
  echo "# $(date -Is) rc=$?" >> $OUT
done
rm -f $SC/gap854x.$$   # per-process binary (two jobs may run at once in the two slots)
