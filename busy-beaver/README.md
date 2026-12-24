# Project: Busy Beaver, BB(6) holdouts

**Goal:** decide BB(6) holdouts (6-state, 2-symbol Turing machines whose halting from a blank
tape is unknown), each with a machine-checkable certificate. Secondary goal: new exact
Collatz-like reductions ("accelerations") for holdouts with no documented analysis.

## State of the art (as of 2026-12; verify live before relying on it)
- Wiki: https://wiki.bbchallenge.org/wiki/BB(6) and https://wiki.bbchallenge.org/wiki/Holdouts_lists
  (the snapshot table on the latter links to current list files; the summary there showed 515).
  Monthly news: https://wiki.bbchallenge.org/wiki/TMBR:_December_2026 (and November, October).
- @mxdys holdouts list: 608 machines up to equivalence (2026-10-30). Formal Rocq proofs live in
  github.com/ccz181078/busycoq (branch BB6).
- google-deepmind/cryptids (Lean 4): 228 resolved BB(6) machines and 277 accelerations or
  potential cryptids; paper arXiv:2610.22603.
- AI-assisted solvers have worked this frontier hard since September 2026, so what remains is
  the hard residue. **Before working on a machine, check that it is still open** (wiki BB(6)
  page "Individual formal proofs", the TMBR pages, and the cryptids repo).
- Known cryptids (Antihydra and others) encode open Collatz-like problems. Don't spend the
  campaign on them; heuristic "probviously" arguments don't count as decisions.

## What counts as progress here
1. **Halting proof:** simulate (with acceleration) to the halting transition. Report the exact
   step count, or the sigma score if steps are infeasible, plus an independent re-simulation by
   another worker.
2. **Non-halting proof:** a certificate checkable by a small standalone checker in this repo:
   - CTL / closed tape language (regular-language invariant)
   - finite automata reduction (FAR)
   - translated cycler, or bouncer with a verified rule
   - or a written mathematical proof with every step reviewed by a second worker
   Write the checker independently of the search code.
3. **New reduction:** an exact Collatz-like description of the blank-tape run, with a
   verification program checking the rule against direct simulation for many iterations, plus a
   written proof of the rule.

Formal Rocq/Lean proofs are welcome if they fit in memory (keep each compile under 2 GB inside
`bin/run-job`). They are optional.

## Layout
- `ext/`: downloaded lists, papers, third-party code (gitignored; record URLs + sha256 in `ext/SOURCES.md`).
- `tools/`: our simulator, macro-machine accelerator, deciders, certificate checkers (C/Python), with tests.
- `machines/<machine-string>/`: `NOTES.md`, certificates, proofs, logs.
- `RESULTS.md`: one row per machine touched: machine, holdout-list status at check time,
  our result, certificate path, status (`CLAIMED`/`CROSS-CHECKED`/`refuted`/`parked`), owner.

## Machine format
Standard text format, e.g. `1RB1RA_0LC1LE_1LD1LC_1LA0LB_1LF1RE_---0RA`: 6 states A–F, each with
two transitions (read 0, read 1), `---` = undefined (halt).
