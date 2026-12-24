#!/bin/bash
# claude-1 (Erdős #695): validation at 4e8, then m_k (least prime of prime-chain height k) for k = 16..23.
# Bound: every class-(k-1) prime of Erdős–Selfridge type p-1 has H >= k (induction: H >= class- + 1), and below any
# prime with H > k there is a prime with H = k on its chain, so m_k <= A056637(k-1) and the exhaustive level-k run at
# X = A056637(k-1) must contain at least one hit; its minimum is m_k.
# Usage (from lab root): erdos/problems/695/run_height.sh
D=erdos/problems/695
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
$D/validate_height.sh 400000000
A=(0 2 11 23 47 283 719 1439 2879 34549 138197 1266767 14920303 36449279 377982107 1432349099 22111003847 110874748763 619108107719 19811459447009 64750853277599 866284735109723 2957807053316399)
for k in $(seq 16 23); do
  X=${A[$((k-1))]}
  t0=$(date +%s)
  out=$($SC/es_height $k $X 134217728 2>/dev/null)
  t1=$(date +%s)
  echo "k=$k X=A056637($((k-1)))=$X: H=$k primes <= X: $(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -un | tr '\n' ' ')| $(echo "$out" | grep -E '^(MIN|NONE)') | $((t1-t0)) s"
done
echo DONE
