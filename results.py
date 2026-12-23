"""Compare local search and genetic local search on six graphs.

    python results.py            # 10 runs per method and graph, a few minutes, writes results/

All methods get the same budget: 2000 local-search passes per run.
"""

import argparse
import csv
import random
import statistics
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import genetic
from fm import Individual, fiduccia_mattheyses
from graphs import GRAPHS, METIS

OUT = Path(__file__).resolve().parent / "results"
BUDGET = 2000
POPULATION = 50


def restarts(vertices):
    used, best = 0, None
    while used <= BUDGET:
        cut, solution, passes = fiduccia_mattheyses(Individual(len(vertices)).string, vertices)
        used += passes
        if best is None or cut < best[0]:
            best = cut, solution
    return best


def evolve(vertices, parents, align):
    search = genetic.GLS(vertices, BUDGET, POPULATION, parents, align=align)
    search.run()
    return search.best_solution


METHODS = {
    "Local search, restarts": (restarts, ()),
    "Genetic, 10 parents": (evolve, (10, False)),
    "Genetic, 2 aligned parents": (evolve, (2, True)),
}


def run(job):
    graph, name, seed = job
    vertices = GRAPHS[graph]()
    random.seed(seed)
    start = time.perf_counter()
    method, args = METHODS[name]
    cut, solution = method(vertices, *args)
    runtime = time.perf_counter() - start
    # Check the result independently of the bookkeeping inside the algorithms.
    assert solution.count("0") == solution.count("1"), "the two halves differ in size"
    assert cut == sum(solution[v.index] != solution[n] for v in vertices for n in v.neighbors) // 2
    return {"graph": graph, "method": name, "seed": seed, "cut_size": cut, "runtime_s": round(runtime, 2)}


def plot(rows, path):
    ink, muted = "#1a1d21", "#6b7280"
    fig, axes = plt.subplots(2, 3, figsize=(11, 5.4), layout="constrained", sharey=True)
    names = list(METHODS)
    for ax, graph in zip(axes.flat, GRAPHS):
        for y, name in enumerate(names):
            cuts = [r["cut_size"] for r in rows if (r["graph"], r["method"]) == (graph, name)]
            mean = statistics.mean(cuts)
            ax.plot(cuts, [y] * len(cuts), "o", ms=7, color="#257de0", alpha=0.4, mec="white")
            ax.plot([mean, mean], [y - 0.25, y + 0.25], color=ink, lw=2)
            ax.annotate(f"{mean:.1f}", (mean, y - 0.29), ha="center", va="bottom", color=ink, fontsize=9)
        ax.axvline(METIS[graph], color=muted, lw=1.5, ls=(0, (4, 3)), zorder=0)
        ax.set_title(graph, loc="left", fontsize=11, color=ink)
        ax.set_yticks(range(len(names)), names)
        ax.set_ylim(len(names) - 0.6, -0.7)
        ax.margins(x=0.12)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5, integer=True))
        ax.grid(axis="x", color="#eceef1", lw=1)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, colors=muted)
        ax.spines[:].set_visible(False)
    fig.supxlabel("Edges cut, lower is better. Dots: single runs, bar: mean, dashed: best of 2,000 METIS runs. Scales differ.",
                  fontsize=9, color=muted)
    fig.savefig(path, dpi=160)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    jobs = [(graph, name, seed) for graph in GRAPHS for name in METHODS for seed in range(args.runs)]
    with ProcessPoolExecutor(args.workers) as pool:
        rows = list(pool.map(run, jobs))

    OUT.mkdir(exist_ok=True)
    with open(OUT / "results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, rows[0])
        writer.writeheader()
        writer.writerows(rows)
    plot(rows, OUT / "comparison.png")

    print(f"{'graph':<18}{'method':<28}{'mean':>7}{'best':>6}{'worst':>7}{'METIS':>7}{'seconds':>9}")
    for graph in GRAPHS:
        for name in METHODS:
            group = [r for r in rows if (r["graph"], r["method"]) == (graph, name)]
            cuts = [r["cut_size"] for r in group]
            seconds = statistics.mean(r["runtime_s"] for r in group)
            print(f"{graph:<18}{name:<28}{statistics.mean(cuts):>7.1f}{min(cuts):>6}{max(cuts):>7}{METIS[graph]:>7}{seconds:>9.1f}")


if __name__ == "__main__":
    main()
