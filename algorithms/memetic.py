from utils.board_utils import get_box_dimensions
from algorithms.genetic import GeneticSolver


class MemeticSolver(GeneticSolver):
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
        local_search_rate: float = 1.0,
        local_search_steps: int = 5,
        local_search_method: str = "targeted",
        timeout: float = 30.0,
        seed: int | None = None,
    ):
        super().__init__(
            population_size=population_size,
            max_generations=max_generations,
            mutation_rate=mutation_rate,
            crossover_rate=crossover_rate,
            elitism=elitism,
            selection_method=selection_method,
            crossover_method=crossover_method,
            mutation_method=mutation_method,
            survivor_method=survivor_method,
            timeout=timeout,
            seed=seed,
        )
        self.local_search_rate = local_search_rate
        self.local_search_steps = local_search_steps
        self.local_search_method = local_search_method

    def _solver_tag(self) -> str:
        return "MA"

    def _find_conflicting_cells(self, board: list[list[int]], fixed_mask: list[list[bool]]) -> list[tuple[int, int]]:
        """Returns mutable (r, c) cells involved in column or box duplicates."""
        size = len(board)
        box_r, box_c = get_box_dimensions(size)
        conflicting = set()

        for c in range(size):
            seen = {}
            for r in range(size):
                val = board[r][c]
                if val in seen:
                    if not fixed_mask[r][c]:
                        conflicting.add((r, c))
                    prev_r = seen[val]
                    if not fixed_mask[prev_r][c]:
                        conflicting.add((prev_r, c))
                else:
                    seen[val] = r

        for br in range(0, size, box_r):
            for bc in range(0, size, box_c):
                seen = {}
                for r in range(br, br + box_r):
                    for c in range(bc, bc + box_c):
                        val = board[r][c]
                        if val in seen:
                            if not fixed_mask[r][c]:
                                conflicting.add((r, c))
                            pr, pc = seen[val]
                            if not fixed_mask[pr][pc]:
                                conflicting.add((pr, pc))
                        else:
                            seen[val] = (r, c)

        return list(conflicting)

    def _local_search(self, individual: list[list[int]], fixed_mask: list[list[bool]]) -> tuple[list[list[int]], int]:
        """
        Bounded Hill-Climbing Local Search:
        - 'targeted': picks a cell violating column/box constraints and swaps it with another mutable cell in the same row.
        - 'random': baseline random intra-row swap.
        """
        size = len(individual)
        current_conflicts = self._evaluate(individual)
        if current_conflicts == 0 or self.local_search_steps <= 0:
            return individual, current_conflicts

        for _ in range(self.local_search_steps):
            if current_conflicts == 0:
                break

            if self.local_search_method == "targeted":
                conf_cells = self._find_conflicting_cells(individual, fixed_mask)
                if not conf_cells:
                    break
                r, c1 = self.rng.choice(conf_cells)
                other_cols = [c for c in range(size) if not fixed_mask[r][c] and c != c1]
                if not other_cols:
                    continue
                c2 = self.rng.choice(other_cols)
            else:
                mutable_rows = [r for r in range(size) if sum(1 for c in range(size) if not fixed_mask[r][c]) >= 2]
                if not mutable_rows:
                    break
                r = self.rng.choice(mutable_rows)
                mutable_cols = [c for c in range(size) if not fixed_mask[r][c]]
                c1, c2 = self.rng.sample(mutable_cols, 2)

            individual[r][c1], individual[r][c2] = individual[r][c2], individual[r][c1]
            new_conflicts = self._evaluate(individual)
            if new_conflicts < current_conflicts:
                current_conflicts = new_conflicts
            else:
                individual[r][c1], individual[r][c2] = individual[r][c2], individual[r][c1]

        return individual, current_conflicts

    def _refine_individual(
        self, individual: list[list[int]], fixed_mask: list[list[bool]]
    ) -> tuple[list[list[int]], int]:
        if self.rng.random() < self.local_search_rate:
            return self._local_search(individual, fixed_mask)
        return individual, self._evaluate(individual)