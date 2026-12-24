#!/bin/bash
# claude-1 (2026-12-24): validate es_gpf.c against the brute-force sieve gpf_brute.c at X = L (default 2e8).
# For every level R in LEVELS: the number of level-R primes <= L must agree; for R in LISTS the sorted lists must be
# identical. About 1.5 min of CPU in total with the defaults (gpf_brute needs 5 bytes per integer: 1 GB at 2e8).
# Usage (from lab root): [LEVELS=".." LISTS=".." TT=..] erdos/problems/695/validate_gpf.sh [L]
# (run in parts so that each part stays under ~60 s interactively; see out_validate_gpf.txt)
set -u
D=erdos/problems/695
L=${1:-200000000}
LEVELS=${LEVELS-"2 3 4 5 6 7 8 9 10 11 12 13 14 15"}
LISTS=${LISTS-"9 10 11 12 13 14"}
TT=${TT:-16777216}   # es_gpf table size T (small TT exercises the trial-division branch of smooth_le)
T=$(mktemp -d /root/.hermes/cache/scratch/agent-lab/claude-1/gpfval.XXXX)
gcc -O3 -march=native -o $T/es_gpf $D/es_gpf.c || exit 1
gcc -O3 -march=native -o $T/gpf_brute $D/gpf_brute.c || exit 1
echo "es_gpf.c sha256 $(sha256sum $D/es_gpf.c | cut -c1-16)  gpf_brute.c sha256 $(sha256sum $D/gpf_brute.c | cut -c1-16)  L=$L TT=$TT LEVELS=($LEVELS) LISTS=($LISTS)"
$T/gpf_brute $L > $T/brute.txt
ALL=1
for R in $LEVELS; do
  b=$(grep "^level $R:" $T/brute.txt | awk '{print $3}'); b=${b:-0}
  $T/es_gpf $R $L $TT 2>/dev/null | grep '^HIT' | awk '{print $2}' | sort -n > $T/e$R.txt
  e=$(wc -l < $T/e$R.txt); u=$(sort -un $T/e$R.txt | wc -l)
  if [ "$b" = "$e" ] && [ "$e" = "$u" ]; then st=OK; else st=DIFF; ALL=0; fi
  echo "level $R: brute $b, es_gpf $e (unique $u) $st"
done
for R in $LISTS; do
  $T/gpf_brute $L $R | grep '^LIST' | awk '{print $2}' | sort -n > $T/b$R.txt
  if cmp -s $T/b$R.txt $T/e$R.txt; then echo "level $R: full list IDENTICAL ($(wc -l < $T/b$R.txt) primes)"
  else echo "level $R: full list DIFFERS"; ALL=0; fi
done
[ $ALL = 1 ] && echo "OVERALL: PASS" || echo "OVERALL: FAIL"
rm -rf $T
