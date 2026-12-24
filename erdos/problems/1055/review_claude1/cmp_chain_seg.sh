#!/bin/bash
# claude-1: compare es_chain (independent pruned DFS) with es_seg (independent plain classifier of every prime <= X).
# For R = 1..13 and both signs at X = 1e8: count/min/max of class-R primes <= X must equal es_seg's level lines,
# and for R >= 8 the full sorted lists must be identical to es_seg's DUMPC lists.
# Usage (from lab root): erdos/problems/1055/review_claude1/cmp_chain_seg.sh
set -u
D=erdos/problems/1055/review_claude1
SC=/root/.hermes/cache/scratch/agent-lab
X=100000000
gcc -O3 -march=native -o $SC/es_chain $D/es_chain.c || exit 1
gcc -O3 -march=native -o $SC/c1_es_seg_dump $D/es_seg.c -lm || exit 1
YS=$(for j in $(seq 1 13); do printf "%s " $X; done)
fail=0
for s in ${SIGNS:-1 -1}; do
  if [ -n "${REUSE:-}" ] && [ -s $SC/c1_cmp_seg_$s.txt ]; then   # dump from run_prune_cmp.sh 1e8 (same es_seg, same X)
    cp $SC/c1_cmp_seg_$s.txt $SC/c1_chaincmp_seg_$s.txt; echo "reusing es_seg dump $SC/c1_cmp_seg_$s.txt"
  else
    DUMPC=8 $SC/c1_es_seg_dump $s $X $YS > $SC/c1_chaincmp_seg_$s.txt || { echo "es_seg failed"; fail=1; continue; }
  fi
  for R in ${RS:-$(seq 1 13)}; do
    $SC/es_chain $s $R $X 1048576 > $SC/c1_chaincmp_ch.txt 2>/dev/null || { echo "es_chain failed s=$s R=$R"; fail=1; continue; }
    grep '^HIT' $SC/c1_chaincmp_ch.txt | awk '{print $2}' | sort -n > $SC/c1_chaincmp_b.txt
    nb=$(wc -l < $SC/c1_chaincmp_b.txt); mnb=$(head -1 $SC/c1_chaincmp_b.txt); mxb=$(tail -1 $SC/c1_chaincmp_b.txt)
    lv=$(grep "^level *$R " $SC/c1_chaincmp_seg_$s.txt)
    [ $nb = 0 ] && { mnb=0; mxb=0; }
    want="count=$nb min=$mnb max=$mxb"
    if echo "$lv" | grep -q "$want\$"; then v=COUNTS-OK; else v=COUNTS-DIFFER; fail=1; fi
    if [ $R -ge 8 ]; then
      grep "^class $R prime" $SC/c1_chaincmp_seg_$s.txt | awk '{print $4}' | sort -n > $SC/c1_chaincmp_a.txt
      if cmp -s $SC/c1_chaincmp_a.txt $SC/c1_chaincmp_b.txt; then v="$v LIST-IDENTICAL"; else v="$v LIST-DIFFER"; fail=1; fi
    fi
    echo "s=$s R=$R es_chain: $want | es_seg: $lv | $v"
  done
done
echo "OVERALL: $([ $fail = 0 ] && echo ALL AGREE || echo FAILURES)"
