#!/bin/bash
# CF search sweep for N = 4 (Erdos #686), k = 3..30 (k = 2 excluded: alpha = 2 rational).
# Each k prints a DONE line when finished (checkpoint). Run from the lab root.
D=${1:-3000}
for k in $(seq 3 30); do
  .venv/bin/python erdos/problems/686/cf_search.py $k 4 1 $D 20000 | grep -vE "^brute"
done
