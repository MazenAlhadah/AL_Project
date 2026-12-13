import copy
import unittest
from utils.board_utils import is_solution_valid, is_initial_board_valid, count_conflicts
from utils.dataset_loader import load_or_create_dataset
from algorithms.backtracking import BacktrackingSolver
from algorithms.genetic import GeneticSolver
from algorithms.memetic import MemeticSolver


SAMPLE_4X4 = [
    [1, 0, 0, 4],
    [0, 0, 3, 0],
    [0, 1, 0, 0],
    [4, 0, 0, 2],
]

UNSOLVABLE_4X4 = [
    [1, 2, 3, 0],
    [0, 0, 0, 4],
    [0, 0, 0, 0],
    [0, 0, 0, 0],
]


class TestSudokuAlgorithms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = load_or_create_dataset()
        puzzles = data["puzzles"]
        cls.easy_4x4 = next(p["grid"] for p in puzzles if p["size"] == 4 and p["difficulty"] == "Easy")
        cls.easy_6x6 = next(p["grid"] for p in puzzles if p["size"] == 6 and p["difficulty"] == "Easy")
        cls.easy_9x9 = next(p["grid"] for p in puzzles if p["size"] == 9 and p["difficulty"] == "Easy")

    def test_backtracking_solves_4x4_6x6_9x9(self):
        solver = BacktrackingSolver(timeout=5.0)
        for grid in (SAMPLE_4X4, self.easy_4x4, self.easy_6x6, self.easy_9x9):
            solved_board, frames, metrics = solver.solve(grid)
            self.assertTrue(metrics["solved"])
            self.assertTrue(is_solution_valid(grid, solved_board))
            self.assertGreater(len(frames), 0)

    def test_genetic_and_memetic_solve_4x4_and_6x6(self):
        ga = GeneticSolver(population_size=40, max_generations=200, timeout=10.0, seed=42)
        ma = MemeticSolver(population_size=40, max_generations=200, timeout=10.0, seed=42)

        for grid in (self.easy_4x4, self.easy_6x6):
            ga_board, _, ga_m = ga.solve(grid)
            self.assertTrue(ga_m["solved"])
            self.assertTrue(is_solution_valid(grid, ga_board))

            ma_board, _, ma_m = ma.solve(grid)
            self.assertTrue(ma_m["solved"])
            self.assertTrue(is_solution_valid(grid, ma_board))

    def test_respects_max_generations(self):
        max_gens = 7
        ga = GeneticSolver(population_size=12, max_generations=max_gens, timeout=30.0, seed=101)
        _, ga_frames, ga_m = ga.solve(self.easy_9x9)
        self.assertLessEqual(ga_m["iterations"], max_gens)
        self.assertEqual(len(ga_m["history"]), ga_m["iterations"] + 1)
        self.assertEqual(len(ga_frames), ga_m["iterations"] + 1)

        ma = MemeticSolver(population_size=12, max_generations=max_gens, local_search_steps=3, timeout=30.0, seed=101)
        _, ma_frames, ma_m = ma.solve(self.easy_9x9)
        self.assertLessEqual(ma_m["iterations"], max_gens)
        self.assertEqual(len(ma_m["history"]), ma_m["iterations"] + 1)
        self.assertEqual(len(ma_frames), ma_m["iterations"] + 1)

    def test_all_operators_preserve_clues_and_row_permutations(self):
        operator_configs = [
            {"selection_method": "tournament", "crossover_method": "uniform_row", "mutation_method": "swap", "survivor_method": "elitism", "elitism": 2},
            {"selection_method": "roulette", "crossover_method": "single_point_row", "mutation_method": "inversion", "survivor_method": "elitism", "elitism": 0},
            {"selection_method": "rank", "crossover_method": "two_point_row", "mutation_method": "swap", "survivor_method": "mu_plus_lambda", "elitism": 2},
        ]
        size = len(self.easy_9x9)
        expected_digits = list(range(1, size + 1))

        for cfg in operator_configs:
            ga = GeneticSolver(population_size=16, max_generations=10, timeout=10.0, seed=77, **cfg)
            board, _, _ = ga.solve(self.easy_9x9)
            for r in range(size):
                self.assertEqual(sorted(board[r]), expected_digits)
                for c in range(size):
                    if self.easy_9x9[r][c] != 0:
                        self.assertEqual(board[r][c], self.easy_9x9[r][c])

    def test_memetic_local_search_monotonic_and_zero_rate(self):
        size = len(self.easy_9x9)
        fixed_mask = [[self.easy_9x9[r][c] != 0 for c in range(size)] for r in range(size)]

        for method in ("targeted", "random"):
            ma = MemeticSolver(population_size=10, max_generations=5, local_search_steps=10, local_search_method=method, seed=55)
            ind = ma._create_individual(self.easy_9x9, fixed_mask)
            before_conf = count_conflicts(ind)
            refined_ind, after_conf = ma._local_search(copy.deepcopy(ind), fixed_mask)
            self.assertLessEqual(after_conf, before_conf)
            self.assertEqual(after_conf, count_conflicts(refined_ind))

        ga = GeneticSolver(population_size=12, max_generations=5, timeout=10.0, seed=99)
        ma_zero = MemeticSolver(population_size=12, max_generations=5, local_search_rate=0.0, local_search_steps=10, timeout=10.0, seed=99)
        _, _, ga_m = ga.solve(self.easy_9x9)
        _, _, ma_m = ma_zero.solve(self.easy_9x9)
        self.assertEqual(ga_m["evaluations"], ma_m["evaluations"])

    def test_unsolvable_board_handled_cleanly(self):
        bt = BacktrackingSolver(timeout=2.0)
        _, _, m = bt.solve(UNSOLVABLE_4X4)
        self.assertFalse(m["solved"])
        self.assertIn("No Solution", m["status"])

    def test_initial_board_validation_catches_duplicates(self):
        invalid_board = [
            [1, 1, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ]
        self.assertFalse(is_initial_board_valid(invalid_board))


if __name__ == "__main__":
    unittest.main()