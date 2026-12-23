import random
from typing import NamedTuple


class Vertex(NamedTuple):
    index: int
    n_neighbors: int
    neighbors: set[int]


class NetGain(NamedTuple):
    gain: int
    vertex: int
    n_neighbors: int


PartitionsType = list[set[int]]


class FMStructure:
    def __init__(self, net_gains: list[list[NetGain]]):
        self.net_gains: list[list[NetGain]] = net_gains
        self.max_gain_pointers: list[int] = []
        self.partitions_gain_positions: list[PartitionsType] = []
        self.partitions_vertex_gain_positions: list[dict[int, int]] = []
        self.max_degree: int = 0
        self.create_gain_arrays()

    def create_gain_arrays(self):
        # max_degree is maximum number of neighbors

        max_degree = max(el.n_neighbors for gains in self.net_gains for el in gains)
        self.max_degree = max_degree

        partitions_gain_positions = [
            [set() for _ in range(0, 2 * max_degree + 1)],
            [set() for _ in range(0, 2 * max_degree + 1)],
        ]
        max_gain_position = [-max_degree, -max_degree]
        partitions_vertex_gain_positions = [dict(), dict()]

        for partition in [0, 1]:
            for el in self.net_gains[partition]:
                gain = el.gain
                gain_position = gain + max_degree
                vertex_index = el.vertex

                # update pointer
                current_best_gain = max_gain_position[partition]
                if gain_position > current_best_gain:
                    max_gain_position[partition] = gain_position

                # append to gain position list
                partitions_gain_positions[partition][gain_position].add(vertex_index)
                partitions_vertex_gain_positions[partition][vertex_index] = gain_position

        self.partitions_gain_positions = partitions_gain_positions
        self.max_gain_pointers = max_gain_position
        self.partitions_vertex_gain_positions = partitions_vertex_gain_positions

    def find_vertex_to_move(self, partitions: PartitionsType) -> tuple[bool, int, int] | tuple[bool, None, None]:
        found_element = False

        # check length of partitions
        if len(partitions[0]) == len(partitions[1]):
            if self.max_gain_pointers[0] >= 0 or self.max_gain_pointers[1] >= 0:
                found_element = True
                if self.max_gain_pointers[0] > self.max_gain_pointers[1]:
                    move_from_partition = 0
                elif self.max_gain_pointers[0] < self.max_gain_pointers[1]:
                    move_from_partition = 1
                else:
                    move_from_partition = random.randint(0, 1)
        else:
            if len(partitions[0]) > len(partitions[1]):
                move_from_partition = 0
            else:
                move_from_partition = 1

            if self.max_gain_pointers[move_from_partition] >= 0:
                found_element = True

        if found_element:
            chosen_vertex: int = random.choice(tuple(self.partitions_gain_positions[move_from_partition][
                                                         self.max_gain_pointers[move_from_partition]]))
            return True, chosen_vertex, move_from_partition
        else:
            return False, None, None

    def update_pointers(self):
        for partition_i in [0, 1]:
            partition = self.partitions_gain_positions[partition_i]
            pointer = min(self.max_gain_pointers[partition_i] + 2, len(partition) - 1)
            while pointer >= 0 and not partition[pointer]:
                pointer -= 1
            self.max_gain_pointers[partition_i] = pointer

    def move_vertex_gain(self, vertex: int, partition: int, net_gain_change: int):
        gains_index = self.partitions_vertex_gain_positions[partition].get(vertex)
        if gains_index is None:
            return
        new_gain_position = gains_index + net_gain_change
        self.partitions_vertex_gain_positions[partition][vertex] = new_gain_position
        partition_gains = self.partitions_gain_positions[partition]
        partition_gains[gains_index].remove(vertex)
        partition_gains[new_gain_position].add(vertex)

    def move_vertex_and_update_gains(
            self,
            vertex_data: list[Vertex],
            partitions: PartitionsType,
            partition_to_move_from: int,
            vertex_to_move: int,
            current_solution_fitness: int,
    ):

        # move vertex in partitions
        partitions[partition_to_move_from].remove(vertex_to_move)
        partitions[1 - partition_to_move_from].add(vertex_to_move)

        # this also means updating the current solution fitness
        # --> decreasing by gain of the move (could also mean increase...)
        current_solution_fitness -= (
                self.max_gain_pointers[partition_to_move_from] - self.max_degree
        )

        # update neighbors gains:
        # if the neighbor is in the partition where vertex was moved from ---> net_gain += 1
        # ELSE ---> net_gain -= 1
        # this means a shifting of gain position in list

        partition_set_to_move_from = partitions[partition_to_move_from]
        for neighbor in vertex_data[vertex_to_move].neighbors:
            # check if they WERE in same partition
            if neighbor in partition_set_to_move_from:
                neighbor_partition = partition_to_move_from
                net_gain_change = 2
            else:
                neighbor_partition = 1 - partition_to_move_from
                net_gain_change = -2

            self.move_vertex_gain(neighbor, neighbor_partition, net_gain_change)

        # update pointer if necessary

        # convert the moved vertex from free to locked
        self.partitions_gain_positions[partition_to_move_from][
            self.max_gain_pointers[partition_to_move_from]
        ].remove(vertex_to_move)
        self.partitions_vertex_gain_positions[partition_to_move_from].pop(vertex_to_move)

        self.update_pointers()

        return partitions, current_solution_fitness


def compute_net_gains(partitions: PartitionsType, vertex_data: list[Vertex]) -> list[list[NetGain]]:
    # compute net gains
    # by how much does changing improve the solution
    net_gains = [[], []]
    for partition in [0, 1]:
        for element in partitions[partition]:
            element_vertex_entry = vertex_data[element]
            element_neighbors = element_vertex_entry.neighbors

            total_neighbors = len(element_neighbors)
            # current_connections = 0
            # for neighbor in element_neighbors:
            #     # abs(partition - 1) --> 0 if partition == 1 else 1
            #     if neighbor in partitions[1 - partition]:
            #         current_connections += 1
            current_connections = len(set(element_neighbors).intersection(partitions[1 - partition]))

            # switching partition results in new_connection = n_neighbors - current_connections
            new_connections = total_neighbors - current_connections
            net_gain = current_connections - new_connections
            # ?? net_gain = current_connections - (total_neighbors - current_connections) = total_neighbors
            net_gains[partition].append(NetGain(net_gain, element, total_neighbors))
    return net_gains


def fiduccia_mattheyses(solution: str, vertex_data: list[Vertex], assert_equality=False) -> tuple[int, str, int]:
    # solution = generate_solution_from_partition(partitions)
    n_passes = 0
    best_solution = None, None
    solution_improved = True
    while solution_improved:
        # init
        solution_individual = Individual(
            init_value=solution, assert_equality=assert_equality
        )
        partitions: list[set[int]] = generate_partitions_from_solution(solution)
        current_solution_fitness: int = solution_individual.calculate_fitness(vertex_data)

        # start = time.time()
        net_gains = compute_net_gains(partitions, vertex_data)
        # print(f"net gains: {time.time() - start}")

        # start = time.time()
        fm_data_structure = FMStructure(net_gains)
        # print(f"fm structure: {time.time() - start}")

        # keep track of best solution
        # A child of the genetic search can start with two halves of different size. That is not a
        # valid solution, so any balanced one found from here on beats it.
        balanced = len(partitions[0]) == len(partitions[1])
        best_solution = (current_solution_fitness if balanced else float("inf"), solution_individual.string)

        # start optimizing
        solution_improved = False
        found_move = True
        # start = time.time()
        while found_move:
            found_move, vertex_to_move, move_from_partition = (
                fm_data_structure.find_vertex_to_move(partitions)
            )
            if not found_move:
                solution = best_solution[1]
                continue

            partitions, current_solution_fitness = (
                fm_data_structure.move_vertex_and_update_gains(
                    vertex_data,
                    partitions,
                    move_from_partition,
                    vertex_to_move,
                    current_solution_fitness,
                )
            )

            if current_solution_fitness < best_solution[0] and len(partitions[0]) == len(partitions[1]):
                solution_improved = True

                best_solution = (
                    current_solution_fitness,
                    generate_solution_from_partition(
                        partitions
                    ),
                )
        n_passes += 1

    # print(f"all moves: {time.time() - start}")

    best_solution_connections, best_solution_string = best_solution
    return best_solution_connections, best_solution_string, n_passes


def generate_partitions_from_solution(solution: str) -> PartitionsType:
    partitions = [set(), set()]
    for i, k in enumerate(solution):
        partitions[int(k)].add(i)
    return partitions


def generate_solution_from_partition(partitions: PartitionsType) -> str:
    solution: list[str] = ['0'] * sum(map(len, partitions))  # type: ignore
    for element in partitions[1]:
        solution[element] = '1'
    return "".join(solution)


class Individual:
    def __init__(
            self, string_length=None, init_value=None, assert_equality: bool = True
    ):
        # calculate string length based on vertex data

        if init_value is None:
            # generate random initialization value

            all_elements_list = list(range(string_length))
            random.shuffle(all_elements_list)
            partitions = [set(all_elements_list[:string_length // 2]), set(all_elements_list[string_length // 2:])]
            self.string = generate_solution_from_partition(partitions)
        else:
            self.string = init_value
            partitions = generate_partitions_from_solution(self.string)

        if assert_equality:
            # ensure equality constraint
            assert len(partitions[0]) == len(partitions[1])
            assert self.string.count("0") == self.string.count("1")

    def calculate_fitness(self, vertex_data: list[Vertex]):
        # loop through both partitions
        # create partitions of indices of vertex data
        partition_elements = generate_partitions_from_solution(self.string)

        # get connections between both partitions
        # sum up connections that go from partition 0 to 1
        connections = 0
        for element in partition_elements[0]:
            # the elements are indices of the vertices, but they are zero based as opposed to
            # one-based like the neighbor references in the vertex data file
            element_vertex_entry = vertex_data[element]

            assert element == element_vertex_entry.index
            element_neighbors = element_vertex_entry.neighbors
            connections += len(set(element_neighbors).intersection(partition_elements[1]))

        return connections


def load_vertices_data(path_to_vertices_file: 'str | os.PathLike[str]') -> list[Vertex]:
    import re
    vertices_data = []
    with open(path_to_vertices_file, "r") as f:
        for line in f:
            n_vertex, _, n_neighbors, *neighbors_str = re.split(r'\s+', line.strip())
            n_vertex, n_neighbors = int(n_vertex) - 1, int(n_neighbors)
            neighbors = set(int(neighbor) - 1 for neighbor in neighbors_str)
            assert len(neighbors) == n_neighbors
            vertices_data.append(Vertex(n_vertex, n_neighbors, neighbors))
    return vertices_data


