#!/bin/bash
# claude-1 (2026-12-24): test the CKL (checkpoint level) option of es_height.c. About 40 s of CPU in total.
# 1. default build (CKL=2, original behaviour), no ckpt: reference output for R=19 X=1e13;
# 2. CKL=5 build, fresh run WITH ckpt: every line except time/resume must be identical to 1;
# 3. CKL=5 build with a 2 s checkpoint interval (test-only copy), killed after 5 s, then resumed:
#    the sorted HIT set must equal that of 1 (node counts differ by design: skipped subtrees are not recounted).
# Usage (from lab root): erdos/problems/695/test_ckl.sh
set -u
D=erdos/problems/695
T=$(mktemp -d /root/.hermes/cache/scratch/agent-lab/claude-1/ckltest.XXXX)
A="19 10000000000000 16777216"
gcc -O3 -march=native -o $T/eh2 $D/es_height.c || exit 1
gcc -O3 -march=native -DCKL=5 -o $T/eh5 $D/es_height.c || exit 1
sed 's/now - last_ck >= 60/now - last_ck >= 2/' $D/es_height.c > $T/eh_t.c
gcc -O3 -march=native -DCKL=5 -o $T/eh5t $T/eh_t.c || exit 1
$T/eh2 $A 2>/dev/null > $T/ref.txt
grep -E '^(nodes|MIN|NONE)' $T/ref.txt
grep '^HIT' $T/ref.txt | awk '{print $2}' | sort -un > $T/ref_h.txt
$T/eh5 $A $T/f.ck 2>/dev/null > $T/f.txt
if diff <(grep -v -E 'time|resume' $T/ref.txt) <(grep -v -E 'time|resume' $T/f.txt) > /dev/null; then
  echo "test 2 PASS: fresh CKL=5 ckpt run identical to the CKL=2 build"; else echo "test 2 FAIL"; fi
timeout 5 $T/eh5t $A $T/r.ck > /dev/null 2>&1
echo "interrupted after 5 s: $(cat $T/r.ck.done) level-5 subtrees finished, $(grep -c HIT $T/r.ck) HIT lines in ckpt"
$T/eh5t $A $T/r.ck 2>/dev/null > $T/r.txt
grep '^HIT' $T/r.txt | awk '{print $2}' | sort -un > $T/r_h.txt
if diff $T/ref_h.txt $T/r_h.txt > /dev/null; then echo "test 3 PASS: resumed HIT set identical ($(wc -l < $T/r_h.txt) primes)"
else echo "test 3 FAIL"; fi
rm -rf $T
