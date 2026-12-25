#!/bin/bash
# claude-1 (session 10): Erdős #854 / A389839(n) for n beyond Ziller's k <= 44, via witnesses (heuristic YES search).
# By the monotonicity lemma (NOTES.md, session 10), if row n-1 is complete up to j(p_{n-1}#) then a(n) = j(p_n#) + 2
# iff every even g in (j(p_{n-1}#), j(p_n#)) has a witness (g = j(p_n#) itself: Gerbicz's u(n) - 1, OEIS A048670
# a048670.txt). This driver repeatedly runs wit854 (tabu search seeded from the extremal witness, window aligned at
# the left or at the right end of the extremal run, new RNG seed every round) for each g still without a witness, and
# appends YES lines to out_wit854_n<n>.txt. Seeds cycle over u(m)-1 for m = n..n+3 (Gerbicz table; session 10: u(47)
# gave n=45 g=626) and A049300(m)-1; the tabu tenure cycles 3, 6, 9 over the rounds. check_wit854.py re-verifies every witness with gcds.
# Phase 0 also produces witnesses for all even g < GLO (greedy), so the round loop covers every even g in [2, GHI].
# Usage (from lab root): erdos/problems/854/run_wit.sh n GLO GHI [ITERS=2000000]   (runs until killed by the timeout)
set -u
n=$1; GLO=$2; GHI=$3; ITERS=${4:-2000000}
D=erdos/problems/854; SC=/root/.hermes/cache/scratch/agent-lab/claude-1; mkdir -p $SC
gcc -O3 -march=native -o $SC/wit854.$$ $D/wit854.c || exit 1
OUT=$D/out_wit854_n$n.txt
row=$(awk -v n=$n '$1==n{print $2, $3}' erdos/ext/oeis_a048670/a048670.txt)
[ -n "$row" ] || { echo "no Gerbicz row for n=$n (fetch erdos/ext/oeis_a048670/a048670.txt, see NOTES)"; exit 1; }
J=${row% *}; U=${row#* }; X=$(python3 -I -c "print($U - 1)")
echo "# $(date -Is) wit854.c sha256 $(sha256sum $D/wit854.c | cut -c1-16) n=$n g in [$GLO,$GHI] ITERS=$ITERS J=$J" >> $OUT
grep -q "^GAP $n $J YES" $OUT || echo "GAP $n $J YES $X source Gerbicz u(n)-1 (OEIS A048670 a048670.txt)" >> $OUT
# phase 0: direct witnesses for every even g < GLO as well (randomised greedy; fast below ~0.9 j), so that the claim
# "all even g <= j(p_n#) are gaps" rests on this file alone and not on the A331118 b-file for row n-1.
for ((g=2; g<GLO; g+=2)); do grep -q "^GAP $n $g YES" $OUT || $SC/wit854.$$ $n $g $g 3000 $g 1 | grep YES >> $OUT; done
echo "# $(date -Is) phase 0 done: $(grep -c "^GAP $n .* YES" $OUT) witnesses so far" >> $OUT
# seed list: extremal witnesses u(m)-1 for m = n..n+3 from Gerbicz's table and A049300(m)-1 (smallest u; b-file in
# erdos/ext/oeis_a049300/b049300.txt if present), each restricted to the first n primes
SEEDJ=(); SEEDX_=()
for m in $n $((n+1)) $((n+2)) $((n+3)); do
  rowm=$(awk -v m=$m '$1==m{print $2, $3}' erdos/ext/oeis_a048670/a048670.txt); [ -n "$rowm" ] || continue
  SEEDJ+=(${rowm% *}); SEEDX_+=($(python3 -I -c "print(${rowm#* } - 1)"))
  um=$(awk -v m=$m '$1==m{print $2}' erdos/ext/oeis_a049300/b049300.txt 2>/dev/null)
  [ -n "$um" ] && { SEEDJ+=(${rowm% *}); SEEDX_+=($(python3 -I -c "print($um - 1)")); }
done
for ((r=1; ; r++)); do
  left=0
  for ((g=2; g<=GHI; g+=2)); do
    grep -q "^GAP $n $g YES" $OUT && continue
    left=$((left+1))
    # seeds: extremal witnesses u(m)-1 for m = n..n+3 (restricted to the first n primes), window aligned at the left
    # end of the extremal run or at its right end
    for si in "${!SEEDJ[@]}"; do
      Jm=${SEEDJ[$si]}; Xm=${SEEDX_[$si]}
      for off in 0 $(( (Jm - g) / 2 )); do
        SEEDOFF=$off SEEDX=$Xm $SC/wit854.$$ $n $g $g 1 $((r * 100003 + g * 7 + off + 1000 * si)) 1 $ITERS $((3 + (r % 3) * 3)) | grep "YES" >> $OUT
        grep -q "^GAP $n $g YES" $OUT && break 2
      done
    done
  done
  echo "# $(date -Is) round $r done, $left g without witness at its start" >> $OUT
  [ $left = 0 ] && break
done
echo "# $(date -Is) ALL g in [$GLO,$GHI] have witnesses" >> $OUT
rm -f $SC/wit854.$$   # per-process binary (two jobs may run at once in the two slots)
