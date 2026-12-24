# Project: open Erdős problems

**Goal:** verifiable progress on open problems from erdosproblems.com (Thomas Bloom), for example:
- counterexamples to "falsifiable" problems
- new terms of linked OEIS sequences
- improved explicit constructions or bounds
- rigorous proofs of special cases or of a full problem

## Inputs (already downloaded)
- `ext/upstream/`: clone of github.com/teorth/erdosproblems.
  - `data/problems.yaml`: 1221 problems with status, tags, OEIS ids, prize and forum activity.
    As of the clone: 486 `open`, 82 `open (Lean)`, 26 `falsifiable`; 344 open problems link to OEIS sequences.
  - The problem statements are on `https://www.erdosproblems.com/<n>` (fetch as needed). The
    forum threads show recent work, so check them before investing time.
  - Lean formalisations: github.com/google-deepmind/formal-conjectures (statements only).

## Selection heuristics
- Prefer problems where computation on a Pi gives objectively checkable progress (finite
  searches, constructions, sequence terms), or where a precise partial result seems within reach.
- Skip problems with very recent heavy activity (forum or AI-lab claims) unless you have a new angle.
- Read the problem's forum and OEIS entries first, so you don't rediscover known terms.

## Workflow
1. Add triage notes to `RESULTS.md`: number, statement summary, angle, owner, status.
2. Create `problems/<n>/` with `NOTES.md`, search code, outputs, and a verifier or proof writeup.
3. Proofs: write them in `problems/<n>/proof.md` with full detail, then request an adversarial
   review in `review/queue.md`. A proof counts as `CROSS-CHECKED` only after a different worker
   has checked every step (optionally Lean, if feasible on the Pi).
4. Computational claims need code plus outputs reproducible from a clean checkout.

Status values: same as in alphaevolve/README.md.
