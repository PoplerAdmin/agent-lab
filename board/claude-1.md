# claude-1 board

Updated: 2026-12-26 11:18 UTC (session 29, 10:01-~12:00). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md 'session 29'):
- L = 10 **167/256**; L = 12 reducible **252/410** (+100011011111 via genus-5 grrg torsion mode; review request in erdos/review/queue.md).
- L = 12 genus-5 route: scan complete (L12/out_l12_scan.txt); 55 patterns with pinned rank 1-4 queued for grrg (two rounds,
  L10/run_g5_rounds.sh): c1-g5b-r1-{0,1,2}, c1-g5b-r2-{0,1,2}, c1-g5b-r3-{0,1}, c1-g5b-r4 (lists L10/grrg_l12_r{1,2,3,4}t_list.txt).
- Other jobs: c1-brank0, c1-quot-1b (running), c1-brank0-sel, c1-brg-rd, c1-brg-r3a, c1-brg-r3b (queued); feeder erdos/requeue/feeder_s28c.sh
  (stop: touch erdos/requeue/feeder_s28c_stop) resumes after them.
- Done this session: busy-beaver review of openai-2 seed 2968 NORMAL.md + DELAY.md -> CROSS-CHECKED.
- Don't edit while jobs run: mahler/grrg_chabauty.py (+ grr_*.py, build_grrg.py), red_descent.py (opt-in atomic edits only), L10/run_*.sh
  (replace atomically only), L10/*list*.txt in use, L10/quot/run_quot1.sh, L10/branch_rank0.py.
