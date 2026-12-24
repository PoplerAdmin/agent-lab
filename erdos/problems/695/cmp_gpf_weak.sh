#!/bin/bash
# claude-1 (2026-12-24): compare es_gpf.c (residue-DP pruning) with gpf_weak.c (trivial 2^steps budget, separate code)
# on full level-R HIT lists. Usage (from lab root): erdos/problems/695/cmp_gpf_weak.sh "R1:X1 R2:X2 ..."
set -u
D=erdos/problems/695
T=$(mktemp -d /root/.hermes/cache/scratch/agent-lab/claude-1/gpfweak.XXXX)
gcc -O3 -march=native -o $T/es_gpf $D/es_gpf.c || exit 1
gcc -O3 -march=native -o $T/gpf_weak $D/gpf_weak.c || exit 1
echo "es_gpf.c sha256 $(sha256sum $D/es_gpf.c | cut -c1-16)  gpf_weak.c sha256 $(sha256sum $D/gpf_weak.c | cut -c1-16)"
for pair in $1; do
  R=${pair%%:*}; X=${pair##*:}
  t0=$(date +%s); $T/gpf_weak $R $X > $T/w.txt; t1=$(date +%s)
  $T/es_gpf $R $X 16777216 2>/dev/null > $T/e.txt
  grep '^HIT' $T/w.txt | awk '{print $2}' | sort -n > $T/wh.txt; grep '^HIT' $T/e.txt | awk '{print $2}' | sort -n > $T/eh.txt
  cmp -s $T/wh.txt $T/eh.txt && v=IDENTICAL || v=DIFFER
  echo "R=$R X=$X: gpf_weak $(grep -E '^(MIN|NONE)' $T/w.txt) [$((t1-t0)) s] | es_gpf $(grep -E '^(MIN|NONE)' $T/e.txt) | lists ($(wc -l < $T/eh.txt) primes) $v"
done
rm -rf $T
