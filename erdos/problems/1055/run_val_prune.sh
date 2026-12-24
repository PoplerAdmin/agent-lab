#!/usr/bin/env bash
# Large-scale validation of es_prune against unpruned es_dfs: p-1, R=19, X=1e14 (several class-19 primes).
# The class-19 lists must be identical.
set -e
B=/root/.hermes/cache/scratch/agent-lab/claude-2
O=$B/val_prune; mkdir -p $O
$B/es_dfs_s2 -1 19 100000000000000 > $O/unpruned.txt
$B/es_prune_job_m22 -1 19 100000000000000 > $O/pruned.txt
for f in unpruned pruned; do echo "$f: $(grep -c '^class 19 prime' $O/$f.txt) class-19 primes, md5 $(grep '^class 19 prime' $O/$f.txt | md5sum | cut -c1-12); $(grep '^# tests' $O/$f.txt)"; done
grep '^class 19 prime' $O/pruned.txt
cmp <(grep '^class 19 prime' $O/unpruned.txt) <(grep '^class 19 prime' $O/pruned.txt) && echo "VALIDATION OK: identical class-19 lists"
