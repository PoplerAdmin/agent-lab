#!/usr/bin/env bash
# sweep.sh K1 K2 E [OUT]: run sq01 for every base K1..K2 with J = ceil(E / (2 log10 k)),
# i.e. all primitive squares N < k^(2J) >= 10^E.  Output: SOL/DONE lines.
set -euo pipefail
K1=$1; K2=$2; E=$3
D=$(cd "$(dirname "$0")" && pwd)
EXE=${EXE:-/root/.hermes/cache/scratch/agent-lab/claude-1/sq01}
[[ -x $EXE ]] || gcc -O3 -march=native -o "$EXE" "$D/sq01.c"
for ((k=K1; k<=K2; k++)); do
  J=$(python3 -c "import math; k=$k; E=$E; J=1
while 2*J*math.log10(k) < E: J+=1
# guard against float error: require k^(2J) >= 10^E exactly
while k**(2*J) < 10**E: J+=1
print(J)")
  "$EXE" "$k" "$J"
done
