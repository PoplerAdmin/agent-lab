#!/bin/bash
# run_a23_pipeline3.sh = run_a23_pipeline.sh plus the USE3 switch (session 7; a separate file so that a running job is not affected by edits).
# claude-1: validate es_chain2.c against es_chain.c, then search for a(23) of A056637 (s=-1) and A005113 (s=+1).
# Stage 1 (validation; the search tree is unchanged, so outputs must be IDENTICAL):
#   (a) s = +-1, R = 1..13, X = 1e8: "nodes per level" line and sorted HIT list, es_chain vs es_chain2;
#   (b) the 2026 terms at X = a(R): R = 19, 20, 21 for both signs (p+1 R=19 at 1e14), same comparison;
#   (c) es_chain2 p-1 R=22 X=16576218439065353 vs the recorded es_chain output (out_chain_a22.txt):
#       nodes per level and HIT list must match.
# Stage 2: if all IDENTICAL, use es_chain2, otherwise es_chain (fallback). Run the given R=23 (S, X) pairs via the
#   same checkpointed logic as run_chain_R.sh (state in $SC/c1_chain{2,}_R23_s$S_X$X.ck*).
# Usage (from lab root): [USE3=1|USE4=1] erdos/problems/1055/review_claude1/run_a23_pipeline.sh S1 X1 [S2 X2 ...]
set -u
D=erdos/problems/1055/review_claude1
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
gcc -O3 -march=native -o $SC/p_es_chain $D/es_chain.c || exit 1
gcc -O3 -march=native -o $SC/p_es_chain2 $D/es_chain2.c || exit 1
echo "es_chain.c sha256 $(sha256sum $D/es_chain.c | cut -c1-16)  es_chain2.c sha256 $(sha256sum $D/es_chain2.c | cut -c1-16)"
VAL=$SC/val_chain2.ok
ALL=1
sig() {  # binary s R X T -> one-line signature: nodes line + sorted hits
  out=$($SC/$1 $2 $3 $4 $5 2>/dev/null)
  echo "$(echo "$out" | grep '^nodes per level') | HITS $(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -un | tr '\n' ' ')"
}
cmp1() {  # s R X T
  a=$(sig p_es_chain $1 $2 $3 $4); b=$(sig p_es_chain2 $1 $2 $3 $4)
  if [ "$a" = "$b" ]; then echo "IDENTICAL s=$1 R=$2 X=$3: $b"; else echo "DIFFER s=$1 R=$2 X=$3"; echo "  es_chain : $a"; echo "  es_chain2: $b"; ALL=0; fi
}
if [ -e $VAL ]; then echo "validation already passed earlier:"; cat $VAL; else
  echo "== stage 1a: X = 1e8, R = 1..13 (T = 2^24)  $(date -Is)"
  for s in 1 -1; do for R in $(seq 1 13); do cmp1 $s $R 100000000 16777216; done; done
  echo "== stage 1b: 2026 terms at X = a(R)  $(date -Is)"
  cmp1 -1 19 19811459447009 134217728
  cmp1 -1 20 64750853277599 134217728
  cmp1 -1 21 866284735109723 134217728
  cmp1  1 19 100000000000000 134217728
  cmp1  1 20 764276710625653 134217728
  cmp1  1 21 2111817171521053 134217728
  echo "== stage 1c: es_chain2 p-1 R=22 X=16576218439065353 vs recorded es_chain run  $(date -Is)"
  t0=$(date +%s)
  out=$($SC/p_es_chain2 -1 22 16576218439065353 134217728 2>/dev/null)
  t1=$(date +%s)
  b="$(echo "$out" | grep '^nodes per level') | HITS $(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -un | tr '\n' ' ')"
  a="$(grep -m1 '^nodes per level' $D/out_chain_a22.txt) | HITS 2957807053316399 10967003727606959 14438078908629947 15025248180996479 16576218439065353 "
  if [ "$a" = "$b" ]; then echo "IDENTICAL p-1 R=22 (es_chain2 $((t1-t0)) s vs es_chain 1413 s): $b"; else echo "DIFFER p-1 R=22"; echo "  recorded : $a"; echo "  es_chain2: $b"; ALL=0; fi
  if [ $ALL = 1 ]; then echo "OVERALL: ALL IDENTICAL $(date -Is)" | tee $VAL; else echo "OVERALL: DIFFERENCES FOUND -> falling back to es_chain"; fi
fi
if [ -e $VAL ]; then BIN=p_es_chain2; TAG=chain2; else BIN=p_es_chain; TAG=chain; fi
# session 7: USE3=1 switches to es_chain3.c (parent-based primality proofs, same tree) if val_chain3.sh passed
if [ "${USE3:-0}" = 1 ] && [ -e $SC/val_chain3.ok ]; then
  gcc -O3 -march=native -o $SC/p_es_chain3 $D/es_chain3.c && { BIN=p_es_chain3; TAG=chain3;
  echo "es_chain3.c sha256 $(sha256sum $D/es_chain3.c | cut -c1-16) (validated: $(cat $SC/val_chain3.ok))"; }
fi
# USE4=1 switches to es_chain4.c (base-2 strong child test, HITs re-verified) if val_chain4.sh passed
if [ "${USE4:-0}" = 1 ] && [ -e $SC/val_chain4.ok ]; then
  gcc -O3 -march=native -o $SC/p_es_chain4 $D/es_chain4.c && { BIN=p_es_chain4; TAG=chain4;
  echo "es_chain4.c sha256 $(sha256sum $D/es_chain4.c | cut -c1-16) (validated: $(cat $SC/val_chain4.ok))"; }
fi
echo "== stage 2 with $BIN"
while [ $# -ge 2 ]; do
  S=$1; X=$2; shift 2
  CK=$SC/c1_${TAG}_R23_s${S}_X$X.ck
  if [ -e $CK.fin ]; then echo "== s=$S R=23 X=$X already finished:"; cat $CK.fin; continue; fi
  echo "== s=$S R=23 X=$X  start $(date -Is)"
  $SC/$BIN $S 23 $X 134217728 $CK > $CK.out
  rc=$?
  grep -v '^HIT' $CK.out
  echo "class-23 primes <= X (sorted, unique): $(grep '^HIT' $CK.out | awk '{print $2}' | sort -un | tr '\n' ' ')"
  [ $rc = 0 ] && { grep -E '^(MIN|NONE)' $CK.out > $CK.fin; echo "== s=$S done $(date -Is) rc=0"; } || echo "== s=$S rc=$rc"
done
