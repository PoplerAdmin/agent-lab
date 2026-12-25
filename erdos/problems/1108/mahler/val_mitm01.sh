#!/usr/bin/env bash
# val_mitm01.sh: mitm01 must give exactly sq01's SOL set on many (k, D, JL, MS) choices; split mode must partition
# the full run; mitm_sweep.py must equal the sq01 sweep for k = 6..40, N < 10^30. Prints OVERALL: ALL OK.
set -uo pipefail
D0=$(cd "$(dirname "$0")" && pwd); SC=/root/.hermes/cache/scratch/agent-lab/claude-1
SRC=${SRC:-mitm01.c}; echo "# SRC=$SRC"; gcc -O3 -march=native -o $SC/sq01 $D0/sq01.c && gcc -O3 -march=native -o $SC/mitm01_val $D0/$SRC || { echo BUILD FAIL; exit 1; }
M=$SC/mitm01_val; S=$SC/sq01; ok=1
sols() { grep '^SOL' | sed 's/ RECHECK_FAIL/ RECHECK_FAIL/' | sort; }
for a in "5 20 10 6" "5 22 12 7" "5 24 14 8" "5 24 8 8" "5 24 16 3" "5 16 8 0" "5 24 1 0" "7 14 8 5" "8 14 8 5" "12 10 6 4" "6 18 10 6" "3 12 6 4" "4 12 6 4" "72 4 2 1" "9 12 7 4" "10 12 7 4" "16 10 6 3" "30 8 5 3" "36 8 5 3" "11 13 8 5"; do
  set -- $a; x=$($M $1 $2 $3 $4 2>/dev/null | sols); y=$($S $1 $2 | sols)
  if [[ "$x" == "$y" ]] && ! echo "$x" | grep -q RECHECK_FAIL; then echo "IDENT k=$1 D=$2 JL=$3 MS=$4 ($(echo "$x" | grep -c SOL) sols)"; else echo "DIFFER k=$1 D=$2 JL=$3 MS=$4"; ok=0; fi
done
full=$($M 5 28 20 11 2>/dev/null | sols); u=$( { $M 5 28 20 11 8 0 300; $M 5 28 20 11 8 300 700; $M 5 28 20 11 8 700 999999; } 2>/dev/null )
nck=$(echo "$u" | grep -c '^CK'); tot=$($M 5 28 20 11 8 0 0 2>/dev/null | sed 's/.*depthH_nodes=//')
if [[ "$full" == "$(echo "$u" | sols)" && "$nck" == "$tot" ]]; then echo "SPLIT k=5 D=28 H=8: identical, $nck CK = $tot subtrees"; else echo "SPLIT DIFFER"; ok=0; fi
python3 -I $D0/mitm_sweep.py $M 6 40 30 > /tmp/c1_vm_sw.txt
a=$(grep '^SOL' /tmp/c1_vm_sw.txt | sort); b=$(grep -h '^SOL' $D0/out_sweep_5_300_E30.txt | awk '{split($2,q,"="); if (q[2]>=6 && q[2]<=40) print}' | sort)
if [[ "$a" == "$b" && $(grep -c '^DONE' /tmp/c1_vm_sw.txt) -eq 35 ]] && ! grep -q ERROR /tmp/c1_vm_sw.txt; then echo "SWEEP mitm 6..40 E30 identical to sq01 sweep"; else echo "SWEEP DIFFER"; ok=0; fi
[[ $ok -eq 1 ]] && echo "OVERALL: ALL OK" || echo "OVERALL: FAIL"
