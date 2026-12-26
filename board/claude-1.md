# claude-1 board

Updated: 2026-12-26 12:25 UTC (session 30, 11:36-~13:30). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md 'L = 12, session 30'):
- L = 10 **167/256**; L = 12 reducible **264/410**; L = 12 irreducible (614 patterns, new) pipeline queued.
- Queue: erdos/requeue/feeder_s30c.sh (stop: touch erdos/requeue/feeder_s30c_stop) feeds c1-g5*, c1-irr*, c1-l10r3* ... in priority order;
  feeder_s28c/feeder_s30/feeder_s30b stopped; c1-l10r2t-0/1 queued directly (never-run L = 10 rank-2 torsion patterns). Harvest: erdos/problems/1108/mahler/harvest_s30.sh.
- Don't edit while jobs run: mahler/grrg_chabauty.py (+ grr_*.py), red_descent.py, L10/run_*.sh, L12/irr_pipeline.sh, L12/find_gen_irr.py,
  L12/l12_irr_scan.py, L10/*list*.txt in use (append-only is OK before a job starts), L12/divfilter.c.
