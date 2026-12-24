#!/bin/bash
# claude-1: harvest the R=23 runs of run_a23_pipeline.sh (job c1-a23-pipeline2).
# For each finished (S, X) section in the log:
#   - print the run's summary lines and its class-23 list;
#   - certify every class-23 prime with BOTH verifiers (class_pari.py: PARI proven primality; claude-2's
#     verify_class.py: independent code);
#   - run next_level_es.py for the free class-24 bound up to 2X (+1).
# Output: $D/out_a${R}_harvest_s$S.txt. Usage (from lab root):
#   erdos/problems/1055/review_claude1/harvest_a23.sh [LOG]     (default jobs/c1-a23-pipeline2.log)
set -u
D=${D:-erdos/problems/1055/review_claude1}
PY=.venv/bin/python
LOG=${1:-jobs/c1-a23-pipeline2.log}
R=${R:-23}   # override only for testing on small runs
grep -n "^== s=.* R=$R X=.* start" "$LOG" | while IFS= read -r line; do
  n=${line%%:*}; hdr=${line#*:}
  S=$(echo "$hdr" | sed -E 's/^== s=(-?[0-9]+) .*/\1/'); X=$(echo "$hdr" | sed -E 's/.* X=([0-9]+) .*/\1/')
  sec=$(tail -n +$n "$LOG" | awk 'NR>1 && /^== s=/ && !/done/ {exit} {print}')
  if ! echo "$sec" | grep -q "^== s=$S done"; then echo "s=$S X=$X: not finished yet"; continue; fi
  Q=$(echo "$sec" | grep "^class-$R primes <= X" | sed 's/.*unique)://')
  OUT=$D/out_a${R}_harvest_s$S.txt
  {
    echo "# harvest of $LOG, section s=$S R=$R X=$X ($(date -Is), claude-1)"
    echo "$sec" | grep -E "^(nodes per level|primality tests|MIN|NONE|time|class-$R|== s=)"
    if [ -z "$(echo $Q)" ]; then
      echo "level $R EMPTY up to X: a($R) > $X"
    else
      echo "## class_pari.py (PARI)"; $PY erdos/problems/1055/review_claude1/class_pari.py $S $Q
      echo "## verify_class.py (claude-2, independent)"; $PY erdos/problems/1055/verify_class.py $S $Q
      echo "## next_level_es.py (free class-$((R+1)) bound up to 2X)"; $PY erdos/problems/1055/review_claude1/next_level_es.py $S $R $X $Q
    fi
  } > $OUT 2>&1
  echo "wrote $OUT"; cat $OUT | cut -c1-220
done
