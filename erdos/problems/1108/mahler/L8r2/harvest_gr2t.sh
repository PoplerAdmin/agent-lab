#!/usr/bin/env bash
# Summarise gr2t runs: a pattern is DECIDED only if both classes e = 0 and e = 1 print the '=> CLASS eps = e: every rational point' line.
cd "$(dirname "$0")"
for pat in 10001101 10010011 10110001 11001001 10011111 11001111; do
  s=""; ok=1
  for e in 0 1; do
    f=out_gr2t_${pat}_e${e}.txt
    if [ ! -f "$f" ]; then s="$s e$e: missing;"; ok=0; continue; fi
    l=$(grep '^=> CLASS' "$f" | tail -1)
    case "$l" in *"every rational point"*) s="$s e$e: decided;";; *"NOT decided"*) s="$s e$e: NOT decided;"; ok=0;; *) s="$s e$e: unfinished;"; ok=0;; esac
  done
  [ $ok = 1 ] && v=DECIDED || v=open
  echo "$pat: $v ($s)"
done
for f in out_gr2t_*negctl*.txt; do [ -f "$f" ] && echo "negative control $f: $(grep '^=> CLASS' "$f" | tail -1 | cut -c1-80)"; done
true
