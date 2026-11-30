"""Harness (#4): deterministic outer loop (the RL environment / referee).

Flow per step:
  1. Read current best target/program.py + ledger/results.tsv + agent/instructions.md
  2. Ask agent/proposer.py for a candidate edit
  3. Evaluate candidate via evaluator/evaluate.py
  4. Keep (git commit on target) if score improved, else discard (git reset --hard)
  5. Append outcome to ledger/results.tsv and commit on ledger branch
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent.proposer import propose
from evaluator.evaluate import evaluate
from harness.git_manager import Worktree

TARGET = Worktree(ROOT / "target")
LEDGER = Worktree(ROOT / "ledger")
PROGRAM_FILE = TARGET.path / "program.py"
RESULTS_FILE = LEDGER.path / "results.tsv"
INSTRUCTIONS_FILE = ROOT / "agent" / "instructions.md"


def append_ledger(step: int, commit: str, score: float, status: str, hypothesis: str) -> None:
    score_str = f"{score:.6f}" if score != float("-inf") else "-inf"
    with RESULTS_FILE.open("a") as f:
        f.write(f"{step}\t{commit}\t{score_str}\t{status}\t{hypothesis}\n")
    LEDGER.commit_all(f"ledger step {step}: {status} ({score_str})")


def load_state() -> tuple[int, float]:
    """Return (last_step, best_score) from ledger/results.tsv."""
    lines = [ln for ln in RESULTS_FILE.read_text().splitlines()[1:] if ln.strip()]
    if not lines:
        score, detail = evaluate(PROGRAM_FILE)
        append_ledger(0, TARGET.head(), score, "baseline", f"initial baseline ({detail})")
        print(f"[step 0] baseline score={score:.6f} ({detail})")
        return 0, score

    last_step = int(lines[-1].split("\t")[0])
    scores = [float(ln.split("\t")[2]) for ln in lines]
    return last_step, max(scores)


def run(steps: int) -> None:
    last_step, best_score = load_state()
    instructions = INSTRUCTIONS_FILE.read_text()

    for step in range(last_step + 1, last_step + steps + 1):
        current_code = PROGRAM_FILE.read_text()
        ledger_text = RESULTS_FILE.read_text()

        new_code, hypothesis = propose(current_code, ledger_text, instructions, step)
        PROGRAM_FILE.write_text(new_code)

        score, detail = evaluate(PROGRAM_FILE)

        if score > best_score:
            commit = TARGET.commit_all(f"step {step}: {hypothesis} (score={score:.6f})")
            append_ledger(step, commit, score, "keep", hypothesis)
            best_score = score
            print(f"[step {step}] KEEP    score={score:.6f} ({commit}) | {hypothesis}")
        else:
            TARGET.discard()
            append_ledger(step, "-", score, "discard", f"{hypothesis} [{detail}]")
            print(f"[step {step}] DISCARD score={score:.6f} ({detail}) | {hypothesis}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the iterative self-improvement loop.")
    parser.add_argument("--steps", type=int, default=3, help="Number of iterations to run.")
    run(parser.parse_args().steps)
