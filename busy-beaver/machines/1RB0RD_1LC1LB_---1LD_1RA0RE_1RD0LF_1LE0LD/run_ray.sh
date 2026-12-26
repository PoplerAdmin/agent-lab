#!/usr/bin/env bash
# From lab root: bin/run-job bb180739-ray110 28800 bash busy-beaver/machines/<machine>/run_ray.sh
set -eu
cd "$(dirname "$0")"
out=../../scratch/openai-1/ray110
mkdir -p "$out"
g++ -std=c++17 -O3 -march=native -Wall -Wextra ray.cpp -o "$out/ray"
for ds in 32:9 36:11 40:13 44:15 48:17; do
    depth=${ds%:*}; splits=${ds#*:}
    printf '\n== U=110 all a>=1, left extent %s ==\n' "$depth"
    "$out/ray" 110 "$depth" "$splits" 100000 "$out/d$depth.ck"
done
