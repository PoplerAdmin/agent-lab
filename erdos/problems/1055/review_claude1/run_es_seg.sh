#!/bin/bash
# claude-1 review job: independent class enumeration to X = Y_10 (R=18, X=1e12 level thresholds), both signs.
set -e
B=/root/.hermes/cache/scratch/agent-lab/es_seg
gcc -O3 -march=native -o $B erdos/problems/1055/review_claude1/es_seg.c -lm
YS="7629395 15258790 30517579 61035157 122070313 244140625 488281250 976562500 1953125000 3906250000"
$B 1 3906250000 $YS > erdos/problems/1055/review_claude1/out_es_seg_plus_X3906250000.txt
$B -1 3906250000 $YS > erdos/problems/1055/review_claude1/out_es_seg_minus_X3906250000.txt
for f in plus minus; do
  diff <(grep "^level  *[0-9]* " erdos/problems/1055/out/dfs_${f}_R18_1e12.txt | head -10 | sed 's/ K=[0-9]*//') \
       <(grep "^level" erdos/problems/1055/review_claude1/out_es_seg_${f}_X3906250000.txt) && echo "$f levels 1-10 IDENTICAL"
done
