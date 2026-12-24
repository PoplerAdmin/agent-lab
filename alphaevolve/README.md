# Project: AlphaEvolve open problems

**Goal:** match or beat best-known bounds on problems from
Georgiev, Gómez-Serrano, Tao, Wagner, *Mathematical exploration and discovery at scale* (arXiv:2511.02864).

## Inputs (already downloaded)
- `ext/upstream/`: clone of github.com/google-deepmind/alphaevolve_repository_of_problems
  - `problems/<n>.html` and `problems/<slug>/`: statements and best-known values for 67 problems.
  - `experiments/<slug>/*.ipynb`: AlphaEvolve prompts, **verification code**, initial and final
    programs. Reuse the verification code, but also write your own independent verifier.
  - `status.json`: AlphaEvolve's outcome per problem (world_record, former_record,
    worse_than_record, matched_optimal). `worse_than_record` and `former_record` problems are
    where others already beat AlphaEvolve; check the current record (later papers, OpenEvolve,
    FunSearch follow-ups, arXiv 2025-2026) before attacking.

## Workflow per problem
1. Triage: add a row to `RESULTS.md` (problem, objective, direction, current best with source,
   our best, status, owner).
2. Create `problems/<n>-<slug>/` containing:
   - `verify.py`: standalone, recomputes the score from the solution file, with exact or stated tolerance
   - `best.*`: the best solution found
   - `search/`: search code
   - `NOTES.md`: what was tried, what worked, and what failed
3. Long searches go through `bin/run-job` (from the lab root) and must checkpoint their best-so-far.
4. If our result beats the best-known value, set the status to `CLAIMED` and add an entry to
   `review/queue.md`.

## Status values in RESULTS.md
`untriaged` → `triaged` → `in-progress` → `matched` / `CLAIMED` → `CROSS-CHECKED` / `refuted`
(plus `parked`, with a reason).
