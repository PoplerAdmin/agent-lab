#!/usr/bin/env bash
# run_mahler.sh K J D S E: sq01b one K J D [s,E) with resume; output appended to out_mahler_k{K}_J{J}_D{D}_{S}_{E}.txt.
# Resume: restarts after the largest CK idx already in the output (subtrees are processed in increasing index).
set -euo pipefail
K=$1; J=$2; D=$3; S=$4; E=$5
DIR=$(cd "$(dirname "$0")" && pwd); SC=/root/.hermes/cache/scratch/agent-lab/claude-1
EXE=$SC/sq01b_job_${K}_${J}_${D}_${S}; gcc -O3 -march=native -o $EXE $DIR/sq01b.c
OUT=$DIR/out_mahler_k${K}_J${J}_D${D}_${S}_${E}.txt
start=$S
if [[ -s $OUT ]]; then
  if grep -q '^DONE' $OUT; then echo "already done: $OUT"; exit 0; fi
  last=$(grep '^CK' $OUT | sed 's/.*idx=\([0-9]*\).*/\1/' | sort -n | tail -1 || true)
  [[ -n $last ]] && start=$((last + 1))
  echo "# resume from idx $start $(date -u +%FT%TZ)" >> $OUT
else
  echo "# sq01b one $K $J $D $S $E  sha256(sq01b.c)=$(sha256sum $DIR/sq01b.c | cut -c1-16)  $(date -u +%FT%TZ)" > $OUT
fi
$EXE one $K $J $D $start $E >> $OUT
echo "# finished $(date -u +%FT%TZ)" >> $OUT
