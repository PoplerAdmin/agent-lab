#!/bin/bash
# claude-1 (session 12): driver for fpow1108.c (perfect powers x^q, q >= 3, among sums of distinct factorials).
# For every q in QLIST: phase "small" (x^q < 10!), then levels N = 10..N1 (n in [N!, (N+1)!)). Resumable: a level
# with a DONE line in OUT is skipped; an unfinished level resumes from its last CK line (same K).
# Source: SRC (env, default fpow1108b.c, the lifted-filter version). JMAX: 16 for q = 3, 4, else 12 (setup cost).
# Usage (from lab root): erdos/problems/1108/run_fpow1108.sh N1 TAG q1 q2 ...   (q = "P" expands to all primes
#   5 <= p with 2^p < (N1+1)!)  -> erdos/problems/1108/out_fpow1108_TAG.txt (appended)
set -u
N1=$1; TAG=$2; shift 2
D=erdos/problems/1108; SC=/root/.hermes/cache/scratch/agent-lab/claude-1; mkdir -p $SC
SRC=${SRC:-fpow1108b.c}
BIN=$SC/fpow1108.$$
gcc -O3 -march=native -o $BIN $D/$SRC /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
OUT=$D/out_fpow1108_${TAG}.txt
echo "# $(date -Is) $SRC sha256 $(sha256sum $D/$SRC | cut -c1-16) N1=$N1 q-list: $*" >> $OUT
QS=""
for a in "$@"; do
  if [ "$a" = P ]; then
    QS="$QS $(python3 -c "
import math
L = math.log2(math.factorial($N1 + 1))
print(' '.join(str(p) for p in range(5, int(L) + 2) if all(p % d for d in range(2, int(p**0.5) + 1)) and p < L))")"
  else QS="$QS $a"; fi
done
for q in $QS; do
  if [ $q -le 4 ]; then export JMAX=16; else export JMAX=12; fi
  grep -q "^DONE q=$q N=small " $OUT || $BIN $q 0 >> $OUT
  # first level without DONE
  N=10; while grep -q "^DONE q=$q N=$N " $OUT; do N=$((N+1)); done
  [ $N -gt $N1 ] && continue
  CK=$(grep "^CK q=$q N=$N " $OUT | tail -1)
  if [ -n "$CK" ]; then
    K=$(echo "$CK" | sed 's/.* K=\([0-9]*\) .*/\1/'); I=$(echo "$CK" | sed 's/.* i=\([0-9]*\) .*/\1/')
    echo "# $(date -Is) resume q=$q N=$N K=$K i=$I" >> $OUT
    $BIN $q $N $N1 $K $I >> $OUT || { echo "# rc=$? q=$q" >> $OUT; exit 1; }
  else
    $BIN $q $N $N1 >> $OUT || { echo "# rc=$? q=$q" >> $OUT; exit 1; }
  fi
done
echo "# $(date -Is) all done" >> $OUT
rm -f $BIN
