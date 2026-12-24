#!/bin/bash
# claude-1 (2026-12-24 session 7): validate es_chain4.c (child test = one base-2 strong test; HITs re-verified; see
# its header) against the es_chain2 signatures recorded in out_val_chain2.txt (themselves identical to es_chain.c).
#   0. selftest: the base-2 test never rejects a prime (random c*q-s and structured composites; also re-checks the
#      es_chain3 parent proofs);
#   1. EXACT build (-DEXACT: every base-2 pass confirmed by 7-base MR, so the tree must be es_chain2's): signatures
#      (node counts + sorted HITs) IDENTICAL to the recorded ones for 1a (s=+-1, R=1..13, X=1e8), 1b (R=19..21 at the
#      2026 terms) and 1c (p-1 R=22 at 1.66e16);
#   2. production build: sorted HIT lists IDENTICAL to the recorded ones and node counts >= per level (spurious
#      pseudoprime nodes may only ADD nodes) for 1a and 1b.
# On success writes $SC/val_chain4.ok (used by run_a23_pipeline3.sh USE4=1).
# Usage (from lab root): erdos/problems/1055/review_claude1/val_chain4.sh > .../out_val_chain4.txt  (~30 min; run-job)
set -u
D=erdos/problems/1055/review_claude1
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
gcc -O3 -march=native -o $SC/p_es_chain4 $D/es_chain4.c || exit 1
gcc -O3 -march=native -DEXACT -o $SC/p_es_chain4x $D/es_chain4.c || exit 1
echo "es_chain4.c sha256 $(sha256sum $D/es_chain4.c | cut -c1-16)  reference: out_val_chain2.txt  $(date -Is)"
REF=$D/out_val_chain2.txt
ALL=1
echo "== stage 0: selftest"
$SC/p_es_chain4 selftest 3000000 11 20000000 || ALL=0
run() { out=$($SC/$1 $2 $3 $4 $5 2>/dev/null)
  echo "$(echo "$out" | grep '^nodes per level') | HITS $(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -un | tr '\n' ' ')"
  echo "$out" | grep -E '^(child test|SPURIOUS)' | head -3 >&2; }
refsig() { grep -m1 "^IDENTICAL s=$1 R=$2 X=$3: " $REF | sed "s/^IDENTICAL s=$1 R=$2 X=$3: //"; }
cmpx() {  # EXACT build: s R X T
  ref=$(refsig $1 $2 $3); t0=$(date +%s); b=$(run p_es_chain4x $1 $2 $3 $4 2>/dev/null); t1=$(date +%s)
  if [ -n "$ref" ] && [ "$ref" = "$b" ]; then echo "IDENTICAL(EXACT) s=$1 R=$2 X=$3 ($((t1-t0)) s): $(echo "$b" | cut -c1-120)"
  else echo "DIFFER(EXACT) s=$1 R=$2 X=$3"; echo "  es_chain2 (recorded): $ref"; echo "  es_chain4 EXACT     : $b"; ALL=0; fi
}
cmpp() {  # production build: HITs identical, node counts >= per level
  ref=$(refsig $1 $2 $3); t0=$(date +%s); b=$(run p_es_chain4 $1 $2 $3 $4 2>$SC/val4_stderr.txt); t1=$(date +%s)
  rh=${ref#*| HITS }; bh=${b#*| HITS }
  rn=$(echo "${ref%% | HITS*}" | sed 's/nodes per level: //'); bn=$(echo "${b%% | HITS*}" | sed 's/nodes per level: //')
  ge=$(python3 -c "import sys; a=list(map(int,'$rn'.split())); b=list(map(int,'$bn'.split())); print('GE' if len(a)==len(b) and all(y>=x for x,y in zip(a,b)) else 'NOTGE', sum(b)-sum(a))")
  if [ -n "$ref" ] && [ "$rh" = "$bh" ] && [ "${ge%% *}" = GE ]; then
    echo "HITS-IDENTICAL(prod) s=$1 R=$2 X=$3 ($((t1-t0)) s), extra spurious nodes ${ge#* }; $(cat $SC/val4_stderr.txt | head -1)"
  else echo "DIFFER(prod) s=$1 R=$2 X=$3 [$ge]"; echo "  recorded: $ref"; echo "  prod    : $b"; ALL=0; fi
}
echo "== stage 1a (EXACT): X = 1e8, R = 1..13 (T = 2^24)  $(date -Is)"
for s in 1 -1; do for R in $(seq 1 13); do cmpx $s $R 100000000 16777216; done; done
echo "== stage 1b (EXACT): 2026 terms  $(date -Is)"
for a in "-1 19 19811459447009" "-1 20 64750853277599" "-1 21 866284735109723" "1 19 100000000000000" "1 20 764276710625653" "1 21 2111817171521053"; do
  cmpx $a 134217728; done
echo "== stage 1c (EXACT): p-1 R=22 X=16576218439065353  $(date -Is)"
ref=$(grep -m1 "^IDENTICAL p-1 R=22 " $REF | sed 's/^IDENTICAL p-1 R=22 ([^)]*): //')
t0=$(date +%s); b=$(run p_es_chain4x -1 22 16576218439065353 134217728 2>/dev/null); t1=$(date +%s)
if [ -n "$ref" ] && [ "$ref" = "$b" ]; then echo "IDENTICAL(EXACT) p-1 R=22 ($((t1-t0)) s): $(echo "$b" | cut -c1-120)"
else echo "DIFFER(EXACT) p-1 R=22"; echo "  recorded : $ref"; echo "  es_chain4: $b"; ALL=0; fi
echo "== stage 2a (production): X = 1e8, R = 1..13  $(date -Is)"
for s in 1 -1; do for R in $(seq 1 13); do cmpp $s $R 100000000 16777216; done; done
echo "== stage 2b (production): 2026 terms  $(date -Is)"
for a in "-1 19 19811459447009" "-1 20 64750853277599" "-1 21 866284735109723" "1 19 100000000000000" "1 20 764276710625653" "1 21 2111817171521053"; do
  cmpp $a 134217728; done
if [ $ALL = 1 ]; then echo "OVERALL: ALL OK (es_chain4 sha256 $(sha256sum $D/es_chain4.c | cut -c1-16)) $(date -Is)" | tee $SC/val_chain4.ok
else echo "OVERALL: DIFFERENCES FOUND $(date -Is)"; rm -f $SC/val_chain4.ok; exit 1; fi
