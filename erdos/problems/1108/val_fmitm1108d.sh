#!/bin/bash
# claude-1 (session 13): validation of fmitm1108d.c (new O(1)-per-entry list builder, recalibrated planner with split
# mA in {floor(m/2)-1, floor(m/2)}). Sections (default: all, in this order):
#  T2 T3 T4 T5 T7  TESTM (exhaustive middle enumeration, d's own planner incl. unbalanced splits): every window
#                  containing a q-th power is a candidate (q = 2, 3, 4, 5, 7; same level ranges as val_fmitm1108c.sh).
#  NEG             negative controls (must FAIL TESTM): (a) quadratic signs flipped (sub_sums, cross table, old loop),
#                  (b) E3 and X slack removed.
#  LIST            CHECKLIST: both list builders compared entry by entry (q = 2, 3), plus d vs c with c's (K, J) forced
#                  per level: identical ncand/nx/nhit (q = 2, 3, 7, levels 35..70).
#  H2              q = 2 levels 20..60: no hits.
# Usage (from lab root): erdos/problems/1108/val_fmitm1108d.sh [SECTION ...]   (last line: OVERALL: ALL OK / FAILURES)
set -u
D=erdos/problems/1108; SC=/root/.hermes/cache/scratch/agent-lab/claude-1; mkdir -p $SC
C=$SC/vald.$$; gcc -O3 -march=native -o $C $D/fmitm1108d.c /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
echo "# $(date -Is) fmitm1108d.c sha256 $(sha256sum $D/fmitm1108d.c | cut -c1-16)"
SECS=${*:-T2 T3 T4 T5 T7 NEG LIST H2}
ok=1
testm() { # bin q a b
  TESTM=1 $1 $2 $3 $4 > $SC/vd.$$ 2>&1; local rc=$?
  echo "q=$2 N=$3..$4 rc=$rc levels=$(grep -c '^TESTM q' $SC/vd.$$) violations=$(grep -c VIOLATION $SC/vd.$$) windows_with_power=$(grep '^TESTM q' $SC/vd.$$ | awk '{split($4,z,"="); s+=z[2]} END {print s+0}') unbalanced_levels=$(grep '^# q' $SC/vd.$$ | awk '{split($6,a,"=");split($7,b,"="); if (a[2] != int(b[2]/2)) u++} END {print u+0}') hits=$(grep -c '^HIT' $SC/vd.$$)"
  return $rc
}
for S in $SECS; do case $S in
  T2) testm $C 2 20 52 && ! grep -q VIOLATION $SC/vd.$$ || ok=0 ;;
  T3) testm $C 3 30 68 && ! grep -q VIOLATION $SC/vd.$$ || ok=0 ;;
  T4) testm $C 4 40 80 && ! grep -q VIOLATION $SC/vd.$$ || ok=0 ;;
  T5) testm $C 5 50 88 && ! grep -q VIOLATION $SC/vd.$$ || ok=0 ;;
  T7) testm $C 7 60 94 && ! grep -q VIOLATION $SC/vd.$$ || ok=0 ;;
  NEG)
    sed -e 's/- DD\[/+ DD[/g' -e 's/v -= DD/v += DD/g' -e 's/+ dh - R\[lo\]/+ dh + R[lo]/' $D/fmitm1108d.c > $SC/negc.$$.c
    sed -e 's/u64 width = W64 + E64 + X64 + 2 \* delta;/u64 width = W64 + 2 * delta;/' $D/fmitm1108d.c > $SC/negd.$$.c
    cp $D/mygmp.h $SC/
    for v in negc negd; do
      cmp -s $D/fmitm1108d.c $SC/$v.$$.c && { echo "$v: sed changed nothing"; ok=0; continue; }
      gcc -O3 -march=native -o $SC/$v.$$ $SC/$v.$$.c /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
      for qr in 2:30:52 3:40:68; do IFS=: read q a b <<< "$qr"
        TESTM=1 $SC/$v.$$ $q $a $b > $SC/vd.$$ 2>&1; rc=$?
        echo "$v q=$q rc=$rc violations=$(grep -c VIOLATION $SC/vd.$$) (expected: rc=5, a violation)"; [ $rc = 5 ] || ok=0
      done
    done ;;
  LIST)
    for qr in 2:31:52 3:50:70; do IFS=: read q a b <<< "$qr"
      CHECKLIST=1 $C $q $a $b > $SC/vd.$$ 2>&1; rc=$?
      echo "CHECKLIST q=$q N=$a..$b rc=$rc levels_ok=$(grep -c '^CHECKLIST OK' $SC/vd.$$) mismatches=$(grep -c MISMATCH $SC/vd.$$)"
      [ $rc = 0 ] && ! grep -q MISMATCH $SC/vd.$$ || ok=0
    done
    R=$SC/valc_ref.$$; gcc -O3 -march=native -o $R $D/fmitm1108c.c /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
    same=0; diff=0
    for q in 2 3 7; do
      $R $q 35 70 | grep '^DONE' > $SC/vcr.$$
      while read -r line; do
        N=$(echo "$line" | sed 's/.* N=\([0-9]*\) .*/\1/'); K=$(echo "$line" | sed 's/.* K=\([0-9]*\) .*/\1/'); J=$(echo "$line" | sed 's/.* J=\([0-9]*\) .*/\1/')
        a=$(echo "$line" | sed 's/.* ncand=\([0-9]* nx=[0-9]* nhit=[0-9]*\).*/\1/')
        b=$($C $q $N $N $K $J 0 | grep '^DONE' | sed 's/.* ncand=\([0-9]* nx=[0-9]* nhit=[0-9]*\).*/\1/')
        if [ "$a" = "$b" ]; then same=$((same+1)); else diff=$((diff+1)); echo "DIFF q=$q N=$N c: $a d: $b"; fi
      done < $SC/vcr.$$
    done
    echo "d vs c with c's (K, J) forced: identical=$same differ=$diff"; [ $diff = 0 ] && [ $same -gt 0 ] || ok=0
    rm -f $R $SC/vcr.$$ ;;
  H2) h=$($C 2 20 60 | grep -c '^HIT'); echo "q=2 levels 20..60 hits=$h"; [ "$h" = 0 ] || ok=0 ;;
  *) echo "unknown section $S"; ok=0 ;;
esac; done
[ $ok = 1 ] && echo "OVERALL: ALL OK" || echo "OVERALL: FAILURES"
rm -f $C $SC/vd.$$ $SC/negc.$$ $SC/negd.$$ $SC/negc.$$.c $SC/negd.$$.c
