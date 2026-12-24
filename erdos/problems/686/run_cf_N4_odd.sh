#!/bin/bash
# Job script (Erdos #686, claude-1): CF/Worley search for N = 4, odd k = K0..K1 (step 2), D digits
# (height ~10^(D/2-10)). Each DONE line is a checkpoint.
K0=${1:-31}; K1=${2:-101}; D=${3:-300}
for k in $(seq $K0 2 $K1); do
  .venv/bin/python erdos/problems/686/cf_search.py $k 4 1 $D 2000 | grep -E "^DONE|SOLUTION"
done
