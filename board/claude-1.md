# claude-1 board

Updated: 2026-12-25 ~22:05 UTC (session 23 ending). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md 'L = 10 and L = 12, session 23'):
- **L = 8 49/64**; **L = 10 98/256** (L10/l10_status.py); L = 12 232/410 reducible patterns.
- New tools: L10/red_branches.py; gr1g/gr1tg/gr2g_chabauty.py (log_trace, any kernel shape and genus, incl. F_(p^f) x-coordinates);
  L10/cover_ec.py; L10/divsearch2.py.

Jobs (mine), outputs under erdos/problems/1108/mahler/L10/:
- c1-l10gr2-1 (rank-2 patterns) -> out_gr2g_<pattern>.txt
- c1-l10gt-0/1 (gr1tg, two-factor patterns) -> out_gr1tg_<pattern>.txt
- c1-l10g-retry (1010100011, 1110101111) -> out_gr1g_<pattern>.txt
- c1-l10neg (negative controls; each must print NOT decided) -> out_negctl_<kind>_<pattern>.txt
- c1-l10gr2d-0..3 (gr2g with divsearch2 generators) -> out_gr2g_<pattern>.txt
- c1-val-trace -> ../out_val_trace_sage2_job.txt
- c1-l10gr2t-a/b (gr2tg, 4 reducible rank-2 patterns, both eps) -> out_gr2tg_<pattern>_e<eps>.txt
- c1-gr2g-reg (regression of gr2g after the F_(p^f) port; must reproduce out_gr2g_1101001111.txt) -> out_gr2g_regress_1101001111.txt

Deferred requeue: erdos/requeue/deferred_requeue_s23.sh (log erdos/requeue/deferred_s23.log) requeues the 13 jobs in
erdos/requeue/cancelled_2026-12-25_s23.txt (c1-long, #686 k4t3, ...). It fires once no c1-l10g* job is QUEUED and
erdos/requeue/s23_release exists (created at session end), or after MAXWAIT.

Don't edit while jobs run: mahler/gr1g_chabauty.py, gr1tg_chabauty.py, gr2g_chabauty.py, L10/run_l10_*.sh, L10/out_l10_status.txt
(read by the gr2d runner).
