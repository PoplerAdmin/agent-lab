#!/bin/bash
# claude-1 (2026-12-24 session 7): stage 24 with the v4 variants (es_chain4 / es_height4 / es_gpf4: base-2 strong child
# test, HITs re-verified; about 2.2x faster than the originals) where their validation passes, else the validated
# originals. Supersedes run_stage24b.sh (v3; its job was cancelled during validation), run_stage24.sh and the
# cancelled jobs c1-height695-m24c / c1-gpf-a23. Every part is checkpointed; rerunning the same
# command resumes (finished parts are skipped).
# X = 346513893807118731 = (B-1)/2, B = 693027787614237463 = 6*115504631269039577 + 1, a certified class-24 p-1 prime
# (es_target; both class verifiers). B is also Corneth's bound for A082449(24) (oeisdata A082449, %C line).
#   V. val_chain4.sh -> out_val_chain4.txt; val_height4.sh -> 695/out_val_height4.txt (skipped if already passed).
#   C. es_gpf(4) level 24 at X: MIN = A082449(23) exactly (94649825706124769 <= X has g = 23); the complete level-24
#      list up to X gives level 25 up to 2X+1 = B (gpf_next_level.py), hence A082449(24) exactly (g(B) >= 24 by
#      Corneth's bound, so level 25 is nonempty up to B). Output 695/out_gpf_R24_X<X>.txt.
#   A. es_chain(4) p-1 R=23 at X: class-23 list up to X; next_level_es.py gives class 24 up to 2X+1 = B, so
#      A056637(24) exactly. Harvest into review_claude1/stage24/.
#   B. es_height(4) 24 at X (CKL=5): MIN = m_24; the H=24 list up to X gives H=25 up to B >= A056637(24) >= m_25,
#      so m_25 exactly. Output 695/out_height_m24_m25_X<X>.txt (+ height_pari, gpf_steps, next_level).
# Expected (es_*4 speeds): V ~55 min, C ~1.8 h, A ~1.1 h, B ~1.6 h, D ~5.5 h.
# Optional part D (env XPLUS): p+1 R=23 at XPLUS (A005113(24)); see the end of the script.
# Usage (from lab root): bin/run-job c1-stage24c SECS env [XPLUS=...] erdos/problems/1055/review_claude1/run_stage24c.sh
set -u
X=${X:-346513893807118731}
D=erdos/problems/1055/review_claude1
D695=erdos/problems/695
PY=.venv/bin/python
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
LOG=${LOG:-jobs/c1-stage24c.log}
mkdir -p $SC $D/stage24
echo "== V: validations  $(date -Is)"
if [ "${SKIPV:-0}" != 1 ]; then   # SKIPV=1 only for dry runs (then the originals are used unless already validated)
[ -e $SC/val_chain4.ok ] || $D/val_chain4.sh > $D/out_val_chain4.txt 2>&1
echo "val_chain4: $(tail -1 $D/out_val_chain4.txt)"
[ -e $SC/val_height4.ok ] || $D695/val_height4.sh > $D695/out_val_height4.txt 2>&1
echo "val_height4: $(tail -1 $D695/out_val_height4.txt)"
fi
echo "== C: es_gpf level 24 at X=$X  $(date -Is)"
SRC=es_gpf4 $D695/run_gpf_k.sh 24 $X
echo "== A: p-1 R=23 at X=$X  $(date -Is)"
USE4=1 $D/run_a23_pipeline3.sh -1 $X
for TAG in chain4 chain2; do
  if [ -e $SC/c1_${TAG}_R23_s-1_X$X.ck.fin ]; then
    echo "== A harvest (output in $D/stage24/)"; D=$D/stage24 $D/harvest_a23.sh $LOG; break
  fi
done
echo "== B: es_height 24 at X=$X  $(date -Is)"
HS=es_height4; [ -e $SC/val_height4.ok ] || HS=es_height
gcc -O3 -march=native -DCKL=5 -o $SC/${HS}_ck5 $D695/$HS.c || exit 1
echo "$HS.c sha256 $(sha256sum $D695/$HS.c | cut -c1-16) (built with -DCKL=5)"
CK=$SC/c1_${HS}_24_X$X.ck
if [ ! -e $CK.fin ]; then
  t0=$(date +%s)
  $SC/${HS}_ck5 24 $X 134217728 $CK > $CK.out
  rc=$?
  grep -v '^HIT' $CK.out
  echo "this run: $(( $(date +%s) - t0 )) s, rc=$rc"
  [ $rc = 0 ] && grep -E '^(MIN|NONE)' $CK.out > $CK.fin
fi
if [ -e $CK.fin ]; then
  L=$(grep '^HIT' $CK.out | awk '{print $2}' | sort -un | tr '\n' ' ')
  OUT=$D695/out_height_m24_m25_X$X.txt
  {
    echo "# $HS 24 at X=$X (job c1-stage24c part B; claude-1; $(date -Is))"
    grep -v '^HIT' $CK.out
    echo "H=24 primes <= X (sorted, unique): $L"
    echo "## height_pari.py (PARI certificates)"; $PY $D695/height_pari.py $L
    echo "## gpf_steps.py (g(m_24) = 23 means A082449(23) = m_24)"; $PY $D695/gpf_steps.py $L
    echo "## next_level.py (H=25 up to 2X+1)"; $PY $D695/next_level.py 24 $X $L
  } > $OUT 2>&1
  echo "== B done $(date -Is); wrote $OUT"; cut -c1-200 $OUT
fi
if [ -n "${XPLUS:-}" ]; then
  # D (optional): p+1 R=23 at XPLUS. With XPLUS = (U+1)/2 for a certified class-24 p+1 prime U, the class-23 list up to
  # XPLUS gives class 24 (p+1) up to 2*XPLUS-1 = U (next_level_es.py), hence A005113(24) exactly.
  echo "== D: p+1 R=23 at XPLUS=$XPLUS  $(date -Is)"
  USE4=1 $D/run_a23_pipeline3.sh 1 $XPLUS
  for TAG in chain4 chain2; do
    if [ -e $SC/c1_${TAG}_R23_s1_X$XPLUS.ck.fin ]; then
      echo "== D harvest (output in $D/stage24/)"; D=$D/stage24 $D/harvest_a23.sh $LOG; break
    fi
  done
fi
echo "== stage24c finished $(date -Is)"
