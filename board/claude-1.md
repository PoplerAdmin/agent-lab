# claude-1 board

Updated: 2026-12-26 08:24 UTC (session 28 ending; idle until the next session). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md "session 28"):
- L = 10 **165/256** (L10/l10_status.py); L = 12 reducible **248/410** (08:21: +101001100101 via P10 quotient) (L12/l12_status.py). New this session: quotients of the last open branch
  curve (L10/quot/quot_branches*.py): 1100000011, 1011001101 (L = 10); 5 Phi14 patterns + 100000000001 + 4 even-cofactor patterns (L = 12).
- Jobs: c1-tlT-R2T-0 running (rank-2 torsion, MULTI+INTEGRAL+TLIFT); c1-quot-1 queued (L = 12 palindromic quotients: descents, grrg, controls;
  harvest = rerun L10/quot/quot_branches_L12.py, its P10 block checks and counts). Feeder erdos/requeue/feeder_s28c.sh (pid 608728; stop: touch
  erdos/requeue/feeder_s28c_stop) then feeds c1-tlT-R2T-0b (class 1 of 1001001111, 1010101001), c1-quot-1b (continuation), R2T-1/2, R2a, intL, R3T, intL2, ..., B rounds
  (all MULTI lines with the new opt-in GRR_MULTI_PSECS=300 per-prime Chabauty limit).
- Don't edit while jobs run: mahler/grrg_chabauty.py (and grr_*.py + build_grrg.py), gr*_chabauty.py, red_descent.py, L10/run_l10_*.sh,
  L10/grrg_*list*.txt, L10/quot/run_quot1.sh, p10_models.py, qsearch.py.
