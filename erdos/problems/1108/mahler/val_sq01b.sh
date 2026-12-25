#!/usr/bin/env bash
# val_sq01b.sh: sq01b must reproduce sq01 exactly (SOL sets), its split mode must partition the full run,
# and its sweep mode must agree with per-base runs. Prints OVERALL: ALL OK on success.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); SC=/root/.hermes/cache/scratch/agent-lab/claude-1
gcc -O3 -march=native -o $SC/sq01 $D/sq01.c && gcc -O3 -march=native -o $SC/sq01b $D/sq01b.c || { echo "BUILD FAIL"; exit 1; }
ok=1
sols() { grep '^SOL' | sed 's/ RECHECK_FAIL//' | sort; }
# 1. identity with sq01 on many bases (incl. even, square, prime-power and highly composite bases)
for k in 3 4 5 6 7 8 9 10 11 12 15 16 24 25 27 30 32 36 48 60 64 72 81 99 120 125 128 210 243 720 1001 1024; do
  for J in 4 7; do
    a=$($SC/sq01 $k $J | sols); b=$($SC/sq01b one $k $J | sols)
    if [[ "$a" != "$b" ]]; then echo "DIFFER k=$k J=$J"; ok=0; fi
  done
done
echo "1: identity sq01 vs sq01b (32 bases x J=4,7) done"
for kJ in "5 24" "6 20" "7 18" "8 16" "12 12"; do
  set -- $kJ; a=$($SC/sq01 $1 $2 | sols); b=$($SC/sq01b one $1 $2 | sols)
  if [[ "$a" != "$b" ]]; then echo "DIFFER k=$1 J=$2"; ok=0; else echo "  k=$1 J=$2 identical ($(echo "$a" | grep -c SOL) sols)"; fi
done
# 2. split mode: union over ranges = full run; CK indices cover exactly [0, #depth-D nodes)
full=$($SC/sq01b one 5 20 | sols)
part=$( { $SC/sq01b one 5 20 6 0 20; $SC/sq01b one 5 20 6 20 41; $SC/sq01b one 5 20 6 41 1000; } )
u=$(echo "$part" | sols); nck=$(echo "$part" | grep -c '^CK')
if [[ "$full" != "$u" || $nck -ne 64 ]]; then echo "SPLIT DIFFER (ck=$nck)"; ok=0; else echo "2: split k=5 J=20 D=6: identical, 64 CK lines"; fi
full=$($SC/sq01b one 12 9 | sols); u=$( { $SC/sq01b one 12 9 3 0 5; $SC/sq01b one 12 9 3 5 99999; } | sols)
[[ "$full" == "$u" ]] && echo "   split k=12 J=9 D=3 identical" || { echo "SPLIT DIFFER k=12"; ok=0; }
# 3. sweep mode vs per-base sq01 runs with the same J (E = 16)
sw=$($SC/sq01b sweep 5 200 16 | sols)
pb=$(for k in $(seq 5 200); do J=$(python3 -c "
k=$k; J=1
while k**(2*J) < 10**16: J+=1
print(J)"); $SC/sq01 $k $J; done | sols)
[[ "$sw" == "$pb" ]] && echo "3: sweep 5..200 E=16 identical to per-base sq01 ($(echo "$sw" | grep -c SOL) sols)" || { echo "SWEEP DIFFER"; ok=0; }
# 4. CRT roots vs brute force for k up to 3000 (count of SOL-independent check: roots via sq01b J=1 nodes)
bad=$(python3 - <<'PY'
import subprocess
bad=0
for k in range(3,3001):
    want=sum(1 for r in range(1,k) if r*r%k==1)
    out=subprocess.run(['/root/.hermes/cache/scratch/agent-lab/claude-1/sq01b','one',str(k),'1'],capture_output=True,text=True).stdout
    n=int(out.split('nodes=')[1].split()[0])
    if n!=want: bad+=1
print(bad)
PY
)
[[ $bad -eq 0 ]] && echo "4: CRT root counts = brute force for k = 3..3000" || { echo "ROOTS DIFFER ($bad)"; ok=0; }
# 5. brute force (independent Python) on small cases
python3 -I $D/brute_sq01.py $SC/sq01 5 12 10 | tail -1 | grep -q 'ALL OK' && echo "5: brute k=5..12 J=10 OK" || { echo "BRUTE FAIL"; ok=0; }
# 6. large bases: sweep mode must pick the same J as Python (least J with k^(2J) >= 10^E) -> identical node counts
#    with 'one k J' (regression test for the u128 overflow in the J loop, fixed in session 15)
for kk in 2700000 9999991 15848931; do
  J=$(python3 -c "
k=$kk; J=1
while k**(2*J) < 10**36: J+=1
print(J)")
  a=$($SC/sq01b sweep $kk $kk 36 | grep '^DONE' | sed 's/.*nodes=//'); b=$($SC/sq01b one $kk $J | grep '^DONE' | sed 's/.*nodes=\([0-9]*\).*/\1/')
  if [[ "$a" == "$b" && -n "$a" ]]; then echo "6: k=$kk E=36: sweep J = $J (nodes $a)"; else echo "6: J MISMATCH k=$kk ($a vs $b)"; ok=0; fi
done
[[ $ok -eq 1 ]] && echo "OVERALL: ALL OK" || echo "OVERALL: FAIL"
