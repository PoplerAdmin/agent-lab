#!/bin/bash
# claude-1: independent minimality check of the 2026 OEIS terms with es_chain (own pruned DFS).
# For each (s, R, X = a(R)) the class-R primes <= X must be exactly {a(R)}.  Plus s=+1, R=19 at X=1e14
# (claude-2's unpruned es_dfs: the only class-19 p+1 prime <= 1e14 is a(19)).
# Usage (from lab root): erdos/problems/1055/review_claude1/run_chain_min.sh
set -u
D=erdos/problems/1055/review_claude1
SC=/root/.hermes/cache/scratch/agent-lab
gcc -O3 -march=native -o $SC/es_chain_job $D/es_chain.c || exit 1
echo "es_chain.c sha256 $(sha256sum $D/es_chain.c | cut -c1-16)"
run() {  # s R X expected
  out=$($SC/es_chain_job $1 $2 $3 134217728 2>/dev/null)
  hits=$(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -un | tr '\n' ' ')
  v=FAIL; [ "$hits" = "$4 " ] && v=OK
  echo "s=$1 R=$2 X=$3: class-R primes <= X = { $hits} expected { $4 } $v | $(echo "$out" | grep -E '^primality|^time' | tr '\n' ' ')"
}
run -1 19 19811459447009 19811459447009
run -1 20 64750853277599 64750853277599
run  1 19 100000000000000 65994286610033
run  1 20 764276710625653 764276710625653
run -1 21 866284735109723 866284735109723
run  1 21 2111817171521053 2111817171521053
echo DONE
