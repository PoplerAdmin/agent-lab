#!/usr/bin/env bash
# run_mitm.sh K D JL MS H S E: mitm01 restricted to depth-H top subtrees [S,E), resumable (restarts after the last CK idx).
# Output: out_mitm_k{K}_D{D}_H{H}_{S}_{E}.txt
set -euo pipefail
K=$1; D=$2; JL=$3; MS=$4; H=$5; S=$6; E=$7
DIR=$(cd "$(dirname "$0")" && pwd); SC=/root/.hermes/cache/scratch/agent-lab/claude-1
EXE=$SC/mitm01_job_${K}_${D}_${S}; gcc -O3 -march=native -o $EXE $DIR/mitm01.c
OUT=$DIR/out_mitm_k${K}_D${D}_H${H}_${S}_${E}.txt
start=$S
if [[ -s $OUT ]]; then
  if grep -q '^DONE' $OUT; then echo "already done: $OUT"; exit 0; fi
  last=$(grep '^CK' $OUT | sed 's/.*idx=\([0-9]*\).*/\1/' | sort -n | tail -1 || true)
  [[ -n $last ]] && start=$((last + 1))
  echo "# resume from idx $start $(date -u +%FT%TZ)" >> $OUT
else
  echo "# mitm01 $K $D $JL $MS $H $S $E  sha256(mitm01.c)=$(sha256sum $DIR/mitm01.c | cut -c1-16)  $(date -u +%FT%TZ)" > $OUT
fi
$EXE $K $D $JL $MS $H $start $E >> $OUT
echo "# finished $(date -u +%FT%TZ)" >> $OUT
