#!/bin/bash
# claude-1: fill the minimality gap left by es_seg (A005113(1..12), A056637(1..14)) and run_chain_min.sh (R = 19..21):
# es_chain at X = a(R) must give exactly {a(R)} for A005113(13..18) and A056637(15..18). Values from the OEIS b-files
# as typed in class_pari.py. Usage (from lab root): [PART=1|2] erdos/problems/1055/review_claude1/run_chain_min_mid.sh (no PART: all;
# PART=1 and PART=2 split it into two runs under 60 s each)
set -u
D=erdos/problems/1055/review_claude1
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
gcc -O3 -march=native -o $SC/p_es_chain $D/es_chain.c || exit 1
echo "es_chain.c sha256 $(sha256sum $D/es_chain.c | cut -c1-16)"
run() {  # s R X(=a(R))
  out=$($SC/p_es_chain $1 $2 $3 134217728 2>/dev/null)
  hits=$(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -un | tr '\n' ' ')
  v=FAIL; [ "$hits" = "$3 " ] && v=OK
  echo "s=$1 R=$2 X=$3: class-R primes <= X = { $hits} $v | $(echo "$out" | grep -E '^primality|^time' | tr '\n' ' ')"
}
if [ "${PART:-1}" = 1 ]; then
run 1 13 545587687; run 1 14 1704961513; run 1 15 23869461181; run 1 16 288310406533; run 1 17 1833174628057
run 1 18 3666349256113
run -1 15 1432349099; run -1 16 22111003847
fi
if [ "${PART:-2}" = 2 ]; then run -1 17 110874748763; run -1 18 619108107719; fi
echo DONE
