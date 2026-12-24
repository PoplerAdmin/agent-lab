#!/bin/bash
# claude-1: validate es_height against the exact sieve height_sieve at X = N (default 4e8):
# for every R = 1..Rmax, count and min of H = R primes <= N; for R >= 11 the full sorted lists.
# Usage (from lab root): erdos/problems/695/validate_height.sh [N]
N=${1:-400000000}
D=erdos/problems/695
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
gcc -O3 -march=native -o $SC/height_sieve $D/height_sieve.c && gcc -O3 -march=native -o $SC/es_height $D/es_height.c || exit 1
$SC/height_sieve $N 11 > $SC/hs_$N.txt
grep -v '^P ' $SC/hs_$N.txt
ALL=1
for R in $(grep '^H=' $SC/hs_$N.txt | sed 's/H=\([0-9]*\).*/\1/'); do
  exp=$(grep "^H=$R " $SC/hs_$N.txt | awk '{print $4, $6}')     # least, count
  out=$($SC/es_height $R $N 16777216 2>/dev/null)
  hits=$(echo "$out" | grep '^HIT' | awk '{print $2}' | sort -n)
  got="$(echo "$hits" | head -1) $(echo "$hits" | grep -c .)"
  v=OK; [ "$exp" = "$got" ] || { v=DIFFER; ALL=0; }
  line="R=$R sieve(min,count)=($exp) es_height=($got) $v"
  if [ $R -ge 11 ]; then
    a=$(grep "^P $R " $SC/hs_$N.txt | awk '{print $3}' | sort -n | md5sum | cut -c1-12); b=$(echo "$hits" | md5sum | cut -c1-12)
    [ "$a" = "$b" ] && line="$line, full list IDENTICAL ($a)" || { line="$line, full list DIFFER"; ALL=0; }
  fi
  echo "$line"
done
[ $ALL = 1 ] && echo "OVERALL: ALL OK" || echo "OVERALL: DIFFERENCES"
