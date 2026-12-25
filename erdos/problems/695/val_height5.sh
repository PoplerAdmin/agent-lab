#!/bin/bash
# claude-1 (2026-12-25 session 14): validate es_height5.c (es_height4 + bounded class check, see its header) against the
# validated es_height4.c. Production builds; the full stdout except the "time" line (node counts, HIT/SPURIOUS lines,
# child-test statistics, MIN/NONE) must be IDENTICAL:
#   0. classtest: class_int_le(n, j) == min(class_int(n), j+1) on 2e6 random n;
#   1. val_height4's cases: R = 1..13 at X = 1e8 (T = 2^24); k = 16..23 at X = m_k-ish values (T = 2^27);
#   2. factoring paths: R = 1..13 at 1e8 and k = 17..20 with T = 65536 (most multipliers then go through trial
#      division / rho instead of the table).
# On success writes $SC/val_height5.ok (used by run_stage25b.sh part B).
# Usage (from lab root): erdos/problems/695/val_height5.sh > erdos/problems/695/out_val_height5.txt  (~1 h; run-job)
set -u
D=erdos/problems/695
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
gcc -O3 -march=native -DCKL=5 -o $SC/vh_es_height4 $D/es_height4.c || exit 1
gcc -O3 -march=native -DCKL=5 -o $SC/vh_es_height5 $D/es_height5.c || exit 1
echo "es_height5.c sha256 $(sha256sum $D/es_height5.c | cut -c1-16)  es_height4.c sha256 $(sha256sum $D/es_height4.c | cut -c1-16)  $(date -Is)"
ALL=1
echo "== stage 0: classtest"
$SC/vh_es_height5 classtest 2000000 | tail -2
$SC/vh_es_height5 classtest 2000000 | grep -q "CLASSTEST PASS" || ALL=0
ident() {  # R X T
  t0=$(date +%s); a=$($SC/vh_es_height4 $1 $2 $3 2>/dev/null | grep -v '^time'); t1=$(date +%s)
  b=$($SC/vh_es_height5 $1 $2 $3 2>/dev/null | grep -v '^time'); t2=$(date +%s)
  if [ -n "$a" ] && [ "$a" = "$b" ]; then echo "IDENTICAL R=$1 X=$2 T=$3 (es_height4 $((t1-t0)) s, es_height5 $((t2-t1)) s): $(echo "$b" | grep '^nodes' | cut -c1-80)"
  else echo "DIFFER R=$1 X=$2 T=$3"; diff <(echo "$a") <(echo "$b") | head -5; ALL=0; fi
}
echo "== stage 1: val_height4 cases  $(date -Is)"
for R in $(seq 1 13); do ident $R 100000000 16777216; done
k=16
for X in 1432349099 22111003847 110874748763 619108107719 19811459447009 64750853277599 866284735109723 2957807053316399; do
  ident $k $X 134217728; k=$((k+1)); done
echo "== stage 2: factoring paths (T = 65536)  $(date -Is)"
for R in $(seq 1 13); do ident $R 100000000 65536; done
k=17
for X in 22111003847 110874748763 619108107719 19811459447009; do ident $k $X 65536; k=$((k+1)); done
if [ $ALL = 1 ]; then echo "OVERALL: ALL OK (es_height5 sha256 $(sha256sum $D/es_height5.c | cut -c1-16)) $(date -Is)" | tee $SC/val_height5.ok
else echo "OVERALL: FAILURES $(date -Is)"; rm -f $SC/val_height5.ok; exit 1; fi
