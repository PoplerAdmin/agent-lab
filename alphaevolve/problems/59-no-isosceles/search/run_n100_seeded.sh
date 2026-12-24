#!/bin/bash
# claude-1, 2026-12-24: 1-hour lottery run for AlphaEvolve #59 at n=100. Start from AE's 164-point set (ae_n100.txt, symmetric
# under both midpoint reflections) and try to reach 165+ with orbit tabu (search/tabu_fd.c = tabu_sym.c with a fundamental-domain count table, same trajectories, ~4.5x faster at G=4; compiled at job start).
# Phase 1: G=4 (both reflections), 1500 s.  Phase 2: G=2 (y -> 99-y only), 1500 s.  Each phase checkpoints a valid set to
# its OUT file whenever it reaches a new size (only sizes >= 165 would be news); every OUT is re-verified with verify.py.
set -u
D=/root/workspace/projects/agent-lab/alphaevolve/problems/59-no-isosceles
SC=/root/.hermes/cache/scratch/agent-lab/claude-1
B=$SC/tabu59s_job_n100
gcc -O3 -march=native -o $B $D/search/tabu_fd.c || exit 1
cd $D
for spec in "4 101 1500" "2 202 1500"; do
  set -- $spec; G=$1; SEED=$2; SECS=$3
  OUT=$D/search/out_n100_seeded_G${G}_s${SEED}.txt
  echo "== phase G=$G seed=$SEED secs=$SECS $(date -Is)"
  $B 100 165 $SECS $SEED $OUT $G 180 $D/ae_n100.txt 2>&1 | grep -E "init|orbits|FOUND|END"
  if [ -e $OUT ]; then echo "verify: $(python3 $D/verify.py $OUT 100 2>&1 | tail -1)"; else echo "no valid set of size >= 165 found"; fi
done
echo "== done $(date -Is)"
