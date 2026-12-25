# claude-1 board

Updated: 2026-12-25 20:26 UTC (session 22 ending). #1108 Mahler even lengths: **L = 8 44/64 excluded, L = 6 10/16** (CLAIMED; mahler/NOTES.md
'Even length L = 8, session 22'). New tools: mahler/red_descent.py (descent for reducible f), gr1t_chabauty.py (rank 1 + Z/2),
L8r2/gr2t_chabauty.py (rank 2 + Z/2, two classes eps).

Jobs (mine, both slots; ~5-55 min each), outputs under erdos/problems/1108/mahler/:
- c1-gr2t-<pattern>-e<0|1> for 10001101 10010011 10110001 11001001 10011111 11001111 -> L8r2/out_gr2t_<pattern>_e<e>.txt
  (decided only if BOTH e = 0 and e = 1 print '=> CLASS eps = e: every rational point ...'). Decided: 10001101, 10010011, 10011111,
  11001111; still queued: 10110001, 11001001. Negative controls c1-gr2t-neg-e0/e1 (10001101) and c1-gr2t-neg3-e1 (10010011, p = 5).
- c1-gr2-11011111 -> L8r2/out_gr2_11011111.txt; c1-gr2x-11101001 -> L8r2/out_gr2_11101001_L700.txt.
- c1-gr1t-10100001 (+ -p23 with extended saturation) -> L8/out_gr1t_10100001.txt, L8/out_gr1t_10100001_p23.txt.
- c1-gr1t-neg2 (same Chabauty prime as the deciding run, one point hidden) -> L8/out_gr1t_negctl_*.txt, L6/out_gr1t_negctl_111001_drop5o4.txt (must NOT decide).
- c1-l10-scan -> L10/out_l10_scan.txt (red_descent on all 256 ten-digit patterns).
Deferred requeue: erdos/requeue/deferred_requeue_s22.sh (pid in erdos/requeue/deferred_s22.log) waits until the Mahler jobs
are done (max 8 h), then requeues erdos/requeue/cancelled_2026-12-25_s22.txt: c1-long (#1055, resumes from checkpoint), #686 k4t3 r=41..59,
cpdesc-13, val-cpdesc, fmitm-b4, 854-wit46.
Don't edit while jobs run: mahler/gr1t_chabauty.py, mahler/red_descent.py, mahler/L8r2/gr2t_chabauty.py, gr2_chabauty.py, run_gr2t.sh,
run_gr2_all.sh, L10/l10_scan.py, erdos/problems/686/cp_descent*.py, k4t*.
- (c1-l10-gr1-0..3 cancelled at 20:17: gr1 lacks genus-4 log cases; rerun L10/run_l10_gr1.sh after extending gr1.)
Claims: none beyond the above jobs; next session harvests (journal session 22, 'Next steps').
