# Graph bipartitioning with local and evolutionary search

Split a graph into two halves of equal size so that as few edges as possible run between them. The problem is NP-hard, and local search alone often gets stuck in poor solutions. This project tests how much an evolutionary algorithm on top of it helps, and on which graphs.

![Left: a 500-node graph split into two halves. Right: edges cut over time, where the genetic search ends at 5 and restarted local search at 15](results/example.jpg)

## Result

Mean number of edges cut over 10 runs, lower is better. All methods get the same budget of 2,000 local-search passes per run, about 6 seconds for 500 nodes.

| Graph | Local search, restarts | Genetic, 10 parents | Genetic, 2 aligned parents | METIS, best of 2,000 |
|---|---|---|---|---|
| Geometric, 500 nodes | 15.4 | 9.8 | **5.0** | 2 |
| Geometric, 1,000 nodes | 52.5 | 45.2 | **37.0** | 37 |
| Random, 500 nodes | 233.6 | 230.4 | **227.6** | 226 |
| Communities, 500 nodes | **125.0** | 127.8 | 125.4 | 125 |
| Grid, 20 x 26 | 20.0 | 20.0 | 20.0 | 20 |
| Small world, 500 nodes | 38.0 | 38.0 | 38.0 | 38 |

![Edges cut in every run, by graph and method](results/comparison.png)

- **Evolution pays off on the hard graphs.** On three graphs, restarted local search gets stuck and the best genetic variant is clearly better. On the other three, restarts already find the best known cut, so there is nothing left to gain.
- **Aligning the parents matters.** `0011` and `1100` describe the same split with the names of the halves swapped. The first version treated them as opposites, so crossover destroyed what both parents had in common. On the 500-node geometric graph with two parents, aligning them first lowers the mean cut from 8.8 to 5.0.
- **METIS remains the better tool.** It is a standard multilevel partitioner and finds the best cut of 2 on that graph within milliseconds. This project is about understanding the search, not about replacing it.

## How it works

- **`fm.py`**: local search after Fiduccia and Mattheyses. A pass moves every node to the other half once, always taking the move that saves the most edges while keeping the halves equal, and then returns to the best state it saw. Passes repeat until one brings no improvement.
- **`genetic.py`**: genetic local search. It starts with 50 locally optimal solutions. A child takes every node's side from a randomly chosen parent and is then improved by local search. It replaces the worst solution if it is at least as good.
- **`graphs.py`**: the test graphs. `Graph500.txt` comes from the original course project, the others are generated with fixed seeds.
- **`results.py`**: runs the comparison, checks every solution independently and draws the plot.

## Run it

```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python results.py --workers 4
```

This takes a few minutes. The seeds are fixed, so the cut sizes are reproducible.
