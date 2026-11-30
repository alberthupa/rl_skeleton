"""Target program (#1): nearest-neighbor + 2-opt local search."""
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
