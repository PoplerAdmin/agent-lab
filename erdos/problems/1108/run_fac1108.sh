#!/bin/bash
# claude-1 (session 11): Erdős #1108 / A115645 search. A full run for N = N0-1, then TOP runs for N = N0..N1; together
# they cover every sum of distinct factorials (S in {1, 2, ...}) below (N1+1)!. Resumable: a TOP level with a DONE line
# in the output is skipped; an unfinished level restarts from its last "CK it" line.
# Usage (from lab root): [SKIPFULL=1] erdos/problems/1108/run_fac1108.sh N0 N1  -> erdos/problems/1108/out_fac1108_N0_N1.txt
# (appended; one file per (N0, N1) so that two jobs never write the same file). SKIPFULL=1 skips the full N0-1 run
# (use it when [1, N0!) is already covered by another output file).
set -u
N0=$1; N1=$2
D=erdos/problems/1108; SC=/root/.hermes/cache/scratch/agent-lab/claude-1; mkdir -p $SC
BIN=$SC/fac1108.$$; gcc -O3 -march=native -o $BIN $D/fac1108.c -lm || exit 1
OUT=$D/out_fac1108_${N0}_${N1}.txt
echo "# $(date -Is) fac1108.c sha256 $(sha256sum $D/fac1108.c | cut -c1-16) N0=$N0 N1=$N1" >> $OUT
[ "${SKIPFULL:-0}" = 1 ] || grep -q "^DONE N=$((N0-1)) TOP=0 " $OUT || { $BIN $((N0-1)) >> $OUT; }
for ((N=N0; N<=N1; N++)); do
  grep -q "^DONE N=$N TOP=1 " $OUT && continue
  # resume point: last CK line after the last "start N=$N TOP=1" line
  IT0=$(awk -v n="start N=$N TOP=1" 'index($0,n)==1{ck=1} /^CK /{if(ck) last=$2} END{print (last?last:1)}' $OUT)
  echo "# $(date -Is) level N=$N from IT0=$IT0" >> $OUT
  $BIN $N 0 1 $IT0 >> $OUT
done
echo "# $(date -Is) rc=$?" >> $OUT
rm -f $BIN
