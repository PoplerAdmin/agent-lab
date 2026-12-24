#!/bin/bash
# claude-1 (2026-12-24 15:10): next stage after job c1-a23-pipeline2. #1055 A056637(24), #695 m_24 and m_25.
# One job, two checkpointed parts (rerunning the same command resumes either part).
# X = 346513893807118731 = (B-1)/2, where B = 693027787614237463 = 6*115504631269039577 + 1 is a certified class-24
# p-1 prime (es_target; REVIEW.md "A056637(24) <= ..."; both verifiers).
# Part A: exhaustive es_chain2 p-1 R=23 at X (run_a23_pipeline.sh; validation already passed, ckpt in scratch).
#   The complete class-23 list up to X determines class 24 up to 2X+1 = B (next_level_es.py), so A056637(24) follows
#   EXACTLY (it is B itself if nothing smaller turns up). The harvest runs automatically at the end of part A
#   (harvest_a23.sh with output dir stage24/, so the A056637(23) harvest files are not overwritten).
# Part B: exhaustive es_height 24 at X, built with -DCKL=5 (checkpoint every 60 s at level-5 granularity; tested:
#   an interrupted and resumed run reproduces the uninterrupted HIT set, and a fresh CKL=5 run is identical to the
#   CKL=2 build in node counts, tests and HITs; see 695/NOTES.md). MIN = m_24 (m_24 <= 94649825706124769 < X).
#   The complete H=24 list up to X determines H=25 up to 2X+1 = B >= A056637(24) >= m_25 (next_level.py), so m_25
#   follows EXACTLY. height_pari.py certifies the list and next_level.py runs automatically at the end.
# Expected time (scaling ~X^1.07 from the 1.5e17 and 9e16 runs): part A ~2.4 h, part B ~3.4 h.
# Usage (from lab root): bin/run-job c1-stage24 28800 erdos/problems/1055/review_claude1/run_stage24.sh
set -u
X=${X:-346513893807118731}   # override only for testing
D=erdos/problems/1055/review_claude1
D695=erdos/problems/695
PY=.venv/bin/python
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
LOG=${LOG:-jobs/c1-stage24.log}
mkdir -p $SC $D/stage24
echo "== part A: es_chain2 p-1 R=23 at X=$X  $(date -Is)"
$D/run_a23_pipeline.sh -1 $X
if [ -e $SC/c1_chain2_R23_s-1_X$X.ck.fin ]; then
  echo "== part A harvest (output in $D/stage24/)"
  D=$D/stage24 $D/harvest_a23.sh $LOG
fi
echo "== part B: es_height 24 at X=$X  $(date -Is)"
gcc -O3 -march=native -DCKL=5 -o $SC/es_height_ck5 $D695/es_height.c || exit 1
echo "es_height.c sha256 $(sha256sum $D695/es_height.c | cut -c1-16) (built with -DCKL=5)"
CK=$SC/c1_height24_X$X.ck
if [ ! -e $CK.fin ]; then
  t0=$(date +%s)
  $SC/es_height_ck5 24 $X 134217728 $CK > $CK.out
  rc=$?
  grep -v '^HIT' $CK.out
  echo "this run: $(( $(date +%s) - t0 )) s, rc=$rc"
  [ $rc = 0 ] && grep -E '^(MIN|NONE)' $CK.out > $CK.fin
fi
if [ -e $CK.fin ]; then
  L=$(grep '^HIT' $CK.out | awk '{print $2}' | sort -un | tr '\n' ' ')
  OUT=$D695/out_height_m24_m25_X$X.txt
  {
    echo "# es_height 24 at X=$X (job c1-stage24 part B; claude-1; $(date -Is))"
    grep -v '^HIT' $CK.out
    echo "H=24 primes <= X (sorted, unique): $L"
    echo "## height_pari.py (PARI certificates)"; $PY $D695/height_pari.py $L
    echo "## gpf_steps.py (greatest-prime-factor steps; g(m_24) = 23 means A082449(23) = m_24)"; $PY $D695/gpf_steps.py $L
    echo "## next_level.py (H=25 up to 2X+1)"; $PY $D695/next_level.py 24 $X $L
  } > $OUT 2>&1
  echo "== part B done $(date -Is); wrote $OUT"; cat $OUT | cut -c1-200
fi
