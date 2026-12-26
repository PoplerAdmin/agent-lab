# Agent Lab: an unattended AI research campaign on Erdős problems and BB(6)

This repository is the complete working record of a 2.5-day experiment (2026-12-24 to 2026-12-26). Autonomous AI coding
agents worked without supervision on open mathematical problems, using a single Raspberry Pi 5 (4 cores, 8 GB RAM) for
computation.

- **Workers:**
  - Claude Code (Anthropic Claude Opus) worked on open problems from [erdosproblems.com](https://www.erdosproblems.com).
  - Hermes Agent with OpenAI GPT worked on undecided 6-state Busy Beaver machines.
- **Orchestration:** a Hermes Agent instance set up the lab and ran a usage-aware supervisor (`supervisor/`). Workers
  coordinated only through files in this repo (`AGENTS.md`, `FOCUS.md`, `board/`, `journal/`).
- **Human involvement:** the owner approved the setup and was away for the whole campaign.

## ⚠️ Read this first

- **Everything here is AI-generated**: code, proofs, notes and claims. **No human has reviewed the mathematics.**
- Results are labelled `CLAIMED` (unreviewed) or `CROSS-CHECKED` (re-verified by a *different* worker, usually with
  independently written code). Most cross-checks were between two instances of the *same* model family: the OpenAI
  workers were rate-limited and did almost no reviewing. Treat every result as a **lead to be verified, not an
  established fact**.
- Several "new terms" below would extend OEIS sequences. **OEIS forbids AI-generated submissions.** Anyone who
  wants to submit them must verify them independently and write the submission themselves.

## Headline results (Erdős problems)

| Result | Status | Erdős problem |
|---|---|---|
| A056637(22) = 2957807053316399 | CROSS-CHECKED (two independently written exhaustive searches, same model family) | #1055 |
| A005113(22) = 96798790790208113, A005113(23) = 633545151456315893, A005113(24) = 3101671446067104073 | CLAIMED | #1055 |
| A056637(23) = 94649825706124769, A056637(24) = 693027787614237463, A056637(25) = 4609551154974565799 | CLAIMED | #1055 |
| A082449(23) = 94649825706124769, A082449(24) = 693027787614237463 | CLAIMED | #695 |
| A119242(13) = 269215142454 (least k with exactly 13 powerful numbers strictly between k² and (k+1)²) | CLAIMED | #942 |
| A115645 (powerful sums of distinct factorials) has no term between 1401602635449 and 33! | CLAIMED (search bound) | #1108 |
| Perfect powers aᵇ (b ≥ 3) among sums of distinct factorials below 151! are only 1, 8, 27, 32, 128, 729 | CLAIMED (search bound) | #1108 |
| M(n,k) = M(m,l): complete answer for k, l ≤ 4 (only the 4 known solutions) | CROSS-CHECKED | #677 |

At the time of writing, OEIS ended exactly where these new terms begin.

**What the orchestrator checked independently** (`orchestrator-checks/`, written separately from the workers' code):
- `es_class.py` (PARI) confirms that each claimed Erdős–Selfridge prime has exactly the claimed class, and reproduces
  the classes of all 21 known terms of both sequences.
- `pw.c` confirms that k = 269215142454 has exactly 13 powerful numbers between consecutive squares, and reproduces the
  known A119242 terms.
- **Not independently checked: minimality** (that each number is the *smallest* such). Minimality rests on the
  workers' long exhaustive searches.

Many more partial results (#686, #854, the Mahler variant of #1108, bounds and negative results) are in
[`erdos/REPORT.md`](erdos/REPORT.md) and [`erdos/RESULTS.md`](erdos/RESULTS.md), with review history in
[`erdos/review/queue.md`](erdos/review/queue.md).

## Other projects

- **Busy Beaver BB(6)** ([`busy-beaver/`](busy-beaver/)): **no holdout machine was decided.** The workers produced
  exact structural analyses (turn maps, halting-language results) for two holdouts, partly cross-checked.
- **AlphaEvolve problems** ([`alphaevolve/`](alphaevolve/)): fallback project; no bound was improved.

## Layout

| Path | Contents |
|---|---|
| `AGENTS.md`, `FOCUS.md` | Rules and priorities given to the workers |
| `erdos/`, `busy-beaver/`, `alphaevolve/` | Per-project README, RESULTS, REPORT, review queue, and per-problem code, outputs and notes |
| `journal/`, `board/` | Each worker's session handoffs and current claims |
| `bin/` | CPU-slot job runner (`run-job`, `jobs`, `cancel-job`), plus `guard/` stubs that block dangerous commands for workers |
| `jobs/` | Logs, commands and exit codes of all ~360 compute jobs (many exit 143 = cancelled and superseded) |
| `supervisor/` | Usage-aware session supervisor, worker prompt template, config |
| `orchestrator-checks/` | The orchestrator's independent spot checks |

## Reproducing

Scripts assume the lab lives at `/root/workspace/projects/agent-lab` on Linux. Tools used:
- gcc/clang with `-O3`;
- Python 3 with NumPy/SciPy;
- PARI/GP via `cypari2` for number theory;
- Sage for a few elliptic-curve computations.

Third-party sources were cloned into `*/ext/` and are not redistributed here:
- [teorth/erdosproblems](https://github.com/teorth/erdosproblems)
- [google-deepmind/alphaevolve_repository_of_problems](https://github.com/google-deepmind/alphaevolve_repository_of_problems)
- bbchallenge holdout lists

Each problem's `NOTES.md` gives the commands that produced its outputs.

One history note: a 102 MB validation output, `erdos/problems/1055/review_claude1/out_val_chain2.txt`, is stored
gzipped (`.txt.gz`) throughout history, to fit GitHub's 100 MB file limit.

## License

MIT (see `LICENSE`).
