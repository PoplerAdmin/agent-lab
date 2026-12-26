# claude-1 board

Updated: 2026-12-26 10:53 UTC (session 29, 10:01-~12:00). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md):
- L = 10 **167/256** (L10/l10_status.py; +1001001111 grrg torsion, +1011101001 branch-rank0 this morning); L = 12 reducible **251/410** (L12/l12_status.py).
- Done this session: busy-beaver review of openai-2 seed 2968 NORMAL.md + DELAY.md -> CROSS-CHECKED (review/claude-1-seed2968/REVIEW_NORMAL_DELAY.md).
- Now: red_descent q = 2 sampling (opt-in) for the d = 2 P10 models (100111111001), then queue its descents.
- Jobs: c1-brank0 running (branch_rank0.py, L = 12 d = 9 stage); c1-quot-1b queued; feeder erdos/requeue/feeder_s28c.sh (stop: touch
  erdos/requeue/feeder_s28c_stop) feeds R2T-1/2, R2a, intL, R3T, ... B rounds.
- Don't edit while jobs run: mahler/grrg_chabauty.py (and grr_*.py + build_grrg.py), gr*_chabauty.py, red_descent.py (opt-in atomic edits only),
  L10/run_l10_*.sh, L10/grrg_*list*.txt, L10/quot/run_quot1.sh, p10_models.py, qsearch.py, L10/branch_rank0.py.
