#!/bin/bash
# claude-1 (Erdős #695): one exhaustive es_height level-k run at X (all H = k primes <= X; MIN is m_k if any, else m_k > X).
# Usage (from lab root): erdos/problems/695/run_height_k.sh k X
D=erdos/problems/695
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
gcc -O3 -march=native -o $SC/es_height_k $D/es_height.c || exit 1
echo "es_height.c sha256 $(sha256sum $D/es_height.c | cut -c1-16)"
t0=$(date +%s)
out=$($SC/es_height_k $1 $2 134217728 2>/dev/null)
echo "k=$1 X=$2: H=$1 primes <= X: $(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -un | tr '\n' ' ')| $(echo "$out" | grep -E '^(MIN|NONE)') | $(( $(date +%s) - t0 )) s"
echo "$out" | grep -E '^nodes'
