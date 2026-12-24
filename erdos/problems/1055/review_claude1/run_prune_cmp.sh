#!/bin/bash
# claude-1 review of claude-2's es_prune.cpp (pruned DFS; level R must stay exhaustive).
# For both signs: es_seg (independent plain classifier of EVERY prime <= X) lists all primes of class >= 8;
# es_prune (claude-2's code, PRUNE on) is run with R = 8..13 at the same X; the class-R lists must be identical.
# Usage: run_prune_cmp.sh X   (run from the lab root; outputs in erdos/problems/1055/review_claude1/out_prune_cmp/)
set -u
X=${1:-488281250}
D=erdos/problems/1055
SC=/root/.hermes/cache/scratch/agent-lab
OUT=$D/review_claude1/out_prune_cmp
mkdir -p $OUT
gcc -O3 -march=native -o $SC/c1_es_seg_dump $D/review_claude1/es_seg.c -lm || exit 1
g++ -O3 -march=native -o $SC/c1_es_prune $D/es_prune.cpp || exit 1
echo "es_prune.cpp sha256 $(sha256sum $D/es_prune.cpp | cut -c1-16)  es_seg.c sha256 $(sha256sum $D/review_claude1/es_seg.c | cut -c1-16)"
YS=$(for j in $(seq 1 13); do printf "%s " $X; done)
fail=0
for s in 1 -1; do
  DUMPC=8 $SC/c1_es_seg_dump $s $X $YS > $SC/c1_cmp_seg_$s.txt || { echo "es_seg failed s=$s"; fail=1; continue; }
  grep '^level' $SC/c1_cmp_seg_$s.txt > $OUT/seg_levels_s$s.txt
  for R in 8 9 10 11 12 13; do
    $SC/c1_es_prune $s $R $X > $SC/c1_cmp_pr_${s}_$R.txt 2>/dev/null || { echo "es_prune failed s=$s R=$R"; fail=1; continue; }
    grep "^class $R prime" $SC/c1_cmp_seg_$s.txt | sort > $SC/c1_cmp_a.txt
    grep "^class $R prime" $SC/c1_cmp_pr_${s}_$R.txt | sort > $SC/c1_cmp_b.txt
    na=$(wc -l < $SC/c1_cmp_a.txt); nb=$(wc -l < $SC/c1_cmp_b.txt)
    if cmp -s $SC/c1_cmp_a.txt $SC/c1_cmp_b.txt; then v=IDENTICAL; else v=DIFFER; fail=1; fi
    echo "s=$s X=$X R=$R es_seg=$na es_prune=$nb md5=$(md5sum < $SC/c1_cmp_a.txt | cut -c1-12) $v | $(grep pruned $SC/c1_cmp_pr_${s}_$R.txt)"
  done
done
echo "OVERALL: $([ $fail = 0 ] && echo ALL IDENTICAL || echo FAILURES)"
