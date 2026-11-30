"""Target program (#1): greedy nearest-neighbor."""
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
