#!/usr/bin/env bash
# Session 30 (claude-1): reproduce L12/out_find_gen_t_cand_s30.txt (generator sets for the 42 open L = 12 (x+1)|f patterns that had
# rank bounds [1,2], [1,3], [1,4]). ~4 s of divfilter per pattern (~3 min total: run through bin/run-job), then the exact stage.
# Boxes: deg 2 c <= 40 |coef| <= 80; deg 3 c <= 8 |coef| <= 25; deg 4 c <= 2 |coef| <= 12; deg 5 monic |coef| <= 6.
# divfilter validation: on 100100100111 (deg 3, monic, B = 10) its only survivor is the known generator X^3 + X^2 - 1.
set -e
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
SC=${SC:-/root/.hermes/cache/scratch/agent-lab/claude-1/cand30}
mkdir -p "$SC"
gcc -O3 -march=native -o "$SC/divfilter" "$D/divfilter.c"
R2="100000111101 100001001111 100010110101 100011001101 100101100011 100110001101 100111001001 100111110011 101001010011 101100011001 101100110001 101101000011 101110000101 101111000001 110001101111 110011000011 110011001001 110011100111 110011101101 110110110011 111000010011 111001101101 111010010001 111011000111 111100011011 111100111001"
R3="100100001111 100101111011 100111111111 101100000111 101100001101 101100011111 101100111101 101111110111 110001101001 111000001101 111001111111 111110111101"
R4="100011011001 100110110111 110000100111 111001110011"
for p in $R2 $R3 $R4; do
  c=$(echo "$p" | rev | sed 's/./& /g')
  { "$SC/divfilter" 2 1 40 80 $c; "$SC/divfilter" 3 1 8 25 $c; "$SC/divfilter" 4 1 2 12 $c; "$SC/divfilter" 5 1 1 6 $c; } > "$SC/cand_$p.txt" 2> "$SC/log_$p.txt"
done
{ FG_NT=3 FG_CAND="$SC/cand_{pat}.txt" $PY "$D/find_gen_t.py" 0 200 $R2
  FG_NT=4 FG_CAND="$SC/cand_{pat}.txt" $PY "$D/find_gen_t.py" 0 200 $R3
  FG_NT=5 FG_CAND="$SC/cand_{pat}.txt" $PY "$D/find_gen_t.py" 0 200 $R4; } 2>&1 | grep -v '^PARI'
