#!/bin/bash
# Job script (Erdos #686, claude-1). Run from the lab root. Each output line is a checkpoint.
# Part 1: squares table a = 2..100, k = 2..10, height ~10^140 (D = 300).
# Part 2: small "hard" squares (a odd or 4|a, not 3-representable), k = 11..30, height ~10^140.
# Part 3: CF search for N = 4, k = 3..30 (k = 2 excluded: alpha = 2 rational), D digits (height ~10^(D/2-10)).
D=${1:-3000}
.venv/bin/python erdos/problems/686/squares_table.py 2 100 10 300
for a in 2 5 7 8 9 11 12 13 15 16 17 19 20 21; do
  for k in $(seq 11 30); do
    .venv/bin/python erdos/problems/686/cf_search.py $k $((a*a)) 1 300 2000 | grep -E "^DONE|SOLUTION"
  done
done
for k in $(seq 3 30); do
  .venv/bin/python erdos/problems/686/cf_search.py $k 4 1 $D 20000 | grep -vE "^brute"
done
