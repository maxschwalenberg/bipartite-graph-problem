import bisect
import random
from tqdm import tqdm

from fm import fiduccia_mattheyses, Individual, load_vertices_data


class GLS:
    def __init__(self, vertex_data, max_fm_passes: int, population_size: int, num_parents: int, *,
                 best_solution=None) -> None:
        self.best_solution: tuple[int, str] = best_solution  # type: ignore
        self.fm_passes = 0
        self.max_fm_passes = max_fm_passes
        self.vertex_data = vertex_data
        self.string_length = len(vertex_data)
        self.population_size = population_size
        self.population = []
        self.num_parents = num_parents

    def _make_random_solution(self):
        return fiduccia_mattheyses(Individual(self.string_length).string, self.vertex_data)

    def _generate_child(self):
        parents = [solution[1] for solution in random.choices(self.population, k=self.num_parents)]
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
                # pbar.update(self.fm_passes)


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



# vertices_data = load_vertices_data("Graph500.txt")
# gls = GLS(vertices_data, 1000, 50, 10)
# gls.run()
# print(gls.best_solution)