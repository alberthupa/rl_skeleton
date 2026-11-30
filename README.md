# Minimal Iterative Self-Improvement / Autoresearch / RL Skeleton

A minimal, problem-agnostic playground showing the core architecture shared by **Reinforcement Learning (RL)**, **Andrej Karpathy's `autoresearch`**, and **Recursive Self-Improvement (RSI)**.

The included toy problem is a tiny 2D Traveling Salesman benchmark (30 points, pure Python stdlib), chosen only because it runs in milliseconds and gives a continuous scalar score. All directory and file names are problem-agnostic so you can swap in any task.

---

## Concept Mapping

| Component (this repo) | Directory & Git Branch | Karpathy's `autoresearch` | Reinforcement Learning (RL) | Role |
| :--- | :--- | :--- | :--- | :--- |
| **`target`** | `target/program.py` (`target`) | `train.py` | **State** $s_t$ (candidate solution) | The code/artifact being improved |
| **`evaluator`** | `evaluator/evaluate.py` (`evaluator`) | `prepare.py` (`val_bpb`) | **Reward function** $R(s)$ | Continuous scalar scorer; **read-only** to the agent |
| **`agent`** | `agent/proposer.py` + `instructions.md` (`agent`) | LLM coding agent + `program.md` | **Policy** $\pi(a \mid s, \text{history})$ | Reads target + history, proposes an edit (action $a_t$) |
| **`harness`** | `harness/loop.py` + `git_manager.py` (`main`) | Outer keep/discard loop | **Environment** | Deterministic referee: runs target & evaluator, commits or resets git |
| **`ledger`** | `ledger/results.tsv` (`ledger`) | `results.tsv` + git history | **Replay buffer / trajectory** | Append-only record of every attempt (keeps + discards) |

### How the three paradigms relate
- **Autoresearch / Hill-Climbing:** Only `target/` mutates. `evaluator/`, `agent/`, and `harness/` stay fixed.
- **Reinforcement Learning:** Same loop, except `agent`'s parameters (policy weights) are updated from the reward signal over many episodes.
- **Recursive Self-Improvement (RSI):** `agent/` is also allowed to mutate **itself** (e.g., editing `agent/instructions.md` or `agent/proposer.py` on its own `agent` branch), evaluated by how fast `target/` improves. `evaluator/` stays frozen at the bottom to prevent reward hacking.

```mermaid
flowchart LR
    L["ledger (history)"] --> A["agent (policy)"]
    T["target (code)"] --> A
    A -- "proposes edit" --> H["harness (loop + git)"]
    H -- "runs in subprocess" --> T
    T -- "output" --> E["evaluator (reward)"]
    E -- "scalar score" --> H
    H -- "keep (commit) / discard (reset)" --> T
    H -- "append + commit" --> L
    A -. "RSI: mutates own instructions/strategy" .-> A
```

---

## Directory & Git Worktree Structure

Every component lives on its own **independent orphan Git branch**, mounted via `git worktree`:

```text
.
├── README.md                  # [branch: main]
├── harness/                   # [branch: main]      orchestrator + git worktree wrapper
│   ├── loop.py
│   └── git_manager.py
├── target/                    # [worktree: target]     program being evolved
│   └── program.py
├── evaluator/                 # [worktree: evaluator]  immutable benchmark + reward scorer
│   ├── evaluate.py
│   └── benchmark.json
├── agent/                     # [worktree: agent]      proposer + instructions ("program.md")
│   ├── instructions.md
│   └── proposer.py
└── ledger/                    # [worktree: ledger]     append-only experiment log
    └── results.tsv
```

**Why separate worktrees?**
When `harness/loop.py` discards a bad mutation via `git -C target reset --hard HEAD`, **only `target/` rolls back**. Your experiment log (`ledger/`), reward function (`evaluator/`), and agent strategy (`agent/`) each keep clean, independent Git histories.

---

## Quick Start

1. Inspect the independent worktrees:
   ```bash
   git worktree list
   ```

2. Score the baseline target directly:
   ```bash
   python3 evaluator/evaluate.py target/program.py
   ```

3. Run 3 demo steps (nearest-neighbor → broken experiment → 2-opt):
   ```bash
   python3 harness/loop.py --steps 3
   ```

4. Inspect the separate Git histories and ledger afterward:
   ```bash
   cat ledger/results.tsv
   git -C target log --oneline
   git -C ledger log --oneline
   ```

---

## Next Experiments to Try

- **Plug in a real LLM:** Replace the body of `propose()` in `agent/proposer.py` with an API call passing `(instructions, program_code, ledger_text)`.
- **Parallel experiments:** Use `git worktree add` to branch `target` into `exp-1`, `exp-2`, ... and evaluate multiple proposals concurrently.
- **Add an RSI outer loop:** Mutate `agent/instructions.md` on the `agent` branch and score each version by the best `target` score reached after $N$ steps.
- **Swap the problem:** Replace `evaluator/benchmark.json`, `evaluator/evaluate.py`, and `target/program.py` — `harness/` and `ledger/` stay unchanged.
