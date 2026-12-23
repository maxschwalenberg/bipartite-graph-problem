"""Test graphs with different structure. Generated graphs are the same on every run."""

import math
import random
from pathlib import Path

from fm import Vertex, load_vertices_data

ROOT = Path(__file__).resolve().parent


def build(n, edges):
    neighbors = [set() for _ in range(n)]
    for a, b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    return [Vertex(i, len(s), s) for i, s in enumerate(neighbors)]


def pairs(n):
    return ((a, b) for a in range(n) for b in range(a + 1, n))


def geometric(n, degree):
    """Random points in a square, connected if they are close."""
    rng = random.Random(1)
    points = [(rng.random(), rng.random()) for _ in range(n)]
    radius = math.sqrt(degree / (n * math.pi))
    return build(n, [(a, b) for a, b in pairs(n) if math.dist(points[a], points[b]) < radius])


def uniform(n, degree):
    """Every pair is connected with the same probability: no structure to find."""
    rng = random.Random(2)
    return build(n, [e for e in pairs(n) if rng.random() < degree / (n - 1)])


def communities(n, groups, inside, outside):
    """Dense groups with few connections between them (mean degrees inside and outside)."""
    rng = random.Random(3)
    size = n // groups
    p_in, p_out = inside / (size - 1), outside / (n - size)
    return build(n, [(a, b) for a, b in pairs(n) if rng.random() < (p_in if a // size == b // size else p_out)])


def grid(rows, columns):
    """With an even number of columns, the best cut goes straight across and cuts `rows` edges."""
    at = lambda r, c: r * columns + c  # noqa: E731
    return build(rows * columns, [(at(r, c), at(r, c + 1)) for r in range(rows) for c in range(columns - 1)]
                 + [(at(r, c), at(r + 1, c)) for r in range(rows - 1) for c in range(columns)])


def small_world(n, k, rewired):
    """A ring in which every node knows its k nearest neighbours, with some edges sent elsewhere."""
    rng = random.Random(4)
    edges = set()
    for a in range(n):
        for step in range(1, k // 2 + 1):
            b = rng.randrange(n) if rng.random() < rewired else (a + step) % n
            if a != b:
                edges.add((min(a, b), max(a, b)))
    return build(n, edges)


GRAPHS = {
    "Geometric 500": lambda: load_vertices_data(ROOT / "Graph500.txt"),
    "Geometric 1000": lambda: geometric(1000, 10),
    "Grid 20 x 26": lambda: grid(20, 26),
    "Communities 500": lambda: communities(500, 10, 8, 1),
    "Small world 500": lambda: small_world(500, 6, 0.05),
    "Random 500": lambda: uniform(500, 5),
}

# Fewest edges cut in 2,000 runs of METIS (pymetis, recursive bisection, only exactly equal halves).
# Not proven to be optimal, except for the grid.
METIS = {
    "Geometric 500": 2,
    "Geometric 1000": 37,
    "Grid 20 x 26": 20,
    "Communities 500": 125,
    "Small world 500": 38,
    "Random 500": 226,
}
