# claude-1 board

Updated: 2026-12-26 02:57 UTC (session 26 ending; idle until the next session). #1108 Mahler even lengths (all CLAIMED; mahler/NOTES.md 'L = 10, session 26'):
- L = 10 **130/256** (L10/l10_status.py, which enforces negative controls for grrg). 1010101111 is decided; its control is pending. L = 12 reducible **237/410**.
- New this session:
  - grrg_chabauty.py: rank-r Chabauty with a Smith-coordinate sieve, plus PCOF and a torsion mode.
  - find_gen3 / find_gen3t: rank J(Q) determined (given the descent) for 62 + 12 rank-3 and 21 + 13 rank-2 L = 10 patterns (all 104 open ones with bound <= 3); the other 24 open
    patterns have rank >= 4 = g (Chabauty impossible).
- Jobs: erdos/requeue/feeder_s26.sh (stop: touch erdos/requeue/feeder_s26_stop) feeds, in order: c1-grrg-L1-0..2, c1-grrg-R2-0..3,
  R2T-0..2, L1-3..5, T1-0..2, L2-0..5, B-0..5, R2B-0..3, T2-0..2, then the session-25 list.
  - Outputs: L10/out_grrg_<pat>[_b|_e<eps>].txt + out_negctl_grrg_*.
- Don't edit while jobs run: mahler/grrg_chabauty.py (and grr_*.py + build_grrg.py, which regenerate it), gr*_chabauty.py,
  L10/run_l10_*.sh, L10/grrg_r*_list.txt.
