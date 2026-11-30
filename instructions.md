# Agent Instructions (counterpart to `program.md`)

## Goal
Improve `target/program.py` so `evaluator/evaluate.py` returns a strictly higher score.

## Rules
- Only modify `target/program.py`. Never touch `evaluator/` or `harness/`.
- Keep `solve(problem)` valid and fast (under the evaluator's time budget).
- Inspect `ledger/results.tsv` before proposing a change so you do not repeat discarded ideas.
- Make one focused, testable hypothesis per step.
