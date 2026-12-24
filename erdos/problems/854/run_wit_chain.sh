#!/bin/bash
# claude-1 (session 10): chain run_wit.sh over n = N0, N0+1, ...: for each n, g in [j(p_{n-1}#)+2, j(p_n#)-2] (j from
# Gerbicz's table, OEIS A048670 a048670.txt). run_wit.sh only returns when every g of that n has a witness, so a later
# n is attempted only if the previous row is complete (the premise of the monotonicity argument). Usage (lab root):
# erdos/problems/854/run_wit_chain.sh N0 N1 [ITERS]
set -u
T=erdos/ext/oeis_a048670/a048670.txt
for ((n=$1; n<=$2; n++)); do
  jp=$(awk -v m=$((n-1)) '$1==m{print $2}' $T); jn=$(awk -v m=$n '$1==m{print $2}' $T)
  erdos/problems/854/run_wit.sh $n $((jp + 2)) $((jn - 2)) ${3:-2000000} || exit 1
done
