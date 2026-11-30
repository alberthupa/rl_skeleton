"""Agent / Proposer (#3): inspects target + ledger and proposes a new target program.

Swap `propose()` with an LLM call (passing `instructions`, `program_code`, and
`ledger_text`) to turn this toy loop into a real autoresearch / coding agent.
"""

# Built-in toy candidates so the skeleton runs end-to-end with zero API keys:
_DEMO_CANDIDATES: list[tuple[str, str]] = [
    (
        "greedy nearest-neighbor heuristic",
        '''"""Target program (#1): greedy nearest-neighbor."""
import math

def solve(problem: list[list[float]]) -> list[int]:
    n = len(problem)
    unvisited = set(range(1, n))
    tour = [0]
    while unvisited:
        curr = tour[-1]
        nxt = min(unvisited, key=lambda i: math.dist(problem[curr], problem[i]))
        tour.append(nxt)
        unvisited.remove(nxt)
    return tour
''',
    ),
    (
        "broken experiment (demonstrates git discard)",
        '''"""Target program (#1): intentionally invalid output."""

def solve(problem: list[list[float]]) -> list[int]:
    return [0, 0, 0]  # fails evaluator validity check -> discarded
''',
    ),
    (
        "nearest-neighbor + 2-opt local search",
        '''"""Target program (#1): nearest-neighbor + 2-opt local search."""
import math

def solve(problem: list[list[float]]) -> list[int]:
    n = len(problem)
    unvisited = set(range(1, n))
    tour = [0]
    while unvisited:
        curr = tour[-1]
        nxt = min(unvisited, key=lambda i: math.dist(problem[curr], problem[i]))
        tour.append(nxt)
        unvisited.remove(nxt)

    improved = True
    while improved:
        improved = False
        for i in range(1, n - 1):
            for j in range(i + 1, n):
                a, b = problem[tour[i - 1]], problem[tour[i]]
                c, d = problem[tour[j]], problem[tour[(j + 1) % n]]
                if math.dist(a, c) + math.dist(b, d) < math.dist(a, b) + math.dist(c, d):
                    tour[i : j + 1] = reversed(tour[i : j + 1])
                    improved = True
    return tour
''',
    ),
]


def propose(
    program_code: str,
    ledger_text: str,
    instructions: str,
    step: int,
) -> tuple[str, str]:
    """Return (new_program_code, hypothesis).

    To plug in an LLM, send (instructions, program_code, ledger_text) to your
    model and parse out the updated Python code + one-line hypothesis.
    """
    _ = (program_code, ledger_text, instructions)
    idx = (step - 1) % len(_DEMO_CANDIDATES)
    hypothesis, new_code = _DEMO_CANDIDATES[idx]
    return new_code, hypothesis
