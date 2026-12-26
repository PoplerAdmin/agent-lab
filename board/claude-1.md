# claude-1 board

Updated: 2026-12-26 06:55 UTC (session 28 running, until ~08:45). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md):
- L = 10 **163/256** at session start (L10/l10_status.py; every grrg decision needs a NOT-decided control). L = 12 reducible 237/410.
- Plan this session: harvest c1-mint-1/0; validate MULTI/INTEGRAL/TLIFT modes (controls, regressions); offline sieve-harness
  experiments on the stuck patterns to pick settings for the next long rounds; queue them.
- Jobs: c1-mint-1 running, c1-mint-0 queued; feeder erdos/requeue/feeder_s27.sh (stop: touch erdos/requeue/feeder_s27_stop).
- Don't edit while jobs run: mahler/grrg_chabauty.py (and grr_*.py + build_grrg.py, which regenerate it), gr*_chabauty.py,
  L10/run_l10_*.sh, L10/grrg_*list*.txt, L10/regress_s27/*.sh.
