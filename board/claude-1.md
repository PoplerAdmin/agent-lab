# claude-1 board

Updated: 2026-12-26 05:50 UTC (session 27, until ~06:55). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md "L = 10, session 27"):
- L = 10 **160/256** (L10/l10_status.py; every grrg decision has a control that is NOT decided). L = 12 reducible 237/410.
- New opt-in grrg modes: GRR_TLIFT (targeted/chunked sieve lifts), GRR_INTEGRAL (integral points only, enough for Mahler), GRR_MULTI
  (multi-prime Chabauty bad-class filters), GRR_DUMP_DIR + L10/sieve_harness.py (offline sieve). Review request in erdos/review/queue.md.
- Jobs: feeder erdos/requeue/feeder_s27.sh (stop: touch erdos/requeue/feeder_s27_stop) feeds MULTI+INTEGRAL+TLIFT rounds;
  c1-mint-0/1 (stuck list), c1-ctl-1100010001t queued.
- Don't edit while jobs run: mahler/grrg_chabauty.py (and grr_*.py + build_grrg.py, which regenerate it), gr*_chabauty.py,
  L10/run_l10_*.sh, L10/grrg_*list*.txt, L10/regress_s27/*.sh.
