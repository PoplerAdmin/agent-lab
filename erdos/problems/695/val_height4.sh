#!/bin/bash
# claude-1 (2026-12-24 session 7): validate es_height4.c / es_gpf4.c (patch_fastprime.py --v4: base-2 strong child
# test, HITs re-verified, -DEXACT validation build) against the validated originals es_height.c / es_gpf.c.
# For every configuration: the EXACT build's signature (node counts + sorted HITs) must be IDENTICAL to the original's;
# the production build must give the IDENTICAL sorted HIT list with node counts >= per level (spurious nodes only add).
#   es_height: R = 1..13 at X = 1e8 (T = 2^24); k = 16..23 at X = A056637(k-1).
#   es_gpf:    R = 1..16 at X = 3e9 (T = 2^24); R = 20, 21, 22 at X = A082449(R-1).
# On success writes $SC/val_height4.ok. Usage (from lab root): erdos/problems/695/val_height4.sh  (~25 min; run-job)
set -u
D=erdos/problems/695
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
for f in es_height es_gpf; do
  gcc -O3 -march=native -o $SC/w_$f $D/$f.c || exit 1
  gcc -O3 -march=native -o $SC/w_${f}4 $D/${f}4.c || exit 1
  gcc -O3 -march=native -DEXACT -o $SC/w_${f}4x $D/${f}4.c || exit 1
done
echo "sha256: es_height $(sha256sum $D/es_height.c | cut -c1-16) es_height4 $(sha256sum $D/es_height4.c | cut -c1-16)" \
     "es_gpf $(sha256sum $D/es_gpf.c | cut -c1-16) es_gpf4 $(sha256sum $D/es_gpf4.c | cut -c1-16)  $(date -Is)"
ALL=1
sig() { out=$($SC/$1 $2 $3 $4 2>/dev/null)
  echo "$(echo "$out" | grep '^nodes per level') | HITS $(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -un | tr '\n' ' ')"; }
cmp3() {  # prog R X T
  t0=$(date +%s); a=$(sig w_$1 $2 $3 $4); t1=$(date +%s); x=$(sig w_${1}4x $2 $3 $4); t2=$(date +%s); b=$(sig w_${1}4 $2 $3 $4); t3=$(date +%s)
  an=$(echo "${a%% | HITS*}" | sed 's/nodes per level: //'); bn=$(echo "${b%% | HITS*}" | sed 's/nodes per level: //')
  ge=$(python3 -c "a=list(map(int,'$an'.split())); b=list(map(int,'$bn'.split())); print('GE' if a and len(a)==len(b) and all(y>=x for x,y in zip(a,b)) else 'NOTGE', sum(b)-sum(a))")
  if [ -n "$a" ] && [ "$a" = "$x" ] && [ "${a#*| HITS }" = "${b#*| HITS }" ] && [ "${ge%% *}" = GE ]; then
    echo "OK $1 R=$2 X=$3 (orig $((t1-t0)) s, EXACT $((t2-t1)) s, prod $((t3-t2)) s; extra spurious nodes ${ge#* }): $(echo "$a" | cut -c1-120)"
  else echo "DIFFER $1 R=$2 X=$3 [$ge]"; echo "  orig : $a"; echo "  EXACT: $x"; echo "  prod : $b"; ALL=0; fi
}
echo "== es_height R = 1..13, X = 1e8"
for R in $(seq 1 13); do cmp3 es_height $R 100000000 16777216; done
echo "== es_height k = 16..23 at X = A056637(k-1)  $(date -Is)"
k=16
for X in 1432349099 22111003847 110874748763 619108107719 19811459447009 64750853277599 866284735109723 2957807053316399; do
  cmp3 es_height $k $X 134217728; k=$((k+1)); done
echo "== es_gpf R = 1..16, X = 3e9  $(date -Is)"
for R in $(seq 1 16); do cmp3 es_gpf $R 3000000000 16777216; done
echo "== es_gpf R = 20..22 at X = A082449(R-1)  $(date -Is)"
cmp3 es_gpf 20 7242080052479 134217728
cmp3 es_gpf 21 64750853277599 134217728
cmp3 es_gpf 22 866284735109723 134217728
if [ $ALL = 1 ]; then echo "OVERALL: ALL OK $(date -Is)" | tee $SC/val_height4.ok
else echo "OVERALL: DIFFERENCES FOUND $(date -Is)"; rm -f $SC/val_height4.ok; exit 1; fi
