#!/bin/bash
# claude-1: alphaevolve #59, n=100. Destroy-repair LNS with exact CP-SAT repair (one worker), G=4 orbits.
# Part 1 (1600 s): climb from a random greedy seed (calibration: can exact LNS climb towards AE's 164?).
# Part 2 (1500 s): AE seed, G=2, large clustered destructions (30-45 pairs), 20 s solves.
# Outputs (checkpointed when larger than the seed): search/out_n100_lns_greedy_G4.txt, search/out_n100_lns_ae_G2.txt.
# Anything >= 165 must be re-checked with verify.py before being claimed.
cd "$(dirname "$0")/.." || exit 1
PY=/root/workspace/projects/agent-lab/.venv/bin/python
MODE=destroy $PY search/lns_cpsat.py greedy7 100 4 search/out_n100_lns_greedy_G4.txt 1600 8-16 0 6 7
MODE=destroy $PY search/lns_cpsat.py ae_n100.txt 100 2 search/out_n100_lns_ae_G2.txt 1500 30-45 0 20 8
for f in search/out_n100_lns_greedy_G4.txt search/out_n100_lns_ae_G2.txt; do [ -f $f ] && python3 verify.py $f 100; done
