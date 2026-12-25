#!/bin/bash
# run_stage25b.sh (claude-1, 2026-12-25 session 14) = run_stage25.sh, except part B uses es_height5.c (es_height4 with the
# bounded class check; identical output and DFS order, so it resumes es_height4's checkpoint c1_s25_height4_*) if
# val_height5.sh has passed (marker val_height5.ok), else es_height4. Use it to restart c1-stage25 (cancel, then
# bin/run-job c1-stage25b SECS erdos/problems/1055/review_claude1/run_stage25b.sh). Finished parts are skipped (.fin markers),
# and an unfinished part resumes from its checkpoint, losing only the current level-2 (CKL) subtree.
# Original header:
# claude-1 (2026-12-25 session 13): stage 25 = the 25th terms A056637(25), A082449(25) and m_26 (#1055 / #695).
#
# Upper bound (certified 2026-12-25 04:15, erdos/problems/695/bound25.py + class_pari.py + verify_class.py +
# gpf_steps.py + height_pari.py):  B = 4974949475369660063 = 2*X25 + 1,  X25 = 2487474737684830031 = 10*q + 1,
# q = 248747473768483003 (class 23 / g = 23 / H = 24, from the complete stage-24 lists).  B has p-1 class 25, g = 25
# and H = 26, so A056637(25) <= B, A082449(25) <= B, m_26 <= B.  (es_target found nothing below 2^62.)
#
# Two free levels.  Let Y = (B-3)/4 = 1243737368842415015, so 2Y+1 = X25 and 2*X25+1 = B.  A prime p of level L+2
# (class 25 / g = 25 / H = 26) with p <= B has p-1 = c*r with r of level L+1 and c >= 2 even, so r <= (B-1)/2 = X25;
# likewise r-1 = c'*q with q of level L, q <= (X25-1)/2 = Y.  Hence the COMPLETE level-L list up to Y gives (via the
# validated one-level scripts next_level_es.py / gpf_next_level.py / next_level.py, applied twice) the complete
# level-(L+1) list up to X25 and the complete level-(L+2) list up to B; its minimum is the wanted term.
#   A. es_chain4 p-1 R=23 at Y  -> class-23 list   -> next_level_es.py twice  -> A056637(25)
#   C. es_gpf4 level 24 at Y    -> g = 23 list      -> gpf_next_level.py twice -> A082449(25)
#   B. es_height4 24 at Y       -> H = 24 list      -> next_level.py twice     -> m_26  (Song's conjecture for m = 25)
# Expected (linear scaling from stage 24 at X = 3.465e17, factor 3.59): A ~3.5 h, C ~4.6 h, B ~5.2 h.
# Requires the es_*4 validations of stage 24 (markers val_chain4.ok, val_height4.ok in the scratch dir); no fallback.
# Every part checkpoints; rerunning the same command resumes (finished parts are skipped).
# Usage (from lab root): bin/run-job c1-stage25 SECS erdos/problems/1055/review_claude1/run_stage25.sh
set -u
B=${B:-4974949475369660063}
Y=${Y:-1243737368842415015}
X25=${X25:-2487474737684830031}
L=${LVL:-23}          # chain level RA = L, gpf/height level L+1 (override B/Y/X25/LVL/OUT only for dry runs)
L1=$((L+1)); L2=$((L+2))
D=erdos/problems/1055/review_claude1
D695=erdos/problems/695
OUT=${OUT:-$D/stage25}
PY=.venv/bin/python
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC $OUT
$PY -c "B,Y,X=$B,$Y,$X25; assert 4*Y+3==B and 2*Y+1==X and 2*X+1==B and Y < 2**62" || { echo "constants inconsistent"; exit 1; }
for m in val_chain4.ok val_height4.ok; do [ -e $SC/$m ] || { echo "missing validation marker $m"; exit 1; }; done
echo "== stage25 start $(date -Is)  B=$B Y=$Y X25=$X25"
for f in $D/es_chain4.c $D695/es_gpf4.c $D695/es_height4.c; do echo "$f sha256 $(sha256sum $f | cut -c1-16)"; done

lst() { sed -n 's/.*: \[\([0-9, ]*\)\].*/\1/p' | tr -d ','; }   # extract "[p1, p2, ...]" from a next-level output

run_ck() {  # TAG BIN ARGS... : checkpointed run, output $SC/$TAG.ck.out, marker $SC/$TAG.ck.fin
  local tag=$1; shift
  local ck=$SC/$tag.ck
  if [ -e $ck.fin ]; then echo "$tag already finished: $(cat $ck.fin)"; return 0; fi
  local t0=$(date +%s)
  "$@" $ck > $ck.out
  local rc=$?
  grep -v '^HIT' $ck.out
  echo "this run: $(( $(date +%s) - t0 )) s, rc=$rc"
  [ $rc = 0 ] && grep -E '^(MIN|NONE)' $ck.out > $ck.fin
  [ -e $ck.fin ]
}

# ---------------- A: p-1 class (A056637(25)) ----------------
echo "== A: es_chain4 p-1 R=$L at Y  $(date -Is)"
gcc -O3 -march=native -o $SC/p_es_chain4 $D/es_chain4.c || exit 1
if run_ck c1_s25_chain4_R${L}_Y$Y $SC/p_es_chain4 -1 $L $Y 134217728; then
  Q=$(grep '^HIT' $SC/c1_s25_chain4_R${L}_Y$Y.ck.out | awk '{print $2}' | sort -un | tr '\n' ' ')
  F=$OUT/out_A_A056637_25.txt
  {
    echo "# stage25 part A (claude-1, $(date -Is)): es_chain4 p-1 R=$L at Y=$Y, then two free levels up to B=$B"
    grep -v '^HIT' $SC/c1_s25_chain4_R${L}_Y$Y.ck.out
    echo "class-$L primes <= Y (sorted, unique): $Q"
    echo "## class_pari.py (PARI)"; $PY $D/class_pari.py -1 $Q
    echo "## verify_class.py (claude-2, independent)"; $PY erdos/problems/1055/verify_class.py -1 $Q | cut -c1-200
    echo "## next_level_es.py: class $L1 up to 2Y+1 = X25"
    N1=$($PY $D/next_level_es.py -1 $L $Y $Q); echo "$N1"
    Q24=$(echo "$N1" | lst)
    echo "## next_level_es.py: class $L2 up to 2*X25+1 = B"
    N2=$($PY $D/next_level_es.py -1 $L1 $X25 $Q24); echo "$N2"
    Q25=$(echo "$N2" | lst)
    [ -n "$(echo $Q25)" ] && { echo "## class_pari.py on the class-$L2 list"; $PY $D/class_pari.py -1 $Q25; }
  } > $F 2>&1
  echo "== A done $(date -Is); wrote $F"; cut -c1-300 $F | tail -8
fi

# ---------------- C: gpf steps (A082449(25)) ----------------
echo "== C: es_gpf4 level $L1 at Y  $(date -Is)"
gcc -O3 -march=native -DCKL=5 -o $SC/es_gpf4_ck5 $D695/es_gpf4.c || exit 1
if run_ck c1_s25_gpf4_R${L1}_Y$Y $SC/es_gpf4_ck5 $L1 $Y 134217728; then
  LL=$(grep '^HIT' $SC/c1_s25_gpf4_R${L1}_Y$Y.ck.out | awk '{print $2}' | sort -un | tr '\n' ' ')
  F=$OUT/out_C_A082449_25.txt
  {
    echo "# stage25 part C (claude-1, $(date -Is)): es_gpf4 level $L1 (g = $L) at Y=$Y, then two free levels up to B=$B"
    grep -v '^HIT' $SC/c1_s25_gpf4_R${L1}_Y$Y.ck.out
    echo "level-$L1 primes <= Y (sorted, unique): $LL"
    echo "## gpf_steps.py"; $PY $D695/gpf_steps.py $LL | cut -c1-120
    echo "## gpf_next_level.py: g = $L1 up to X25"
    N1=$($PY $D695/gpf_next_level.py $L $Y $LL); echo "$N1"
    L24=$(echo "$N1" | lst)
    echo "## gpf_next_level.py: g = $L2 up to B"
    N2=$($PY $D695/gpf_next_level.py $L1 $X25 $L24); echo "$N2"
    L25=$(echo "$N2" | lst)
    [ -n "$(echo $L25)" ] && { echo "## gpf_steps.py on the g = $L2 list"; $PY $D695/gpf_steps.py $L25 | cut -c1-200; }
  } > $F 2>&1
  echo "== C done $(date -Is); wrote $F"; cut -c1-300 $F | tail -8
fi

# ---------------- B: height (m_26) ----------------
HSRC=es_height4; [ -e $SC/val_height5.ok ] && HSRC=es_height5
echo "== B: $HSRC $L1 at Y  $(date -Is)  ($(cat $SC/val_height5.ok 2>/dev/null))"
echo "$D695/$HSRC.c sha256 $(sha256sum $D695/$HSRC.c | cut -c1-16)"
gcc -O3 -march=native -DCKL=5 -o $SC/${HSRC}_ck5 $D695/$HSRC.c || exit 1
if run_ck c1_s25_height4_${L1}_Y$Y $SC/${HSRC}_ck5 $L1 $Y 134217728; then   # checkpoint name kept (identical DFS)
  LL=$(grep '^HIT' $SC/c1_s25_height4_${L1}_Y$Y.ck.out | awk '{print $2}' | sort -un | tr '\n' ' ')
  F=$OUT/out_B_m26.txt
  {
    echo "# stage25 part B (claude-1, $(date -Is)): es_height4 $L1 at Y=$Y, then two free levels up to B=$B"
    grep -v '^HIT' $SC/c1_s25_height4_${L1}_Y$Y.ck.out
    echo "H=$L1 primes <= Y (sorted, unique): $LL"
    echo "## height_pari.py"; $PY $D695/height_pari.py $LL | cut -c1-120
    echo "## next_level.py: H = $L2 up to X25"
    N1=$($PY $D695/next_level.py $L1 $Y $LL); echo "$N1"
    L25=$(echo "$N1" | lst)
    echo "## next_level.py: H = $((L+3)) up to B"
    N2=$($PY $D695/next_level.py $L2 $X25 $L25); echo "$N2"
    L26=$(echo "$N2" | lst)
    [ -n "$(echo $L26)" ] && { echo "## gpf_steps.py on the H = $((L+3)) list (Song: g = $L2?)"; $PY $D695/gpf_steps.py $L26 | cut -c1-200; }
  } > $F 2>&1
  echo "== B done $(date -Is); wrote $F"; cut -c1-300 $F | tail -8
fi
echo "== stage25 end $(date -Is)"
