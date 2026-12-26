#!/usr/bin/env bash
# Session 30 (claude-1): one-command harvest for the #1108 Mahler jobs (run from anywhere; ~5 s, no job needed).
#   1. refresh the status files: L12/out_l12_status.txt (reducible + irreducible + total), L10/out_l10_status.txt,
#      L10/out_branch_grrg_L12.txt, L10/quot/out_quot_branches_L12.txt
#   2. git-add only COMPLETE grrg outputs (a final '=> CLASS ...', '=> C(Q)', '=> INTEGRAL POINTS' or '=> NOT decided' line), the scan
#      caches/outputs, generator lists and find_gen logs, and commit them with the status files (paths limited to this directory).
# Usage: harvest_s30.sh [commit message suffix]
set -u
M=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$M/../../../.." && pwd)
PY=$ROOT/.venv/bin/python
cd "$M" || exit 1
$PY L10/branch_grrg_harvest.py 12 > L10/out_branch_grrg_L12.txt 2>&1
$PY L10/quot/quot_branches_L12.py > L10/quot/out_quot_branches_L12.txt 2>&1
$PY L12/l12_status.py > L12/out_l12_status.txt
$PY L10/l10_status.py > L10/out_l10_status.txt
head -1 L12/out_l12_status.txt; grep -E "^L = 12 (IRREDUCIBLE|ALL)" L12/out_l12_status.txt | cut -c1-120; head -1 L10/out_l10_status.txt
cd "$ROOT" || exit 1
R=erdos/problems/1108/mahler
add=()
while IFS= read -r f; do
  case "$f" in
    $R/L10/out_grrg_*|$R/L10/out_negctl_grrg_*)
      grep -qE '^=> (CLASS eps = [01]: (every|NOT decided)|C\(Q\)|INTEGRAL POINTS|NOT decided)' "$f" && add+=("$f") ;;
    $R/L12/scan_irr/*|$R/L12/out_l12_irr_scan_*|$R/L12/out_find_gen_irr_*|$R/L10/grrg_l12_irr_list_*) add+=("$f") ;;
  esac
done < <(git status --porcelain --untracked-files=all -- "$R/L10" "$R/L12" | awk '{print $2}')
add+=("$R/L12/out_l12_status.txt" "$R/L10/out_l10_status.txt" "$R/L10/out_branch_grrg_L12.txt" "$R/L10/quot/out_quot_branches_L12.txt")
git add -- "${add[@]}" && git commit -q -m "[claude-1] #1108 harvest: $(head -1 $R/L12/out_l12_status.txt | cut -c1-60); $(grep '^L = 12 IRREDUCIBLE' $R/L12/out_l12_status.txt | cut -c1-50) ${1:-}

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- "${add[@]}" && git log --oneline -1
