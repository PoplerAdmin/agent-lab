#!/usr/bin/env bash
# val_k4t2.sh (claude-1, 2026-12-25 session 17): validate k4t2.c (quadratic-Taylor update) against k4t.c.
# Run from the lab root:  bash erdos/problems/686/val_k4t2.sh > erdos/problems/686/out_k4t2_validate.txt
# 1. k4t.py (K4T_DUMP) writes the exact stdin of the C program for r = 7..35 (whole trees), r = 47 part 5/1024,
#    r = 53 parts 0,1/4096 and r = 55 part 0/4096.
# 2. k4t.c and k4t2.c must give BYTE-IDENTICAL stdout (every candidate line and the TSUM node/eval counts).
# 3. -DCHECKT build: c0 is compared with a fresh Horner evaluation mod 2^e at every node that reads it; must report 0
#    mismatches (rc 0).
# 4. Negative control: jT forced below e/3 (K4T2_JT=4 and jT-2..); CHECKT must then report a MISMATCH (rc 9).
set -u
ROOT=$(pwd); D=$ROOT/erdos/problems/686
SC=/root/.hermes/cache/scratch/agent-lab/claude-1/val_k4t2.$$
mkdir -p "$SC"
echo "# $(date -u +%FT%TZ) val_k4t2.sh; k4t.c sha256 $(sha256sum $D/k4t.c | cut -c1-16) k4t2.c sha256 $(sha256sum $D/k4t2.c | cut -c1-16) k4t.py sha256 $(sha256sum $D/k4t.py | cut -c1-16)"
K4T_DUMP=$SC .venv/bin/python $D/k4t.py 7 9 11 13 15 17 19 21 23 25 27 29 31 35 > /dev/null
K4T_DUMP=$SC .venv/bin/python $D/k4t.py --part=5/1024 47 > /dev/null
K4T_DUMP=$SC .venv/bin/python $D/k4t.py --part=0-1/4096 53 > /dev/null
K4T_DUMP=$SC .venv/bin/python $D/k4t.py --part=0/4096 55 > /dev/null
gcc -O3 -march=native -o $SC/k4t $D/k4t.c
gcc -O3 -march=native -o $SC/k4t2 $D/k4t2.c
gcc -O3 -march=native -DCHECKT -o $SC/k4t2chk $D/k4t2.c
TIMEFORMAT=%R
nok=0; nbad=0
for f in $SC/k4t_in_*.txt; do
  b=$(basename $f .txt | sed 's/k4t_in_//')
  t1=$( { time $SC/k4t < $f > $SC/o1_$b; } 2>&1 )
  t2=$( { time $SC/k4t2 < $f > $SC/o2_$b 2>/dev/null; } 2>&1 )
  $SC/k4t2chk < $f > $SC/oc_$b 2> $SC/ec_$b; rc=$?
  if [ -s $SC/o1_$b ] && cmp -s $SC/o1_$b $SC/o2_$b && cmp -s $SC/o1_$b $SC/oc_$b && [ $rc = 0 ]; then v=IDENTICAL; nok=$((nok+1)); else v=DIFF; nbad=$((nbad+1)); fi
  echo "$b: $v (k4t ${t1}s, k4t2 ${t2}s; CHECKT rc=$rc $(cat $SC/ec_$b)) | $(tail -1 $SC/o1_$b | cut -d' ' -f6-) | candidate lines $(grep -c '^C ' $SC/o1_$b)"
done
echo "SUMMARY identical=$nok different=$nbad"
echo "# negative control: jT below ceil(e/3); CHECKT must FAIL (rc 9, MISMATCH)"
nneg=0; nnegfail=0
for b in r23_p0of1 r31_p0of1 r35_p0of1 r53_p0of4096; do
  f=$SC/k4t_in_$b.txt; e=$(head -1 $f | cut -d' ' -f1)
  for jt in 4 $(( (e+2)/3 - 6 )); do
    K4T2_JT=$jt $SC/k4t2chk < $f > /dev/null 2> $SC/en; rc=$?
    nneg=$((nneg+1)); [ $rc = 9 ] && nnegfail=$((nnegfail+1))
    echo "$b e=$e jT=$jt: CHECKT rc=$rc $(grep -o 'MISMATCH.*' $SC/en | head -1)"
  done
done
echo "NEGCTL: $nnegfail of $nneg runs flagged (must be all)"
if [ $nbad = 0 ] && [ $nnegfail = $nneg ]; then echo "VALIDATION: ALL OK"; else echo "VALIDATION: FAIL"; fi
rm -rf "$SC"
