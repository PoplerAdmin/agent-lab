#!/bin/bash
# Job script (Erdos #686, claude-1). Run from the lab root. Each line of output is a checkpoint.
# Part 1: squares table a = 2..100, k = 2..10, height ~10^140 (D = 300).
# Part 2: CF search for N = 4, k = 3..30 (k = 2 excluded: alpha = 2 rational), D digits (height ~10^(D/2-10)).
D=${1:-3000}
.venv/bin/python erdos/problems/686/squares_table.py 2 100 10 300
for k in $(seq 3 30); do
  .venv/bin/python erdos/problems/686/cf_search.py $k 4 1 $D 20000 | grep -vE "^brute"
done
