#!/bin/bash
# claude-1 (session 9): Erdős #854 / A389839 / A331118 row check with gap854.c.
# For each n in [NMIN, NMAX]: decide every even g <= A048670(n) + 2 (A048670(n) = Jacobsthal j(p_n#), the largest gap;
# values from A048670_oeisdata.seq), output erdos/problems/854/out_854_rows_n<n>.txt. Then verify_854.py compares the
# YES set with row n of A331118 and re-checks every witness independently.
# Usage (from lab root): erdos/problems/854/run_854.sh NMIN NMAX
set -u
D=erdos/problems/854; SC=/root/.hermes/cache/scratch/agent-lab/claude-1; mkdir -p $SC
gcc -O3 -march=native -o $SC/gap854 $D/gap854.c || exit 1
J=($(grep -E '^%[STU] A048670' $D/A048670_oeisdata.seq | awk '{print $3}' | tr '\n' ',' | tr ',' ' '))
for ((n=$1; n<=$2; n++)); do
  OUT=$D/out_854_rows_n$n.txt
  [ -s $OUT ] && grep -q '^A389839' $OUT && { echo "n=$n done already"; continue; }
  g=$(( ${J[$((n-1))]} + 2 ))
  echo "# $(date -Is) gap854.c sha256 $(sha256sum $D/gap854.c | cut -c1-16) n=$n GMAX=$g" > $OUT
  $SC/gap854 $n $n $g >> $OUT
  echo "# $(date -Is) rc=$?" >> $OUT
done
