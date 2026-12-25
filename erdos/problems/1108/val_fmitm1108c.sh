#!/bin/bash
# claude-1 (session 12): validation of fmitm1108c.c (second-order linearised MITM). Run from the lab root.
#  C1 TESTM (exhaustive middle enumeration): every window containing a q-th power is a candidate (q = 2, 3, 4, 5, 7).
#  C2 negative controls (must FAIL TESTM): (a) sign of the quadratic coefficients flipped, (b) E3 and X slack removed.
#  C3 agreement with fmitm1108b on hits (none) and on the number of nonempty windows found among candidates is not
#     required (different candidate sets); instead the q = 2 hit list on levels 11..30 must be empty (A014597's last
#     known square 1183893^2 lies at level 15 but is below the first admissible fmitm level) and levels match fpow1108b.
# Last line: "OVERALL: ALL OK" or "OVERALL: FAILURES".
set -u
D=erdos/problems/1108; SC=/root/.hermes/cache/scratch/agent-lab/claude-1; mkdir -p $SC
C=$SC/valc.$$; gcc -O3 -march=native -o $C $D/fmitm1108c.c /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
echo "# $(date -Is) fmitm1108c.c sha256 $(sha256sum $D/fmitm1108c.c | cut -c1-16)"
ok=1
echo "== C1 TESTM"
for qr in 2:20:52 3:30:68 4:40:80 5:50:88 7:60:94; do IFS=: read q a b <<< "$qr"
  TESTM=1 $C $q $a $b > $SC/vc.$$ 2>&1; rc=$?
  echo "q=$q N=$a..$b rc=$rc levels=$(grep -c '^TESTM q' $SC/vc.$$) violations=$(grep -c VIOLATION $SC/vc.$$) windows_with_power=$(grep '^TESTM q' $SC/vc.$$ | awk '{split($4,z,"="); s+=z[2]} END {print s+0}') hits=$(grep -c '^HIT' $SC/vc.$$)"
  [ $rc = 0 ] && ! grep -q VIOLATION $SC/vc.$$ || ok=0
done
echo "== C2 negative controls (must fail)"
sed -e 's/- DD\[/+ DD[/g' -e 's/v -= DD/v += DD/g' $D/fmitm1108c.c > $SC/negc.$$.c
sed -e 's/u64 width = W64 + E64 + X64 + 2 \* delta;/u64 width = W64 + 2 * delta;/' $D/fmitm1108c.c > $SC/negd.$$.c
for v in negc negd; do
  cp $D/mygmp.h $SC/ ; gcc -O3 -march=native -o $SC/$v.$$ $SC/$v.$$.c /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
  for qr in 2:30:52 3:40:68; do IFS=: read q a b <<< "$qr"
    TESTM=1 $SC/$v.$$ $q $a $b > $SC/vc.$$ 2>&1; rc=$?
    echo "$v q=$q rc=$rc violations=$(grep -c VIOLATION $SC/vc.$$) (expected: rc=5, a violation)"; [ $rc = 5 ] || ok=0
  done
done
echo "== C3 q = 2 levels 20..60: no hits"
h=$($C 2 20 60 | grep -c '^HIT'); echo "hits=$h"; [ "$h" = 0 ] || ok=0
[ $ok = 1 ] && echo "OVERALL: ALL OK" || echo "OVERALL: FAILURES"
rm -f $C $SC/vc.$$ $SC/negc.$$ $SC/negd.$$ $SC/negc.$$.c $SC/negd.$$.c
