import random
import time
from utils.board_utils import count_conflicts, clone_board, is_initial_board_valid
from algorithms.genetic import GeneticSolver


class MemeticSolver(GeneticSolver):
    def __init__(
        self,
        population_size: int = 50,
        max_generations: int = 300,
        mutation_rate: float = 0.1,
        crossover_rate: float = 0.9,
        elitism: int = 2,
        local_search_rate: float = 0.3,
        local_search_steps: int = 5,
        timeout: float = 5.0,
        seed: int | None = None,
    ):
        super().__init__(
            population_size=population_size,
            max_generations=max_generations,
            mutation_rate=mutation_rate,
            crossover_rate=crossover_rate,
            elitism=elitism,
            timeout=timeout,
            seed=seed,
        )
        self.local_search_rate = local_search_rate
        self.local_search_steps = local_search_steps

    def _local_search(self, individual: list[list[int]], fixed_mask: list[list[bool]]) -> tuple[list[list[int]], int]:
        """
        Bounded Hill-Climbing Local Search:
        Attempts up to `local_search_steps` random mutable-cell swaps within rows,
        accepting only moves that strictly reduce constraint conflicts.
        """
        size = len(individual)
        current_conflicts = count_conflicts(individual)
        if current_conflicts == 0 or self.local_search_steps <= 0:
            return individual, current_conflicts

        mutable_rows = [r for r in range(size) if sum(1 for c in range(size) if not fixed_mask[r][c]) >= 2]
        if not mutable_rows:
            return individual, current_conflicts

        for _ in range(self.local_search_steps):
            if current_conflicts == 0:
                break
            r = self.rng.choice(mutable_rows)
            mutable_cols = [c for c in range(size) if not fixed_mask[r][c]]
            c1, c2 = self.rng.sample(mutable_cols, 2)

            individual[r][c1], individual[r][c2] = individual[r][c2], individual[r][c1]
            new_conflicts = count_conflicts(individual)
            if new_conflicts < current_conflicts:
                current_conflicts = new_conflicts
            else:
                individual[r][c1], individual[r][c2] = individual[r][c2], individual[r][c1]

        return individual, current_conflicts

    def solve(self, initial_board: list[list[int]]):
        start_time = time.perf_counter()
        self.rng = random.Random(self.seed)

        if not is_initial_board_valid(initial_board):
            board = clone_board(initial_board)
            return (
                board,
                [{"frame": 0, "board": board, "highlight": None, "label": "Invalid Initial Board"}],
                {
                    "algorithm": "MA",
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
        conflicts_list = []
        for ind in population:
            if self.rng.random() < self.local_search_rate:
                ind, conf = self._local_search(ind, fixed_mask)
            else:
                conf = count_conflicts(ind)
            conflicts_list.append(conf)

        best_idx = min(range(self.population_size), key=lambda i: conflicts_list[i])
        best_board = clone_board(population[best_idx])
        best_conflicts = conflicts_list[best_idx]

        board_history = [
            {
                "frame": 0,
                "board": clone_board(best_board),
                "highlight": None,
                "label": f"MA Gen 0 (Best Candidate) | Conflicts: {best_conflicts}",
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

            if stagnation >= 80:
                restart_count = max(1, self.population_size // 2)
                for _ in range(restart_count):
                    if len(new_population) < self.population_size:
                        ind = self._create_individual(initial_board, fixed_mask)
                        if self.rng.random() < self.local_search_rate:
                            ind, _ = self._local_search(ind, fixed_mask)
                        new_population.append(ind)
                stagnation = 0

            while len(new_population) < self.population_size:
                p1 = self._tournament_selection(population, conflicts_list)
                p2 = self._tournament_selection(population, conflicts_list)
                c1, c2 = self._crossover(p1, p2)
                self._mutate(c1, fixed_mask)
                self._mutate(c2, fixed_mask)

                if self.rng.random() < self.local_search_rate:
                    c1, _ = self._local_search(c1, fixed_mask)
                if self.rng.random() < self.local_search_rate:
                    c2, _ = self._local_search(c2, fixed_mask)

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
                    "label": f"MA Gen {gen} (Best Candidate) | Conflicts: {best_conflicts}",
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
            "algorithm": "MA",
            "solved": solved,
            "time": elapsed,
            "iterations": generations_run,
            "conflicts": best_conflicts,
            "status": status,
            "history": history,
        }
        return best_board, board_history, metrics