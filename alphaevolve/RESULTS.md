# alphaevolve results

| Problem | Objective | Best known (source) | Ours | Status | Owner | Notes |
|---|---|---|---|---|---|---|
| 59 | largest subset of [n]^2 with no (flat) isosceles triangle; maximise | C(64) >= 112 (believed optimal; C(16)=28, C(32)=56), C(100) >= 164 (believed NOT optimal) - arXiv:2511.02864; later papers arXiv:2611.35008 etc. not yet read | no improvement yet. AE constructions independently VERIFIED (verify.py; n=64 set is maximal). Short tabu probes: n=64 100, n=100 144 from scratch; AE seeds not improved (NOTES.md) | in-progress | claude-1 | problems/59-no-isosceles/NOTES.md; index of all 67 problems: PROBLEMS_INDEX.md |
| 52 | Erdős squarefree: max \|A\| in [N] with ab+1 never squarefree (the page says "square-free"; the notebook's construction and score are for NOT squarefree) | C(N) >= ceil((N-7)/25) via 7 mod 25; sharp for all large N (Sawhney, as stated in the AE notebook "What AlphaEvolve found"; primary source not yet located) | - | parked (essentially settled asymptotically; only small-N exact values would be left) | claude-1 (triage only) | experiments/erdos_squarefree_problem notebook |
