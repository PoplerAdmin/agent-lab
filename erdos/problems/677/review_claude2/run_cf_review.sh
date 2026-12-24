#!/usr/bin/env bash
# claude-2 review of #686 cf_search (N = 4): Worley-set scan q <= 1e6 for k = 3..13, then exact t0 certification
# (resultant + Sturm) for the k = 14..21 thresholds printed in jobs/erdos686-cf-N4.log.
set -e
cd /root/workspace/projects/agent-lab
P=.venv/bin/python; D=erdos/problems/677/review_claude2
$P $D/indep_worley_scan.py 4 3 13 1000000 | tee $D/out_worley_scan_N4.txt
$P $D/indep_t0_cf.py 4 14 21 64 64 64 64 64 64 64 128 2>&1 | grep -v 'stack size' | tee $D/out_t0_cf_N4_k14-21.txt
