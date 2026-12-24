#!/bin/bash
# claude-1 (session 10): validate pw942f.c (fixed-point part A, 64-byte scan) against pw942e.c (validated against
# pw942d by val_942e.sh, which was validated against pw942c and, through it, the exact pw942/-DREF builds).
# For each case: identical sorted BIG lists (k, h for h >= HMIN) and identical candidate counts (same R set in both).
# "fchk" = pw942f built with -DCHECKA: every fixed-point floor is compared with the exact 128-bit floor (must be 0
# mismatches, else the program exits 6 and the case FAILs because DONE is missing).
# Usage (from lab root): erdos/problems/942/val_942f.sh   -> one PASS/FAIL line per case and OVERALL.
set -u
D=$(cd "$(dirname "$0")" && pwd)
SC=/root/.hermes/cache/scratch/agent-lab/claude-1/val942f; mkdir -p $SC
gcc -O3 -march=native -o $SC/e $D/pw942e.c -lm && gcc -O3 -march=native -o $SC/f $D/pw942f.c -lm \
  && gcc -O3 -march=native -DCHECKA -o $SC/fchk $D/pw942f.c -lm || { echo BUILD FAIL; exit 1; }
fail=0
run() {  # K0 K1 HMIN NS LG Y2F YAF BIN
  local K0=$1 K1=$2 H=$3 NS=$4 LG=$5 Y2F=$6 YAF=$7 BIN=$8
  NS=$NS Y2F=$Y2F YAF=$YAF $SC/e $K0 $K1 $H - $LG > $SC/e.out 2>&1
  NS=$NS Y2F=$Y2F YAF=$YAF $SC/$BIN $K0 $K1 $H - $LG > $SC/f.out 2>&1
  local be=$(grep '^BIG' $SC/e.out | sort | sha256sum | cut -c1-16) bf=$(grep '^BIG' $SC/f.out | sort | sha256sum | cut -c1-16)
  local ne=$(grep -c '^BIG' $SC/e.out) ce=$(grep -o 'candidates [0-9][0-9]*' $SC/e.out) cf=$(grep -o 'candidates [0-9][0-9]*' $SC/f.out)
  local ok=PASS; [ "$be" = "$bf" ] && [ "$ce" = "$cf" ] && grep -q '^DONE' $SC/e.out && grep -q '^DONE' $SC/f.out || { ok=FAIL; fail=1; }
  echo "$ok [$K0,$K1) HMIN=$H NS=$NS lg=$LG Y2F=$Y2F YAF=$YAF $BIN: BIG=$ne ($be vs $bf) $ce / $cf $(grep -o 'fixed-fallbacks [0-9]*' $SC/f.out) $(grep -o 'CHECKA mismatches [0-9]*' $SC/f.out)"
}
run 0 500000000 9 4 19 8 0.5 fchk
run 0 500000000 9 6 16 1 0.05 f
run 78000000000 78150000000 12 10 19 8 0.5 f
run 78000000000 78150000000 10 5 14 30 2 fchk
run 1000000000000 1000200000000 8 6 19 8 0.5 f
run 1000000000000 1000200000000 9 4 17 2 4 fchk
run 1000000000000 1000100000000 9 4 19 8 0.01 f
run 300000000000 300080000000 9 4 16 8 0.5 f
run 2000000000 2600000000 9 7 19 0.5 0.5 fchk
run 5000000000000 5000100000000 8 5 19 8 0.5 fchk
run 1000000000000 1004000000000 10 8 18 8 2 f
run 3000000000000 3001000000000 9 6 18 8 2 fchk
run 12000000000000 12000300000000 9 6 18 8 2 fchk
run 100000000000 100400000000 9 8 18 8 2 f
echo "OVERALL: $([ $fail = 0 ] && echo ALL PASS || echo FAILURES)"
