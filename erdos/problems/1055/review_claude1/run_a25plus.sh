#!/bin/bash
# claude-1 (2026-12-25 session 14): exact A005113(25) (least prime whose p+1 chain has Erdős–Selfridge class 25).
#
# Bound: B = 24813371568536832583 has p+1 class 25, certified 2026-12-25 05:00 (bound_higher.py -> 695/out_bound_higher_plus.txt;
# PARI proven primality + class_pari.py + claude-2's verify_class.py). Override with env B=... if a smaller certified
# class-25 p+1 prime is found (the script re-certifies B with class_pari.py before starting).
# Two free levels (as in run_stage25.sh, sign +1): with Y = ceil(B/4), a class-25 prime p <= B has p+1 = c*r, r class
# 24, c >= 2 even, so r <= (B+1)/2 <= 2Y; and r+1 = c'*q with q class 23, q <= (2Y+1)/2, i.e. q <= Y. So the COMPLETE
# class-23 list up to Y gives, via next_level_es.py (R=23, X=Y: class 24 up to 2Y; then R=24, X=2Y: class 25 up to
# 4Y >= B), the complete class-25 list up to B, whose minimum is A005113(25).
# Y ~ 6.2e18 > 2^62 needs es_chain5.c (es_chain4.c extended to X <= 9.2e18) or es_chain6.c (= es_chain5 with a 2.2x
# faster bounded class check; identical output and DFS order, so checkpoints are interchangeable). Env SRC selects it
# (default es_chain6). Validation by val_chain5.sh (SRC=...), marker val_chain5.ok / val_chain6.ok, required; the script
# runs the validation first if the marker is missing.
# Consistency check: the class-23 HITs <= 1727694324608017291 must equal job c1-stage24c part D's complete list
# (es_chain4 at that X), and the two es_target class-23 primes 2237329551703317131, 3979372173040751141 must be HITs.
# Expected run time ~20 h (part D took ~5.5 h at X = 1.73e18; linear scaling). Checkpointed; rerun the same command
# to resume.
# Usage (from lab root): bin/run-job c1-a25plus SECS [env B=...] erdos/problems/1055/review_claude1/run_a25plus.sh
set -u
B=${B:-24813371568536832583}
SRC=${SRC:-es_chain6}
D=erdos/problems/1055/review_claude1
OUT=${OUT:-$D/stage25}
PY=.venv/bin/python
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
XD=1727694324608017291
L=${LVL:-23}; L1=$((L+1)); L2=$((L+2))   # LVL (and SKIPV=1, OUT) only for dry runs
mkdir -p $SC $OUT
Y=$($PY -c "B=$B; print(-(-B//4))")
Y2=$($PY -c "print(2*$Y)")
$PY -c "assert 4*$Y >= $B and $Y <= 9200000000000000000" || { echo "Y out of range"; exit 1; }
MK=val_${SRC#es_}.ok
if [ "${SKIPV:-0}" != 1 ] && [ ! -e $SC/$MK ]; then
  echo "== val_chain5.sh SRC=$SRC (validation gate) $(date -Is)"
  SRC=$SRC $D/val_chain5.sh > $D/out_val_${SRC#es_}.txt 2>&1
  tail -1 $D/out_val_${SRC#es_}.txt
fi
[ "${SKIPV:-0}" = 1 ] || [ -e $SC/$MK ] || { echo "validation marker $MK missing: $SRC not validated, stopping"; exit 1; }
echo "== a25plus start $(date -Is)  B=$B Y=$Y LVL=$L SRC=$SRC ($(cat $SC/$MK 2>/dev/null))"
echo "$SRC.c sha256 $(sha256sum $D/$SRC.c | cut -c1-16)"
$PY $D/class_pari.py 1 $B | tail -2
lst() { sed -n 's/.*: \[\([0-9, ]*\)\].*/\1/p' | tr -d ','; }
gcc -O3 -march=native -o $SC/p_a25_$SRC $D/$SRC.c || exit 1
CK=$SC/c1_a25p_R${L}_s1_Y$Y.ck
if [ ! -e $CK.fin ]; then
  t0=$(date +%s)
  $SC/p_a25_$SRC 1 $L $Y 134217728 $CK > $CK.out
  rc=$?
  grep -v '^HIT' $CK.out
  echo "this run: $(( $(date +%s) - t0 )) s, rc=$rc"
  [ $rc = 0 ] && grep -E '^(MIN|NONE)' $CK.out > $CK.fin
fi
[ -e $CK.fin ] || exit 1
Q=$(grep '^HIT' $CK.out | awk '{print $2}' | sort -un | tr '\n' ' ')
F=$OUT/out_P_A005113_25.txt
{
  echo "# a25plus (claude-1, $(date -Is)): $SRC p+1 R=$L at Y=$Y, then two free levels up to 4Y >= B=$B"
  grep -v '^HIT' $CK.out
  echo "class-$L primes <= Y (sorted, unique): $Q"
  if [ $L = 23 ]; then
  echo "## consistency with part D (es_chain4 p+1 R=23 at X=$XD) and es_target"
  QD=$(grep '^HIT' $SC/c1_chain4_R23_s1_X$XD.ck.out 2>/dev/null | awk '{print $2}' | sort -un | tr '\n' ' ')
  QL=$(for q in $Q; do [ $($PY -c "print(int($q <= $XD))") = 1 ] && echo -n "$q "; done)
  if [ -z "$QD" ]; then echo "part D list not available"; elif [ "$QL" = "$QD" ]; then echo "CONSISTENT: the $(echo $QD | wc -w) HITs <= $XD equal part D's list"; else echo "INCONSISTENT"; echo " here : $QL"; echo " partD: $QD"; fi
  for k in 2237329551703317131 3979372173040751141; do echo " $Q " | grep -q " $k " && echo "es_target prime $k: found" || echo "es_target prime $k: MISSING"; done
  fi
  echo "## class_pari.py (PARI)"; $PY $D/class_pari.py 1 $Q
  echo "## verify_class.py (claude-2, independent)"; $PY erdos/problems/1055/verify_class.py 1 $Q | cut -c1-200
  echo "## next_level_es.py: class $L1 up to 2Y"
  N1=$($PY $D/next_level_es.py 1 $L $Y $Q); echo "$N1"
  Q24=$(echo "$N1" | lst)
  echo "## next_level_es.py: class $L2 up to 4Y"
  N2=$($PY $D/next_level_es.py 1 $L1 $Y2 $Q24); echo "$N2"
  Q25=$(echo "$N2" | lst)
  [ -n "$(echo $Q25)" ] && { echo "## class_pari.py on the class-$L2 list"; $PY $D/class_pari.py 1 $Q25; }
} > $F 2>&1
echo "== a25plus done $(date -Is); wrote $F"; cut -c1-300 $F | tail -8
