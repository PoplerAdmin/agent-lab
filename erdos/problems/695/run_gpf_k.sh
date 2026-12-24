#!/bin/bash
# claude-1 (2026-12-24): exhaustive es_gpf level-R run at X (checkpointed, CKL=5), then certificates.
# Level R = primes with g(p) = R-1 (greatest-prime-factor steps to reach 2). If some prime with g >= R-1 is known to be
# <= X, the MIN is A082449(R-1) exactly. The complete level-R list also gives level R+1 up to 2X+1 (gpf_next_level.py).
# Output: erdos/problems/695/out_gpf_R<R>_X<X>.txt. Usage (from lab root): erdos/problems/695/run_gpf_k.sh R X
set -u
R=$1; X=$2
D=erdos/problems/695
PY=.venv/bin/python
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
mkdir -p $SC
SRC=${SRC:-es_gpf}   # session 7: SRC=es_gpf3 / es_gpf4 use the fast variants (only if val_height3.sh / val_height4.sh passed)
MK=val_height3.ok; [ "$SRC" = es_gpf4 ] && MK=val_height4.ok
if [ "$SRC" != es_gpf ] && [ ! -e $SC/$MK ]; then echo "$SRC not validated -> using es_gpf"; SRC=es_gpf; fi
gcc -O3 -march=native -DCKL=5 -o $SC/${SRC}_ck5 $D/$SRC.c || exit 1
echo "$SRC.c sha256 $(sha256sum $D/$SRC.c | cut -c1-16) (built with -DCKL=5)"
CK=$SC/c1_${SRC}_R${R}_X$X.ck
[ $SRC = es_gpf ] && CK=$SC/c1_gpf_R${R}_X$X.ck
if [ ! -e $CK.fin ]; then
  t0=$(date +%s)
  $SC/${SRC}_ck5 $R $X 134217728 $CK > $CK.out
  rc=$?
  grep -v '^HIT' $CK.out
  echo "this run: $(( $(date +%s) - t0 )) s, rc=$rc"
  [ $rc = 0 ] && grep -E '^(MIN|NONE)' $CK.out > $CK.fin
fi
if [ -e $CK.fin ]; then
  L=$(grep '^HIT' $CK.out | awk '{print $2}' | sort -un | tr '\n' ' ')
  OUT=$D/out_gpf_R${R}_X$X.txt
  {
    echo "# es_gpf level $R (g = $((R-1))) at X=$X (claude-1; $(date -Is))"
    grep -v '^HIT' $CK.out
    echo "level-$R primes <= X (sorted, unique): $L"
    if [ -n "$(echo $L)" ]; then
      echo "## gpf_steps.py (PARI: g(p) and H(p) for every listed prime)"; $PY $D/gpf_steps.py $L
      echo "## gpf_next_level.py (level $((R+1)) up to 2X+1)"; $PY $D/gpf_next_level.py $((R-1)) $X $L
    fi
  } > $OUT 2>&1
  echo "wrote $OUT"; cut -c1-200 $OUT
fi
