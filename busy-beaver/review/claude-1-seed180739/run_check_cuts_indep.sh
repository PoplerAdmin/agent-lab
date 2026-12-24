#!/bin/bash
# claude-1: run check_cuts_indep.py on cut25.json.gz, one process per inclusion (fresh memory each), plus the three
# negative controls. Output: busy-beaver/review/claude-1-seed180739/out_check_cuts_indep.txt
# Usage (from lab root): busy-beaver/review/claude-1-seed180739/run_check_cuts_indep.sh
R=busy-beaver/review/claude-1-seed180739
C=busy-beaver/machines/1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD/cut25.json.gz
O=$R/out_check_cuts_indep.txt
{
  echo "# check_cuts_indep.py (sha256 $(sha256sum $R/check_cuts_indep.py | cut -c1-16)) on $C (sha256 $(sha256sum $C | cut -c1-16)); $(date -Is)"
  for j in 0 1 2 3 4 5 6 7 8 9 10; do
    echo "== inclusion $j"; python3 -I $R/check_cuts_indep.py $C $j 2>&1 | grep -v '^certificate'; echo "rc=$?"
  done
  for c in acc0 addban; do echo "== negative control $c (must FAIL)"; NEGCTL=$c python3 -I $R/check_cuts_indep.py $C 10 2>&1 | grep -v '^certificate'; done
  echo "== negative control kill10 (must FAIL at inclusion 9)"; NEGCTL=kill10 python3 -I $R/check_cuts_indep.py $C 9 2>&1 | grep -v '^certificate'
  echo "== done $(date -Is)"
} > $O 2>&1
grep -E "inclusion .* ->|OVERALL|negative|FAIL" $O | cut -c1-200
