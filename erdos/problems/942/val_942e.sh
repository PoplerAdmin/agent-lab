#!/bin/bash
# claude-1 (session 9): validate pw942e.c (bucket sieve) against pw942d.c (validated against pw942c, see NOTES.md).
# For each case: identical sorted BIG lists (k, h for h >= HMIN) and identical candidate counts (h_R >= HMIN - NS;
# R is the same set in both programs, so the counts must agree). Parameter extremes stress the A/B/C boundaries:
# YAF (A/B split), Y2F (B/C split), LOG2SEG (bucket count), and the -DREF build (exact floor everywhere).
# Usage (from lab root): erdos/problems/942/val_942e.sh   -> prints one PASS/FAIL line per case and OVERALL.
set -u
D=erdos/problems/942
SC=/root/.hermes/cache/scratch/agent-lab/claude-1/val942e; mkdir -p $SC
gcc -O3 -march=native -o $SC/d $D/pw942d.c -lm && gcc -O3 -march=native -o $SC/e $D/pw942e.c -lm \
  && gcc -O3 -march=native -DREF -o $SC/eref $D/pw942e.c -lm || { echo BUILD FAIL; exit 1; }
fail=0
run() {  # K0 K1 HMIN NS LG Y2F YAF BIN
  local K0=$1 K1=$2 H=$3 NS=$4 LG=$5 Y2F=$6 YAF=$7 BIN=$8
  rm -f ./- ./-.tmp; NS=$NS $SC/d $K0 $K1 $H - $LG > $SC/d.out 2>&1; rm -f ./- ./-.tmp
  NS=$NS Y2F=$Y2F YAF=$YAF $SC/$BIN $K0 $K1 $H - $LG > $SC/e.out 2>&1
  local bd=$(grep '^BIG' $SC/d.out | sort | sha256sum | cut -c1-16) be=$(grep '^BIG' $SC/e.out | sort | sha256sum | cut -c1-16)
  local nd=$(grep -c '^BIG' $SC/d.out) cd=$(grep -o 'candidates [0-9][0-9]*' $SC/d.out) ce=$(grep -o 'candidates [0-9][0-9]*' $SC/e.out)
  local ok=PASS; [ "$bd" = "$be" ] && [ "$cd" = "$ce" ] && grep -q '^DONE' $SC/e.out || { ok=FAIL; fail=1; }
  echo "$ok [$K0,$K1) HMIN=$H NS=$NS lg=$LG Y2F=$Y2F YAF=$YAF $BIN: BIG=$nd ($bd vs $be) $cd / $ce"
}
# pw942d has no "-" convention: it writes (and would resume from!) a checkpoint file literally named "-", so the runs
# happen inside $SC and that file is deleted before and after every pw942d run.
cd $SC && SC=. && D=/root/workspace/projects/agent-lab/$D
run 0 500000000 9 4 19 8 0.5 e
run 0 500000000 9 6 16 1 0.05 e
run 78000000000 78150000000 12 10 19 8 0.5 e
run 78000000000 78150000000 10 5 14 30 2 e
run 1000000000000 1000200000000 8 6 19 8 0.5 e
run 1000000000000 1000200000000 9 4 17 2 4 e
run 1000000000000 1000050000000 8 6 19 8 0.5 eref
run 1000000000000 1000100000000 9 4 19 8 0.01 e
run 300000000000 300080000000 9 4 16 8 0.5 e
run 2000000000 2600000000 9 7 19 0.5 0.5 e
run 5000000000000 5000100000000 8 5 19 8 0.5 e
rm -f ./- ./-.tmp
echo "OVERALL: $([ $fail = 0 ] && echo ALL PASS || echo FAILURES)"
