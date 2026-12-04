import random
import time
from utils.board_utils import count_conflicts, clone_board, is_initial_board_valid


class GeneticSolver:
    def __init__(
        self,
        population_size: int = 50,
        max_generations: int = 300,
        mutation_rate: float = 0.1,
        crossover_rate: float = 0.9,
        elitism: int = 2,
        timeout: float = 5.0,
        seed: int | None = None,
    ):
        self.population_size = population_size
        self.max_generations = max_generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elitism = elitism
        self.timeout = timeout
        self.seed = seed
        self.rng = random.Random(seed)

    def _create_individual(self, initial_board: list[list[int]], fixed_mask: list[list[bool]]) -> list[list[int]]:
        """Creates a candidate where each row is a permutation of 1..N preserving fixed clues."""
        size = len(initial_board)
        ind = clone_board(initial_board)
        for r in range(size):
            fixed_vals = [ind[r][c] for c in range(size) if fixed_mask[r][c]]
            missing = [num for num in range(1, size + 1) if num not in fixed_vals]
            empty_cols = [c for c in range(size) if not fixed_mask[r][c]]
            self.rng.shuffle(missing)
            for idx, c in enumerate(empty_cols):
                ind[r][c] = missing[idx]
        return ind

    def _tournament_selection(self, population: list, conflict_scores: list[int], k: int = 3) -> list[list[int]]:
        k = min(k, len(population))
        selected_indices = self.rng.sample(range(len(population)), k)
        best_idx = min(selected_indices, key=lambda idx: conflict_scores[idx])
        return clone_board(population[best_idx])

    def _crossover(self, parent1: list[list[int]], parent2: list[list[int]]):
        """Row-wise uniform crossover applied with probability `crossover_rate`."""
        if self.rng.random() > self.crossover_rate:
            return clone_board(parent1), clone_board(parent2)

        size = len(parent1)
        child1, child2 = [], []
        for r in range(size):
            if self.rng.random() < 0.5:
                child1.append(parent1[r][:])
                child2.append(parent2[r][:])
            else:
                child1.append(parent2[r][:])
                child2.append(parent1[r][:])
        return child1, child2

    def _mutate(self, individual: list[list[int]], fixed_mask: list[list[bool]]):
        """Swaps two non-fixed cells within a row with probability `mutation_rate`."""
        size = len(individual)
        for r in range(size):
            if self.rng.random() < self.mutation_rate:
                mutable_cols = [c for c in range(size) if not fixed_mask[r][c]]
                if len(mutable_cols) >= 2:
                    c1, c2 = self.rng.sample(mutable_cols, 2)
                    individual[r][c1], individual[r][c2] = individual[r][c2], individual[r][c1]

    def solve(self, initial_board: list[list[int]]):
        start_time = time.perf_counter()
        self.rng = random.Random(self.seed)

        if not is_initial_board_valid(initial_board):
            board = clone_board(initial_board)
            return (
                board,
                [{"frame": 0, "board": board, "highlight": None, "label": "Invalid Initial Board"}],
                {
                    "algorithm": "GA",
                    "solved": False,
                    "time": time.perf_counter() - start_time,
                    "iterations": 0,
                    "conflicts": count_conflicts(board),
                    "status": "No Solution (Invalid Initial Clues)",
                    "history": [],
                },
            )

        size = len(initial_board)
        fixed_mask = [[initial_board[r][c] != 0 for c in range(size)] for r in range(size)]

        population = [self._create_individual(initial_board, fixed_mask) for _ in range(self.population_size)]
        conflicts_list = [count_conflicts(ind) for ind in population]

        best_idx = min(range(self.population_size), key=lambda i: conflicts_list[i])
        best_board = clone_board(population[best_idx])
        best_conflicts = conflicts_list[best_idx]

        board_history = [
            {
                "frame": 0,
                "board": clone_board(best_board),
                "highlight": None,
                "label": f"GA Gen 0 (Best Candidate) | Conflicts: {best_conflicts}",
            }
        ]
        history = [best_conflicts]

        elite_count = max(1, min(self.elitism, self.population_size))
        stagnation = 0
        generations_run = 0
        timed_out = False

        for gen in range(1, self.max_generations + 1):
            if best_conflicts == 0:
                break
            if time.perf_counter() - start_time >= self.timeout:
                timed_out = True
                break

            generations_run = gen
            ranked = sorted(zip(conflicts_list, population), key=lambda x: x[0])
            new_population = [clone_board(ind) for _, ind in ranked[:elite_count]]

            if stagnation >= 100:
                restart_count = max(1, self.population_size // 2)
                for _ in range(restart_count):
                    if len(new_population) < self.population_size:
                        new_population.append(self._create_individual(initial_board, fixed_mask))
                stagnation = 0

            while len(new_population) < self.population_size:
                p1 = self._tournament_selection(population, conflicts_list)
                p2 = self._tournament_selection(population, conflicts_list)
                c1, c2 = self._crossover(p1, p2)
                self._mutate(c1, fixed_mask)
                self._mutate(c2, fixed_mask)
                new_population.append(c1)
                if len(new_population) < self.population_size:
                    new_population.append(c2)

            population = new_population
            conflicts_list = [count_conflicts(ind) for ind in population]

            gen_best_idx = min(range(self.population_size), key=lambda i: conflicts_list[i])
            gen_best_conflicts = conflicts_list[gen_best_idx]

            if gen_best_conflicts < best_conflicts:
                best_conflicts = gen_best_conflicts
                best_board = clone_board(population[gen_best_idx])
                stagnation = 0
            else:
                stagnation += 1

            history.append(best_conflicts)
            board_history.append(
                {
                    "frame": gen,
                    "board": clone_board(best_board),
                    "highlight": None,
                    "label": f"GA Gen {gen} (Best Candidate) | Conflicts: {best_conflicts}",
                }
            )

        elapsed = time.perf_counter() - start_time
        solved = best_conflicts == 0

        if solved:
            status = "Solved"
        elif timed_out:
            status = f"No Solution (Timeout {self.timeout}s)"
        else:
            status = "No Solution (Max Generations Reached)"

        metrics = {
            "algorithm": "GA",
            "solved": solved,
            "time": elapsed,
            "iterations": generations_run,
            "conflicts": best_conflicts,
            "status": status,
            "history": history,
        }
        return best_board, board_history, metrics