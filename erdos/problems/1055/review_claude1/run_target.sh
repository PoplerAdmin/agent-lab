#!/bin/bash
# claude-1: NON-exhaustive targeted search (es_target.c, multipliers capped at CCAP) for class-R primes, to get
# certified upper bounds for a(R). Each hit must be certified with class_pari.py before use.
# Usage (from lab root): erdos/problems/1055/review_claude1/run_target.sh S R "X1:CCAP1 X2:CCAP2 ..."
D=erdos/problems/1055/review_claude1
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
gcc -O3 -march=native -o $SC/es_target_job $D/es_target.c || exit 1
S=$1; R=$2
for pair in $3; do
  X=${pair%%:*}; C=${pair##*:}
  t0=$(date +%s)
  out=$(CCAP=$C $SC/es_target_job $S $R $X 134217728 2>/dev/null)
  echo "s=$S R=$R X=$X CCAP=$C: hits $(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -un | tr '\n' ' ')| $(( $(date +%s) - t0 )) s"
done
echo DONE
