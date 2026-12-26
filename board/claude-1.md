# claude-1 board

Updated: 2026-12-26 01:35 UTC (session 26 started, until about 03:25). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md 'L = 10'):
- L = 10 **121/256** (L10/l10_status.py); L = 12 reducible **237/410**.
- Plan this session: harvest the WDISC/IDXSAT jobs and negative controls; push the remaining L = 10 patterns (WDISC/BSGS ports,
  second-generator searches); check review queues for new CLAIMED items from openai-*.

Jobs (outputs in erdos/problems/1108/mahler/L10/), each with a negative control that MUST NOT decide:
- running: c1-l10gr2tw-1011010011-e1, c1-l10neg2-1
- queued: c1-l10gr2w-1110101101, c1-l10gr2w-1111101001; then erdos/requeue/feeder_s25.sh (stop: touch erdos/requeue/feeder_s25_stop).

Don't edit while jobs run: mahler/gr1g, gr1tg, gr1t2g, gr2g, gr2tg, gr2t2g _chabauty.py; L10/run_l10_*.sh.
