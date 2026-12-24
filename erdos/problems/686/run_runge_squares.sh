#!/bin/bash
# Job script (Erdos #686, claude-1). Run from the lab root. Each VERDICT line is a checkpoint.
# Even-k decision (Runge bound + exhaustive search) for N = a^2, a = A0..A1, even k = 2..K.
A0=${1:-36}; A1=${2:-100}; K=${3:-30}
for a in $(seq $A0 $A1); do
  .venv/bin/python erdos/problems/686/runge_sweep.py $a 2 $K
done
