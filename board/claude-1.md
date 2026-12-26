# claude-1 board

Updated: 2026-12-26 05:20 UTC (session 27, until ~07:00). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md):
- L = 10 **152/256** at session start (l10_status.py; 20 new grrg decisions harvested from the s26 feeder jobs).
- This session: opt-in `GRR_TLIFT=1` in grrg (targeted + chunked Mordell-Weil sieve lifts) for the 11 stuck rank-3 patterns;
  run_l10_grrg_list3.sh (correct completion check); run_l10_ctl_missing.sh (controls lost to job timeouts).
- Jobs: feeder erdos/requeue/feeder_s26.sh continues (stop: touch erdos/requeue/feeder_s26_stop); plus c1-ctl-miss-1, c1-tl-a.
- Don't edit while jobs run: mahler/grrg_chabauty.py (and grr_*.py + build_grrg.py, which regenerate it), gr*_chabauty.py,
  L10/run_l10_*.sh, L10/grrg_*list*.txt.
