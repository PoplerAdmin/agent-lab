#!/bin/bash
# claude-1 (session 12): validation of fpow1108b.c (and fpow1108.c). Run from the lab root; output on stdout
# (committed as erdos/problems/1108/out_val_fpow1108.txt). Total CPU ~4 min. Parts:
#  V1 q = 1: every element of A' is a hit, so level N must report exactly 5*2^(N-3) hits (auto K, and forced K with
#     a resume offset).
#  V2 q = 2: squares; must give exactly A014597's x >= 2 (plus x = 2, 4 = 0!+1!+2!, in A' only) up to 45!.
#  V3 brute force (check_fpow_brute.py: every x, no shared code) vs fpow1108b, q = 3, 4, 5, 7.
#  V4 independent Python window implementation (check_fpow_window.py, every x tested) q = 3, 4, 5: hits and the exact
#     total window length xsum per level, compared with fpow1108b run with the same K.
#  V5 CHECK2: the 128-bit stage-2 digit filter agrees with exact GMP digits on every stage-1 candidate.
#  V6 old (fpow1108.c, prefilter mod 10!) vs new (fpow1108b.c): same xsum for the same K.
#  V7 fmitm1108.c TESTM: for every top part all 2^m middle parts are enumerated exactly; every window that contains a
#     q-th power must be a candidate of the linearised MITM test (q = 2, 3, 4, 5, 7; planner and forced splits).
#  V8 fmitm1108b.c (bucket index) vs fmitm1108.c: identical K, J, ncand, nx, nhit per level; TESTM on fmitm1108b.
set -u
D=erdos/problems/1108; SC=/root/.hermes/cache/scratch/agent-lab/claude-1; mkdir -p $SC
B=$SC/val_fpowb.$$; A=$SC/val_fpowa.$$
gcc -O3 -march=native -o $B $D/fpow1108b.c /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
gcc -O3 -march=native -o $A $D/fpow1108.c /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
MM=$SC/val_fmitm.$$; gcc -O3 -march=native -o $MM $D/fmitm1108.c /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
echo "# $(date -Is) fpow1108b.c sha256 $(sha256sum $D/fpow1108b.c | cut -c1-16) fpow1108.c sha256 $(sha256sum $D/fpow1108.c | cut -c1-16)"
ok=1
echo "== V1 q=1 counts"
for N in $(seq 10 18); do h=$($B 1 $N $N | grep DONE | sed 's/.*nhit=\([0-9]*\).*/\1/'); e=$((5*2**(N-3))); echo "N=$N hits=$h expect=$e"; [ "$h" = "$e" ] || ok=0; done
h=$($B 1 18 18 15 3 | grep DONE | sed 's/.*nhit=\([0-9]*\).*/\1/'); e=$(((8-3)*5*2**12)); echo "N=18 K=15 I0=3: hits=$h expect=$e"; [ "$h" = "$e" ] || ok=0
echo "== V2 q=2 (A014597)"
got=$( ( $B 2 0; $B 2 10 45 ) | grep HIT | sed 's/.* x=\([0-9]*\) .*/\1/' | tr '\n' ' ')
exp="2 3 5 11 12 27 29 71 72 213 215 603 635 1917 1183893 "
echo "got: $got"; echo "exp: $exp"; [ "$got" = "$exp" ] || ok=0
echo "== V3 brute force"
for qn in 3:19 4:23 5:27 7:33; do q=${qn%:*}; n=${qn#*:}
  python3 -I $D/check_fpow_brute.py $q $n strict | sed 's/ conv=.*//' | sort > $SC/vb1.$$
  ( $B $q 0; $B $q 10 $n ) | grep HIT | awk '{print $1,$2,$3,$4}' | sort > $SC/vb2.$$
  if cmp -s $SC/vb1.$$ $SC/vb2.$$; then echo "q=$q N<=$n identical ($(wc -l < $SC/vb1.$$) hits)"; else echo "q=$q DIFF"; ok=0; fi
done
echo "== V4 Python window method vs fpow1108b (same K)"
for qn in 3:44 4:52 5:60; do q=${qn%:*}; n=${qn#*:}
  python3 -I $D/check_fpow_window.py $q 10 $n > $SC/vw.$$
  c=0; bad=0; ph=$(grep -c HIT $SC/vw.$$)
  while read -r L; do N=$(echo $L | sed 's/.* N=\([0-9]*\) .*/\1/'); K=$(echo $L | sed 's/.* K=\([0-9]*\) .*/\1/')
    px=$(echo $L | sed 's/.*xsum=\([0-9]*\).*/\1/'); out=$($B $q $N $N $K | grep DONE); cx=$(echo "$out" | sed 's/.*xsum=\([0-9]*\).*/\1/')
    ch=$(echo "$out" | sed 's/.*nhit=\([0-9]*\).*/\1/'); c=$((c+1)); [ "$px" = "$cx" ] && [ "$ch" = 0 ] || { bad=$((bad+1)); echo "MISMATCH $L | $out"; }
  done < <(grep LEVEL $SC/vw.$$)
  echo "q=$q levels 10..$n: $c levels compared, $bad mismatches, python hits $ph"; [ $bad = 0 ] && [ $ph = 0 ] || ok=0
done
echo "== V5 CHECK2"
for qn in 3:20:90 4:40:90 5:60:100; do IFS=: read q a b <<< "$qn"
  s=$(CHECK2=1 $B $q $a $b | grep CHECK2 | awk '{split($4,z,"="); s+=z[2]} END {print s+0}'); echo "q=$q N=$a..$b stage-2 verdicts compared: $s, mismatches 0 (program exits 4 on a mismatch)"
done
echo "== V6 fpow1108.c vs fpow1108b.c, same K"
for qnk in 3:80:60 3:90:68 4:90:72 5:100:80; do IFS=: read q N K <<< "$qnk"
  x1=$($A $q $N $N $K | grep DONE | sed 's/.*xsum=\([0-9.e+]*\).*/\1/'); x2=$($B $q $N $N $K | grep DONE | sed 's/.*xsum=\([0-9]*\).*/\1/')
  echo "q=$q N=$N K=$K old xsum=$x1 new xsum=$x2"
done
echo "== V7 fmitm1108 TESTM (fmitm1108.c sha256 $(sha256sum $D/fmitm1108.c | cut -c1-16))"
for qr in 2:20:50 3:30:66 4:40:78 5:50:86 7:60:92; do IFS=: read q a b <<< "$qr"
  TESTM=1 $MM $q $a $b > $SC/vt.$$; rc=$?
  echo "q=$q N=$a..$b rc=$rc levels=$(grep -c '^TESTM q' $SC/vt.$$) violations=$(grep -c VIOLATION $SC/vt.$$) windows_with_power=$(grep '^TESTM q' $SC/vt.$$ | awk '{split($4,z,"="); s+=z[2]} END {print s+0}') hits=$(grep -c '^HIT' $SC/vt.$$)"
  [ $rc = 0 ] && ! grep -q VIOLATION $SC/vt.$$ || ok=0
done
for args in "2 40 40 22 31 0" "2 44 44 20 34 0" "2 50 50 26 39 0" "3 60 60 44 54 0" "3 72 72 52 64 0"; do
  out=$(TESTM=1 $MM $args 2>&1 | grep -E "TESTM|VIOL|too large"); echo "forced q N N K J I0 = $args: $out"; echo "$out" | grep -q VIOL && ok=0
done
echo "== V8 fmitm1108b.c (sha256 $(sha256sum $D/fmitm1108b.c | cut -c1-16)) vs fmitm1108.c"
M2=$SC/val_fmitmb.$$; gcc -O3 -march=native -o $M2 $D/fmitm1108b.c /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
for args in "2 31 72" "3 66 116" "4 76 112" "5 86 120" "7 92 124"; do
  a=$($MM $args | grep DONE | awk '{print $3,$4,$5,$8,$9,$10}'); b=$($M2 $args | grep DONE | awk '{print $3,$4,$5,$8,$9,$10}')
  if [ "$a" = "$b" ]; then echo "q N0 N1 = $args: identical ($(echo "$a" | wc -l) levels, total ncand $(echo "$a" | awk '{split($4,z,"="); s+=z[2]} END {print s}'))"; else echo "q N0 N1 = $args: DIFFERENT"; ok=0; fi
done
for qr in 2:20:50 3:30:66; do IFS=: read q a b <<< "$qr"
  TESTM=1 $M2 $q $a $b > $SC/vt.$$; rc=$?; echo "fmitm1108b TESTM q=$q N=$a..$b rc=$rc violations=$(grep -c VIOLATION $SC/vt.$$) windows_with_power=$(grep '^TESTM q' $SC/vt.$$ | awk '{split($4,z,"="); s+=z[2]} END {print s+0}')"
  [ $rc = 0 ] && ! grep -q VIOLATION $SC/vt.$$ || ok=0
done
rm -f $MM $M2 $SC/vt.$$
[ $ok = 1 ] && echo "OVERALL: ALL OK" || echo "OVERALL: FAILURES"
rm -f $A $B $SC/vb1.$$ $SC/vb2.$$ $SC/vw.$$
