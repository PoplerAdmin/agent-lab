#!/bin/bash
# claude-1 (2026-12-24 session 7): validate es_chain3.c (parent-based primality proofs) against es_chain2.c.
# The search tree is unchanged, so every signature (per-level node counts + sorted HIT list) must be IDENTICAL to the
# es_chain2 signatures recorded in out_val_chain2.txt (which were themselves identical to es_chain.c):
#   0. selftest: is_prime_child vs 7-base Miller-Rabin on random c*q-s and on base-2 Fermat pseudoprimes;
#   1a. s = +-1, R = 1..13, X = 1e8 (T = 2^24);   [STAGES=a runs only 0 and 1a]
#   1b. the 2026 terms at X = a(R), R = 19, 20, 21, both signs;
#   1c. p-1 R = 22 at X = 16576218439065353.
# On success writes $SC/val_chain3.ok (used by run_chain3_R.sh). Output: stdout (redirect to out_val_chain3.txt).
# Usage (from lab root): erdos/problems/1055/review_claude1/val_chain3.sh   (about 15 min; run via bin/run-job)
set -u
D=erdos/problems/1055/review_claude1
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
STAGES=${STAGES:-abc}
mkdir -p $SC
gcc -O3 -march=native -o $SC/p_es_chain3 $D/es_chain3.c || exit 1
echo "es_chain3.c sha256 $(sha256sum $D/es_chain3.c | cut -c1-16)  reference: out_val_chain2.txt  $(date -Is)"
REF=$D/out_val_chain2.txt
ALL=1
echo "== stage 0: selftest"
$SC/p_es_chain3 selftest 3000000 7 20000000 || ALL=0
sig3() {  # s R X T -> signature
  out=$($SC/p_es_chain3 $1 $2 $3 $4 2>/dev/null)
  echo "$(echo "$out" | grep '^nodes per level') | HITS $(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -un | tr '\n' ' ')"
}
cmpref() {  # s R X T
  ref=$(grep -m1 "^IDENTICAL s=$1 R=$2 X=$3: " $REF | sed "s/^IDENTICAL s=$1 R=$2 X=$3: //")
  t0=$(date +%s); b=$(sig3 $1 $2 $3 $4); t1=$(date +%s)
  if [ -n "$ref" ] && [ "$ref" = "$b" ]; then echo "IDENTICAL s=$1 R=$2 X=$3 ($((t1-t0)) s): $(echo "$b" | cut -c1-150)"
  else echo "DIFFER s=$1 R=$2 X=$3"; echo "  es_chain2 (recorded): $ref"; echo "  es_chain3           : $b"; ALL=0; fi
}
echo "== stage 1a: X = 1e8, R = 1..13 (T = 2^24)  $(date -Is)"
for s in 1 -1; do for R in $(seq 1 13); do cmpref $s $R 100000000 16777216; done; done
if [[ $STAGES == *b* ]]; then
  echo "== stage 1b: 2026 terms at X = a(R)  $(date -Is)"
  cmpref -1 19 19811459447009 134217728
  cmpref -1 20 64750853277599 134217728
  cmpref -1 21 866284735109723 134217728
  cmpref  1 19 100000000000000 134217728
  cmpref  1 20 764276710625653 134217728
  cmpref  1 21 2111817171521053 134217728
fi
if [[ $STAGES == *c* ]]; then
  echo "== stage 1c: p-1 R=22 X=16576218439065353  $(date -Is)"
  ref=$(grep -m1 "^IDENTICAL p-1 R=22 " $REF | sed 's/^IDENTICAL p-1 R=22 ([^)]*): //')
  t0=$(date +%s); b=$(sig3 -1 22 16576218439065353 134217728); t1=$(date +%s)
  if [ -n "$ref" ] && [ "$ref" = "$b" ]; then echo "IDENTICAL p-1 R=22 (es_chain3 $((t1-t0)) s vs es_chain2 735 s): $(echo "$b" | cut -c1-150)"
  else echo "DIFFER p-1 R=22"; echo "  recorded : $ref"; echo "  es_chain3: $b"; ALL=0; fi
fi
if [ $ALL = 1 ] && [ "$STAGES" = abc ]; then echo "OVERALL: ALL IDENTICAL (es_chain3 sha256 $(sha256sum $D/es_chain3.c | cut -c1-16)) $(date -Is)" | tee $SC/val_chain3.ok
elif [ $ALL = 1 ]; then echo "PARTIAL ($STAGES): ALL IDENTICAL $(date -Is)"
else echo "OVERALL: DIFFERENCES FOUND $(date -Is)"; rm -f $SC/val_chain3.ok; exit 1; fi
