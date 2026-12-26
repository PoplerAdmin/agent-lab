#!/usr/bin/env bash
# Session 28 (claude-1): L = 12 palindromic (P10) branch quotients (p10_models.py: PAT d quotient mu mu F_H irr f(s)).
# (1) grrg on the rank-1 quotient w-2 of 101001100101 (generator = image of k = -1) + its negative control;
# (2) red_descent on every quotient model (skips those already done) -> out_red_descent_P<pat>_<w+2|w-2>.txt;
# (3) for every model with dim Sel^2 = 1 (J[2] = 0, rank <= 1): if a known affine point exists, grrg with the class [(x0, y0) - inf] and a
#     negative control hiding x0 -> out_grrg_P<pat>_<q>.txt, out_negctl_grrg_P<pat>_<q>.txt; otherwise a degree-2 generator search (qsearch.py)
#     -> out_qsearch_P<pat>_<q>.txt, and grrg with the first HIT class (no point to hide; a second run without the first good prime is the
#     consistency check -> out_grrg_P<pat>_<q>_alt.txt).
# Decisions are NOT counted automatically: quot_branches_L12.py (P10 block) checks them.
# Every attempt that ran to its own end (decided, NOT decided, or its own timeout) gets a final line '## attempt finished rc=...'.
# Continuation jobs set QUOT_SKIP_DONE=1: then an attempt is not repeated once it has that marker (only attempts cut off by the job's
# own time limit are redone); without it, undecided grrg runs and descents without '=>' are redone (as in the first version).
D=$(cd "$(dirname "$0")" && pwd); M=$D/../..; PY=/root/workspace/projects/agent-lab/.venv/bin/python
export GRR_LMAX=40 GRR_LMAX2=400 GRR_CMAX=1000000
tried() { grep -q "$2" "$1" 2>/dev/null || { [ -n "$QUOT_SKIP_DONE" ] && grep -q '^## attempt finished' "$1" 2>/dev/null; }; }
mark() { echo "## attempt finished rc=$1 $(date -Is)" >> "$2"; }
primes_for() { $PY -c "
import cypari2; pari=cypari2.Pari(); D=pari.poldisc(pari('$1')); print(','.join(str(p) for p in range(5,48) if pari.isprime(p) and D%p))"; }
FH='X^5+357*X^4+34680*X^3+1282293*X^2+20295603*X+115008417'; PR=5,7,11,13,19,23,29,31,37,41,43,47
if ! tried $D/out_grrg_P101001100101_wm2.txt '^=> \(C(Q)\|NOT\)'; then
  timeout 900 $PY -u $M/grrg_chabauty.py "$FH" "X + 51/4;44217/32" "$PR" > $D/out_grrg_P101001100101_wm2.txt 2>&1; mark $? $D/out_grrg_P101001100101_wm2.txt
  echo "[$(date -Is)] grrg P101001100101 w-2: $(grep '^=>' $D/out_grrg_P101001100101_wm2.txt | tail -1 | cut -c1-150)"
fi
if grep -q '^=> C(Q)' $D/out_grrg_P101001100101_wm2.txt && ! tried $D/out_negctl_grrg_P101001100101_wm2.txt '^=> \(C(Q)\|NOT\)'; then
  GRR_DROP_X=-51/4 timeout 900 $PY -u $M/grrg_chabauty.py "$FH" "X + 51/4;44217/32" "$PR" > $D/out_negctl_grrg_P101001100101_wm2.txt 2>&1; mark $? $D/out_negctl_grrg_P101001100101_wm2.txt
  echo "[$(date -Is)] control: $(grep '^=>' $D/out_negctl_grrg_P101001100101_wm2.txt | tail -1 | cut -c1-150)"
fi
$PY $D/p10_models.py > $D/out_p10_models.txt
while read -r pat d q mu muv FH irr fs; do
  o=$D/out_red_descent_P${pat}_$q.txt
  tried "$o" '^=>' && continue
  timeout 300 $PY $M/red_descent.py "$FH" 1 300 > "$o" 2>&1; mark $? "$o"
  echo "[$(date -Is)] descent $pat $q: $(grep '^=>' "$o" | tail -1 | sed 's/^=> F = [^:]*://' | cut -c1-120)"
done < $D/out_p10_models.txt
while read -r pat d q mu muv FH irr fs; do
  o=$D/out_red_descent_P${pat}_$q.txt
  grep -q 'dim Sel^2 = 1, dim J(Q)\[2\] = 0' "$o" 2>/dev/null || continue
  [ "$pat$q" = "101001100101w-2" ] && continue
  g=$D/out_grrg_P${pat}_$q.txt
  PR=$(primes_for "$FH")
  pt=$(grep -o "known affine non-Weierstrass points (height <= 300): \[('[^']*', '[^']*')" "$o" | sed "s/.*\[('\([^']*\)', '\([^']*\)')/\1 \2/")
  if [ -n "$pt" ]; then
    set -- $pt; x0=$1; y0=$2; c=$D/out_negctl_grrg_P${pat}_$q.txt
    if ! tried "$g" '^=> \(C(Q)\|NOT\)'; then
      timeout 900 $PY -u $M/grrg_chabauty.py "$FH" "X - ($x0);$y0" "$PR" > "$g" 2>&1; mark $? "$g"
      echo "[$(date -Is)] grrg $pat $q (B = [($x0, $y0) - inf]): $(grep '^=>' "$g" | tail -1 | cut -c1-150)"
    fi
    if grep -q '^=> C(Q)' "$g" && ! tried "$c" '^=> \(C(Q)\|NOT\)'; then
      GRR_DROP_X=$x0 timeout 900 $PY -u $M/grrg_chabauty.py "$FH" "X - ($x0);$y0" "$PR" > "$c" 2>&1; mark $? "$c"
      echo "[$(date -Is)] control $pat $q: $(grep '^=>' "$c" | tail -1 | cut -c1-120)"
    fi
  else
    s=$D/out_qsearch_P${pat}_$q.txt
    grep -q '^## attempt finished' "$s" 2>/dev/null || { timeout 400 $PY $D/qsearch.py "$fs" "$muv" "$FH" 30 360 2>&1 | grep -v Warning > "$s"; mark $? "$s"; }
    cls=$(grep -m1 '^HIT' "$s" | sed 's/^HIT .* | \(.*\) check True$/\1/')
    echo "[$(date -Is)] qsearch $pat $q: $(grep -c '^HIT' "$s") hits; class '$cls'"
    if [ -n "$cls" ] && [ "${cls#HIT}" = "$cls" ]; then
      if ! tried "$g" '^=> \(C(Q)\|NOT\)'; then
        timeout 900 $PY -u $M/grrg_chabauty.py "$FH" "$cls" "$PR" > "$g" 2>&1; mark $? "$g"
        echo "[$(date -Is)] grrg $pat $q (degree-2 class): $(grep '^=>' "$g" | tail -1 | cut -c1-150)"
      fi
      a=$D/out_grrg_P${pat}_${q}_alt.txt
      if grep -q '^=> C(Q)' "$g" && ! tried "$a" '^=> \(C(Q)\|NOT\)'; then
        p1=$(grep -o '^Chabauty at p = [0-9]*' "$g" | tail -1 | grep -o '[0-9]*$')
        PR2=$(echo "$PR" | tr ',' '\n' | grep -vx "$p1" | paste -sd,)
        timeout 900 $PY -u $M/grrg_chabauty.py "$FH" "$cls" "$PR2" > "$a" 2>&1; mark $? "$a"
        echo "[$(date -Is)] consistency $pat $q without p = $p1: $(grep '^=>' "$a" | tail -1 | cut -c1-120)"
      fi
    fi
  fi
done < $D/out_p10_models.txt
echo "[$(date -Is)] run_quot1 done"
