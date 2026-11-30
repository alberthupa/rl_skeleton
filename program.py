"""Target program (#1): the code being iteratively improved."""


def solve(problem: list[list[float]]) -> list[int]:
    """Return a tour visiting every point once (baseline: original order)."""
    return list(range(len(problem)))
