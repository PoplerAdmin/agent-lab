#!/bin/bash
# claude-1 (2026-12-25 session 14): validate es_chain5.c (= es_chain4.c extended to X <= 9.2e18 < 2^63; see its header).
#   0. selftest (es_chain4's random/structured primality self-test) and "selftest big" (Montgomery, addmod, base-2
#      strong test and 7-base Miller-Rabin for odd n in [2^62, 2^64) against naive u128 arithmetic);
#   1. IDENTITY with the validated es_chain4 (production builds; full stdout except the "time" line, i.e. node counts
#      per level, HIT/SPURIOUS lines, child-test statistics, MIN/NONE) on val_chain4's cases 1a (s = +-1, R = 1..13,
#      X = 1e8) and 1b (R = 19..21 at the 2026 terms);
#   2. roots above 2^62: R = 1 at X = 9.2e18 (both signs) prints exactly the class-1 primes <= X; compared with an
#      independent PARI enumeration (roots_check.py);
#   3. -DOVFCHECK build (every u64 product c*q and (C1+2)*q checked): the 1b cases in full, and deterministic prefixes
#      (TMAX primality tests) of the production-size runs p+1 R=23 at Y = 6.2e18 and p-1 R=23 at 9.2e18. Any overflow
#      aborts with exit code 5. The OVFCHECK and production builds must also agree on the prefix node counts.
#   0b. (SRC = es_chain7) classtest: class_int_le(n, j) == min(class_int(n), j+1) on 1e6 random n per sign;
#   4. (SRC = es_chain6 / es_chain7) identity with es_chain5 where es_chain6's bounded class computation matters: stage 1a with
#      T = 65536 (forces the trial-division path for most multipliers), p+1 R = 19 at 1e14 with T = 65536, and
#      deterministic prefixes in the first level-2 subtrees (35-38-bit multipliers) of p+1 R=23 at X = 1.73e18 (skipping
#      0 and 3 level-2 subtrees) and at Y = 6.2e18, plus one later region (skip 1000).
# SRC selects the program (default es_chain5; SRC=es_chain6 for es_chain6.c). On success writes $SC/val_chain5.ok or
# $SC/val_chain6.ok (required by run_a25plus.sh).
# Usage (from lab root): [SRC=es_chain6] erdos/problems/1055/review_claude1/val_chain5.sh > erdos/problems/1055/review_claude1/out_val_<src>.txt
set -u
D=erdos/problems/1055/review_claude1
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
PY=.venv/bin/python
mkdir -p $SC
gcc -O3 -march=native -o $SC/v5_es_chain4 $D/es_chain4.c || exit 1
SRC=${SRC:-es_chain5}
MK=val_${SRC#es_}.ok
gcc -O3 -march=native -o $SC/v5_es_chain5 $D/$SRC.c || exit 1        # v5_es_chain5 = the program under test ($SRC)
gcc -O3 -march=native -DOVFCHECK -o $SC/v5_es_chain5o $D/$SRC.c || exit 1
gcc -O3 -march=native -o $SC/v5_ref5 $D/es_chain5.c || exit 1         # reference for stage 4
echo "$SRC.c sha256 $(sha256sum $D/$SRC.c | cut -c1-16)  es_chain4.c sha256 $(sha256sum $D/es_chain4.c | cut -c1-16)  $(date -Is)"
ALL=1
echo "== stage 0: selftests"
$SC/v5_es_chain5 selftest 3000000 11 20000000 | tail -2 || ALL=0
$SC/v5_es_chain5 selftest 3000000 11 20000000 | grep -q "SELFTEST PASS" || ALL=0
$SC/v5_es_chain5 selftest big 3000000 || ALL=0
if [ $SRC = es_chain7 ]; then for sg in 1 -1; do $SC/v5_es_chain5 classtest $sg 1000000 | tail -2; $SC/v5_es_chain5 classtest $sg 1000000 | grep -q "CLASSTEST PASS" || ALL=0; done; fi
echo "== stage 1: identity with es_chain4  $(date -Is)"
ident() {  # s R X T
  a=$($SC/v5_es_chain4 $1 $2 $3 $4 2>/dev/null | grep -v '^time'); b=$($SC/v5_es_chain5 $1 $2 $3 $4 2>/dev/null | grep -v '^time')
  if [ -n "$a" ] && [ "$a" = "$b" ]; then echo "IDENTICAL s=$1 R=$2 X=$3: $(echo "$b" | grep '^nodes' | cut -c1-90)"
  else echo "DIFFER s=$1 R=$2 X=$3"; diff <(echo "$a") <(echo "$b") | head -5; ALL=0; fi
}
for s in 1 -1; do for R in $(seq 1 13); do ident $s $R 100000000 16777216; done; done
for a in "-1 19 19811459447009" "-1 20 64750853277599" "-1 21 866284735109723" "1 19 100000000000000" "1 20 764276710625653" "1 21 2111817171521053"; do
  ident $a 134217728; done
echo "== stage 2: class-1 roots at X = 9200000000000000000  $(date -Is)"
for s in 1 -1; do
  h=$($SC/v5_es_chain5 $s 1 9200000000000000000 16777216 2>/dev/null | grep '^HIT' | awk '{print $2}' | sort -n | tr '\n' ' ')
  r=$($PY $D/roots_check.py $s 9200000000000000000)
  if [ -n "$r" ] && [ "$h" = "$r " ]; then echo "ROOTS IDENTICAL s=$s: $(echo $h | wc -w) class-1 primes, largest $(echo $h | awk '{print $NF}')"
  else echo "ROOTS DIFFER s=$s"; echo "  es_chain5: $h" | cut -c1-300; echo "  PARI     : $r" | cut -c1-300; ALL=0; fi
done
echo "== stage 3: OVFCHECK build  $(date -Is)"
for a in "-1 19 19811459447009" "-1 20 64750853277599" "-1 21 866284735109723" "1 19 100000000000000" "1 20 764276710625653" "1 21 2111817171521053"; do
  o=$($SC/v5_es_chain5o $a 134217728 2>&1); rc=$?
  n5=$($SC/v5_es_chain5 $a 134217728 2>/dev/null | grep '^nodes'); no=$(echo "$o" | grep '^nodes')
  if [ $rc = 0 ] && [ "$n5" = "$no" ]; then echo "OVF-OK s,R,X=$a: $(echo "$o" | grep '^OVFCHECK')"; else echo "OVF-FAIL s,R,X=$a rc=$rc"; echo "$o" | grep -i overflow | head -3; ALL=0; fi
done
for a in "1 23 6203342892134208147 40000000" "-1 23 9200000000000000000 40000000"; do
  set -- $a
  t0=$(date +%s); o=$($SC/v5_es_chain5o $1 $2 $3 134217728 - $4 2>&1); rc=$?; t1=$(date +%s)
  n5=$($SC/v5_es_chain5 $1 $2 $3 134217728 - $4 2>/dev/null | grep '^nodes'); no=$(echo "$o" | grep '^nodes')
  if [ $rc = 0 ] && [ "$n5" = "$no" ] && echo "$o" | grep -q '^STOPPED'; then
    echo "OVF-OK prefix s=$1 R=$2 X=$3 TMAX=$4 ($((t1-t0)) s): $no; $(echo "$o" | grep '^OVFCHECK')"
  else echo "OVF-FAIL prefix s=$1 R=$2 X=$3 rc=$rc"; echo "$o" | grep -iE 'overflow|nodes' | head -3; echo "  prod: $n5"; ALL=0; fi
done
if [ $SRC != es_chain5 ]; then
  echo "== stage 4: $SRC vs es_chain5 on the bounded-class paths  $(date -Is)"
  ident5() {  # args...: full stdout except time/resume lines must agree
    a=$($SC/v5_ref5 "$@" 2>/dev/null | grep -vE '^(time|resume)'); b=$($SC/v5_es_chain5 "$@" 2>/dev/null | grep -vE '^(time|resume)')
    if [ -n "$a" ] && [ "$a" = "$b" ]; then echo "IDENTICAL5 $*: $(echo "$b" | grep '^nodes' | cut -c1-90)"
    else echo "DIFFER5 $*"; diff <(echo "$a") <(echo "$b") | head -5; ALL=0; fi
  }
  for s in 1 -1; do for R in $(seq 2 13); do ident5 $s $R 100000000 65536; done; done
  ident5 1 19 100000000000000 65536
  ident5 -1 20 64750853277599 65536
  for a in "1727694324608017291 0 12000000" "1727694324608017291 3 6000000" "1727694324608017291 1000 6000000" "6203342892134208146 0 6000000"; do
    set -- $a
    for t in ref5 es_chain5; do echo $2 > $SC/v5_pre_$t.done; : > $SC/v5_pre_$t; done
    a1=$($SC/v5_ref5 1 23 $1 134217728 $SC/v5_pre_ref5 $3 2>/dev/null | grep -vE '^(time|resume)')
    b1=$($SC/v5_es_chain5 1 23 $1 134217728 $SC/v5_pre_es_chain5 $3 2>/dev/null | grep -vE '^(time|resume)')
    if [ -n "$a1" ] && [ "$a1" = "$b1" ] && echo "$b1" | grep -q '^STOPPED'; then echo "IDENTICAL5 prefix p+1 R=23 X=$1 skip=$2 TMAX=$3: $(echo "$b1" | grep '^nodes' | cut -c1-90)"
    else echo "DIFFER5 prefix X=$1 skip=$2"; diff <(echo "$a1") <(echo "$b1") | head -5; ALL=0; fi
  done
fi
if [ $ALL = 1 ]; then echo "OVERALL: ALL OK ($SRC sha256 $(sha256sum $D/$SRC.c | cut -c1-16)) $(date -Is)" | tee $SC/$MK
else echo "OVERALL: FAILURES $(date -Is)"; rm -f $SC/$MK; exit 1; fi
