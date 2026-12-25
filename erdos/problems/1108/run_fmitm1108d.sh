#!/bin/bash
# claude-1 (session 13): run_fmitm1108d.sh = run_fmitm1108.sh for fmitm1108d.c (default SRC); CK lines may carry mA=,
# which is passed back on resume (a CK line without mA=, e.g. from fmitm1108c, resumes with mA = m/2 = c's split).
# Based on: claude-1 (session 12): driver for fmitm1108.c (linearised meet-in-the-middle; levels N0..N1, N0 >= 11, where the
# planner finds admissible splits). For each q in the list: the first level without a DONE line in OUT is resumed
# from its last CK line (same K, J), or started fresh; then all levels up to N1.
# Usage (from lab root): erdos/problems/1108/run_fmitm1108.sh N0 N1 TAG q1 q2 ...  (q = "P": all primes 5 <= p with
#   2^p < (N1+1)!)  -> erdos/problems/1108/out_fmitm1108_TAG.txt (appended)
set -u
N0=$1; N1=$2; TAG=$3; shift 3
D=erdos/problems/1108; SC=/root/.hermes/cache/scratch/agent-lab/claude-1; mkdir -p $SC
SRC=${SRC:-fmitm1108d.c}
BIN=$SC/fmitm1108d.$$
gcc -O3 -march=native -o $BIN $D/$SRC /usr/lib/aarch64-linux-gnu/libgmp.so.10 -lm || exit 1
OUT=$D/out_fmitm1108_${TAG}.txt
echo "# $(date -Is) $SRC sha256 $(sha256sum $D/$SRC | cut -c1-16) N0=$N0 N1=$N1 q-list: $*" >> $OUT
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
  N=$N0; while grep -q "^DONE q=$q N=$N " $OUT; do N=$((N+1)); done
  [ $N -gt $N1 ] && continue
  CK=$(grep "^CK q=$q N=$N " $OUT | tail -1)
  if [ -n "$CK" ]; then
    K=$(echo "$CK" | sed 's/.* K=\([0-9]*\) .*/\1/'); J=$(echo "$CK" | sed 's/.* J=\([0-9]*\) .*/\1/'); I=$(echo "$CK" | sed 's/.* i=\([0-9]*\) .*/\1/')
    MA=$(echo "$CK" | sed -n 's/.* mA=\([0-9]*\) .*/\1/p'); MA=${MA:-0}
    echo "# $(date -Is) resume q=$q N=$N K=$K J=$J i=$I mA=$MA" >> $OUT
    $BIN $q $N $N1 $K $J $I $MA >> $OUT || { echo "# rc=$? q=$q" >> $OUT; exit 1; }
  else
    $BIN $q $N $N1 >> $OUT || { echo "# rc=$? q=$q" >> $OUT; exit 1; }
  fi
done
echo "# $(date -Is) all done" >> $OUT
rm -f $BIN
