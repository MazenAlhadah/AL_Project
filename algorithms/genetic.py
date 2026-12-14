import random
import time
from utils.board_utils import count_conflicts, clone_board


class GeneticSolver:
    def __init__(
        self,
        population_size: int = 50,
        max_generations: int = 300,
        mutation_rate: float = 0.1,
        crossover_rate: float = 0.9,
        elitism: int = 2,
        selection_method: str = "tournament",
        crossover_method: str = "uniform_row",
        mutation_method: str = "swap",
        survivor_method: str = "elitism",
        timeout: float = 30.0,
        seed: int | None = None,
    ):
        self.population_size = population_size
        self.max_generations = max_generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elitism = elitism
        self.selection_method = selection_method
        self.crossover_method = crossover_method
        self.mutation_method = mutation_method
        self.survivor_method = survivor_method
        self.timeout = timeout
        self.seed = seed
        self.rng = random.Random(seed)
        self.evaluations = 0

    def _evaluate(self, board: list[list[int]]) -> int:
        self.evaluations += 1
        return count_conflicts(board)

    def _create_individual(self, initial_board: list[list[int]], fixed_mask: list[list[bool]]) -> list[list[int]]:
        """Creates a candidate preserving fixed clues, keeping each row a valid permutation."""
        size = len(initial_board)
        ind = clone_board(initial_board)
        for r in range(size):
            fixed_vals = [ind[r][c] for c in range(size) if fixed_mask[r][c]]
            missing = [num for num in range(1, size + 1) if num not in fixed_vals]
            empty_cols = [c for c in range(size) if not fixed_mask[r][c]]
            while len(missing) < len(empty_cols):
                missing.append(self.rng.randint(1, size))
            self.rng.shuffle(missing)
            for idx, c in enumerate(empty_cols):
                ind[r][c] = missing[idx]
        return ind

    def _select_parent(self, population: list, conflict_scores: list[int], k: int = 3) -> list[list[int]]:
        n = len(population)
        if self.selection_method == "roulette":
            weights = [1.0 / (1.0 + c) for c in conflict_scores]
            total_w = sum(weights)
            pick = self.rng.uniform(0, total_w)
            acc = 0.0
            for idx, w in enumerate(weights):
                acc += w
                if acc >= pick:
                    return clone_board(population[idx])
            return clone_board(population[-1])

        if self.selection_method == "rank":
            ranked_indices = sorted(range(n), key=lambda i: conflict_scores[i])
            # Best individual gets rank n, worst gets rank 1
            ranks = [0] * n
            for rank_pos, idx in enumerate(ranked_indices):
                ranks[idx] = n - rank_pos
            total_r = sum(ranks)
            pick = self.rng.uniform(0, total_r)
            acc = 0.0
            for idx, r_val in enumerate(ranks):
                acc += r_val
                if acc >= pick:
                    return clone_board(population[idx])
            return clone_board(population[ranked_indices[0]])

        # Default: tournament
        k = min(k, n)
        selected_indices = self.rng.sample(range(n), k)
        best_idx = min(selected_indices, key=lambda idx: conflict_scores[idx])
        return clone_board(population[best_idx])

    def _crossover(self, parent1: list[list[int]], parent2: list[list[int]]):
        """Row-preserving crossover operators."""
        if self.rng.random() > self.crossover_rate:
            return clone_board(parent1), clone_board(parent2)

        size = len(parent1)
        if self.crossover_method == "single_point_row" and size > 1:
            pt = self.rng.randint(1, size - 1)
            c1 = [row[:] for row in parent1[:pt]] + [row[:] for row in parent2[pt:]]
            c2 = [row[:] for row in parent2[:pt]] + [row[:] for row in parent1[pt:]]
            return c1, c2

        if self.crossover_method == "two_point_row" and size > 2:
            p1, p2 = sorted(self.rng.sample(range(1, size), 2))
            c1 = [row[:] for row in parent1[:p1]] + [row[:] for row in parent2[p1:p2]] + [row[:] for row in parent1[p2:]]
            c2 = [row[:] for row in parent2[:p1]] + [row[:] for row in parent1[p1:p2]] + [row[:] for row in parent2[p2:]]
            return c1, c2

        # Default: uniform_row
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
        """Row-preserving mutation operators (swap or inversion on mutable cells)."""
        size = len(individual)
        for r in range(size):
            if self.rng.random() < self.mutation_rate:
                mutable_cols = [c for c in range(size) if not fixed_mask[r][c]]
                if len(mutable_cols) >= 2:
                    if self.mutation_method == "inversion" and len(mutable_cols) >= 3:
                        i, j = sorted(self.rng.sample(range(len(mutable_cols)), 2))
                        sub_cols = mutable_cols[i : j + 1]
                        vals = [individual[r][c] for c in sub_cols][::-1]
                        for c, v in zip(sub_cols, vals):
                            individual[r][c] = v
                    else:
                        c1, c2 = self.rng.sample(mutable_cols, 2)
                        individual[r][c1], individual[r][c2] = individual[r][c2], individual[r][c1]

    def _refine_individual(
        self, individual: list[list[int]], fixed_mask: list[list[bool]]
    ) -> tuple[list[list[int]], int]:
        """Hook overridden by MemeticSolver to apply local search."""
        return individual, self._evaluate(individual)

    def _solver_tag(self) -> str:
        return "GA"

    def solve(self, initial_board: list[list[int]]):
        start_time = time.perf_counter()
        self.rng = random.Random(self.seed)
        self.evaluations = 0

        size = len(initial_board)
        fixed_mask = [[initial_board[r][c] != 0 for c in range(size)] for r in range(size)]

        population = []
        conflicts_list = []
        for _ in range(self.population_size):
            ind = self._create_individual(initial_board, fixed_mask)
            ind, conf = self._refine_individual(ind, fixed_mask)
            population.append(ind)
            conflicts_list.append(conf)

        best_idx = min(range(self.population_size), key=lambda i: conflicts_list[i])
        best_board = clone_board(population[best_idx])
        best_conflicts = conflicts_list[best_idx]
        avg_conflicts = sum(conflicts_list) / self.population_size

        tag = self._solver_tag()
        board_history = [
            {
                "frame": 0,
                "board": clone_board(best_board),
                "highlight": None,
                "label": f"{tag} Gen 0 (Best) | Conflicts: {best_conflicts}",
            }
        ]
        history = [best_conflicts]
        avg_history = [round(avg_conflicts, 4)]

        elite_count = max(0, min(self.elitism, self.population_size))
        stagnation = 0
        generations_run = 0
        timed_out = False

        gen = 0
        while best_conflicts != 0 and gen < self.max_generations:
            if time.perf_counter() - start_time >= self.timeout:
                timed_out = True
                break

            gen += 1
            generations_run = gen

            # Stagnation restart: replace worst half of population
            if stagnation >= 80:
                ranked_idx = sorted(range(self.population_size), key=lambda i: conflicts_list[i])
                keep_count = self.population_size - (self.population_size // 2)
                for idx in ranked_idx[keep_count:]:
                    ind = self._create_individual(initial_board, fixed_mask)
                    ind, conf = self._refine_individual(ind, fixed_mask)
                    population[idx] = ind
                    conflicts_list[idx] = conf
                stagnation = 0

            offspring = []
            offspring_conflicts = []
            target_offspring = (
                self.population_size if self.survivor_method == "mu_plus_lambda" else (self.population_size - elite_count)
            )

            while len(offspring) < target_offspring:
                p1 = self._select_parent(population, conflicts_list)
                p2 = self._select_parent(population, conflicts_list)
                c1, c2 = self._crossover(p1, p2)
                self._mutate(c1, fixed_mask)
                c1, conf1 = self._refine_individual(c1, fixed_mask)
                offspring.append(c1)
                offspring_conflicts.append(conf1)

                if len(offspring) < target_offspring:
                    self._mutate(c2, fixed_mask)
                    c2, conf2 = self._refine_individual(c2, fixed_mask)
                    offspring.append(c2)
                    offspring_conflicts.append(conf2)

            if self.survivor_method == "mu_plus_lambda":
                combined = list(zip(conflicts_list + offspring_conflicts, population + offspring))
                combined.sort(key=lambda x: x[0])
                selected = combined[: self.population_size]
                conflicts_list = [c for c, _ in selected]
                population = [clone_board(ind) for _, ind in selected]
            else:
                ranked = sorted(zip(conflicts_list, population), key=lambda x: x[0])
                elites = ranked[:elite_count]
                population = [clone_board(ind) for _, ind in elites] + offspring
                conflicts_list = [c for c, _ in elites] + offspring_conflicts

            gen_best_idx = min(range(self.population_size), key=lambda i: conflicts_list[i])
            gen_best_conflicts = conflicts_list[gen_best_idx]
            avg_conflicts = sum(conflicts_list) / self.population_size

            if gen_best_conflicts < best_conflicts:
                best_conflicts = gen_best_conflicts
                best_board = clone_board(population[gen_best_idx])
                stagnation = 0
            else:
                stagnation += 1

            history.append(best_conflicts)
            avg_history.append(round(avg_conflicts, 4))
            board_history.append(
                {
                    "frame": gen,
                    "board": clone_board(best_board),
                    "highlight": None,
                    "label": f"{tag} Gen {gen} (Best) | Conflicts: {best_conflicts}",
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
            "algorithm": tag,
            "solved": solved,
            "time": elapsed,
            "iterations": generations_run,
            "evaluations": self.evaluations,
            "conflicts": best_conflicts,
            "status": status,
            "history": history,
            "avg_history": avg_history,
        }
        return best_board, board_history, metrics