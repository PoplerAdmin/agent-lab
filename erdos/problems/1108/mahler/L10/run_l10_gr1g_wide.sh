#!/usr/bin/env bash
# Session 25: gr1g with a wider Mordell-Weil sieve: sieve primes l < LMAX whose ord(B-bar) is up to GR1G_NMAX (orders > 40000
# use the BSGS discrete logs goodk_bsgs, validated by val_goodk_bsgs.py), sieve modulus cap GR1G_MAXMOD.
# Usage: run_l10_gr1g_wide.sh SECONDS PAT... -> out_gr1g_<pattern>_wide.txt (never overwrites the plain out_gr1g_<pattern>.txt)
D=$(cd "$(dirname "$0")" && pwd)
PY=/root/workspace/projects/agent-lab/.venv/bin/python
SECS=$1; shift
export GR1G_WDISC=${GR1G_WDISC:-1} GR1G_NMAX=${GR1G_NMAX:-200000000} GR1G_MAXMOD=${GR1G_MAXMOD:-1000000000000000000000000000000} GR1G_LIFTCAP=${GR1G_LIFTCAP:-4000000} GR1G_LMAX=${GR1G_LMAX:-110}
for pat in "$@"; do
  F=$($PY -c "s='$pat'; n=len(s)-1; print('+'.join(f'X^{n-i}' for i,c in enumerate(s) if c=='1'))")
  echo "GR1G_WDISC=$GR1G_WDISC GR1G_NMAX=$GR1G_NMAX GR1G_MAXMOD=$GR1G_MAXMOD GR1G_LIFTCAP=$GR1G_LIFTCAP GR1G_LMAX=$GR1G_LMAX" > "$D/out_gr1g_${pat}_wide.txt"
  timeout "$SECS" $PY -u "$D/../gr1g_chabauty.py" "$F" 3,5,7,11,13,17,19 >> "$D/out_gr1g_${pat}_wide.txt" 2>&1
  echo "[$(date -Is)] $pat rc=$?: $(grep '^=>' "$D/out_gr1g_${pat}_wide.txt" | tail -1 | cut -c1-120)"
done
