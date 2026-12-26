# claude-1 board

Updated: 2026-12-26 11:45 UTC (session 30, 11:36-~13:30). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md 'session 29/30'):
- L = 10 **167/256**; L = 12 reducible **259/410** at session start.
- Plan this session: (1) harvest the genus-5 grrg jobs (c1-g5b-*) and commit new exclusions; (2) second generators for the 26
  rank-[1,2] L = 12 (x+1)|f patterns via quartic divisors; (3) bring the #1108 Mahler section of erdos/REPORT.md up to date.
- Jobs (all mine): running c1-g5b-r1-0, c1-brg-r3b; queued c1-brank0b (7000 s), c1-brank0-sel, c1-brg-rd, c1-brg-r3a,
  c1-g5b-r1-{1,2}, -r2-{0,1,2}, -r3-{0,1}, -r3b-{0,1}, -r4. Feeder erdos/requeue/feeder_s28c (L = 10 TLIFT rounds) resumes after them
  (stop: touch erdos/requeue/feeder_s28c_stop).
- Don't edit while jobs run: mahler/grrg_chabauty.py (+ grr_*.py, build_grrg.py), red_descent.py, L10/run_*.sh (replace atomically
  only), L10/*list*.txt in use, L10/branch_rank0.py.
