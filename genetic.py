import bisect
import random
from tqdm import tqdm

from fm import fiduccia_mattheyses, Individual


def aligned(solution: str, reference: str) -> str:
    """Swap the names of the two halves if that brings the solution closer to the reference.

    "0011" and "1100" are the same split. Without this, crossover treats them as opposites and
    destroys what both parents have in common.
    """
    same = sum(a == b for a, b in zip(solution, reference))
    return solution if 2 * same >= len(solution) else solution.translate(str.maketrans("01", "10"))


class GLS:
    def __init__(self, vertex_data, max_fm_passes: int, population_size: int, num_parents: int, *,
                 align: bool = False, best_solution=None) -> None:
        self.best_solution: tuple[int, str] = best_solution  # type: ignore
        self.fm_passes = 0
        self.max_fm_passes = max_fm_passes
        self.vertex_data = vertex_data
        self.string_length = len(vertex_data)
        self.population_size = population_size
        self.population = []
        self.num_parents = num_parents
        self.align = align

    def _make_random_solution(self):
        return fiduccia_mattheyses(Individual(self.string_length).string, self.vertex_data)

    def _generate_child(self):
        parents = [solution[1] for solution in random.choices(self.population, k=self.num_parents)]
        if self.align:
            parents = [aligned(parent, parents[0]) for parent in parents]
        indexes = [random.randrange(0, self.num_parents) for _ in range(self.string_length)]
        child = ''.join(k[i] for i, *k in zip(indexes, *parents))
        return child

    def run(self):
        pbar = tqdm(total=self.max_fm_passes, desc="FM Passes")

        with pbar:
            # 1. run initial optimization
            for _ in range(self.population_size):
                local_optimum_connections, local_optimum_solution, n_passes = self._make_random_solution()
                self.fm_passes += n_passes
                pbar.update(n_passes)

                self.population.append((local_optimum_connections, local_optimum_solution))
            self.population.sort(key=lambda d: d[0])
            self.best_solution = self.population[0]

            pbar.update(self.fm_passes)
            while self.fm_passes <= self.max_fm_passes:

                # 2. generate child from population and optimize
                child = self._generate_child()
                optimized_child_connections, optimized_child, n_passes = fiduccia_mattheyses(child, self.vertex_data)

                self.fm_passes += n_passes
                pbar.update(n_passes)
                # print(f"{n_passes=}\t{self.fm_passes=}")

                # pbar.update(n_passes)

                # 3. update population
                if optimized_child_connections <= self.population[-1][0]:
                    self.population.pop()
                    bisect.insort(self.population, (optimized_child_connections, optimized_child), key=lambda d: d[0])
                    self.best_solution = self.population[0]
