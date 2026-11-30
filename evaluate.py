"""Evaluator (#2): deterministic reward function (read-only to the agent).

Runs target/program.py in an isolated subprocess with a strict time budget,
validates correctness, and returns a continuous scalar score (higher is better).
"""

import json
import math
import subprocess
import sys
from pathlib import Path

BENCHMARK_PATH = Path(__file__).parent / "benchmark.json"
TIMEOUT_SECONDS = 3.0

_RUNNER = """
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("target_program", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
problem = json.loads(sys.stdin.read())
print(json.dumps(mod.solve(problem)))
"""


def evaluate(
    program_path: str | Path,
    benchmark_path: Path = BENCHMARK_PATH,
    timeout_s: float = TIMEOUT_SECONDS,
) -> tuple[float, str]:
    """Return (score, detail). Score is -inf on crash, timeout, or invalid output."""
    problem = json.loads(Path(benchmark_path).read_text())

    try:
        proc = subprocess.run(
            [sys.executable, "-c", _RUNNER, str(program_path)],
            input=json.dumps(problem),
            text=True,
            capture_output=True,
            timeout=timeout_s,
            check=True,
        )
        solution = json.loads(proc.stdout)
    except subprocess.TimeoutExpired:
        return float("-inf"), f"timeout (>{timeout_s}s)"
    except Exception as exc:
        return float("-inf"), f"crash: {type(exc).__name__}"

    n = len(problem)
    if not isinstance(solution, list) or sorted(solution) != list(range(n)):
        return float("-inf"), "invalid solution"

    total_distance = sum(
        math.dist(problem[solution[i]], problem[solution[(i + 1) % n]])
        for i in range(n)
    )
    return -total_distance, "ok"


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("target/program.py")
    score, detail = evaluate(target)
    print(f"score={score:.6f} ({detail})")
