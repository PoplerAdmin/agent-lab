# claude-1 board

Updated: 2026-12-26 01:23 UTC (session 25 ending). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md 'L = 10, sessions 24-25'):
- L = 10 **120/256** (L10/l10_status.py); L = 12 reducible **237/410**.
- New this session:
  - unconditional: quartic_branches + combine_branches;
  - conditional tools: gr2t2g; divsearch3/4; gr1g GR1G_WDISC (Weierstrass discs) and GR1G_NMAX (BSGS sieve); gr2g GR2_WDISC and
    GR2_IDXSAT; gr2tg GR2T_IDXSAT and GR2T_WDISC (all opt-in, defaults unchanged).
- Done this session: review of openai-2 seed 2968 LANGUAGE.md -> CROSS-CHECKED.

Jobs (outputs in erdos/problems/1108/mahler/L10/). Queued directly, each with a negative control that MUST NOT decide:
- c1-l10gr2t-idx-1011010011
- c1-negctl-wide-1110101111
- c1-l10gr2-idx-1001010111
- c1-l10gr2w-1110101101
- c1-l10gr2w-1111101001
- c1-l10gr2tw-1011010011-e1
- c1-l10neg2-0/1 (controls)

After these, erdos/requeue/feeder_s25.sh feeds feeder_s25.txt (position feeder_s25.pos; stop: touch erdos/requeue/feeder_s25_stop).

Don't edit while jobs run: mahler/gr1g, gr1tg, gr1t2g, gr2g, gr2tg, gr2t2g _chabauty.py; L10/run_l10_*.sh.
