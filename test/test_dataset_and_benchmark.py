import os
import tempfile
import unittest
from utils.dataset_loader import load_or_create_dataset
from utils.puzzle_generator import count_solutions
from benchmark.run_benchmarks import run_all_benchmarks


class TestDatasetAndBenchmark(unittest.TestCase):
    def test_dataset_integrity_and_uniqueness(self):
        data = load_or_create_dataset()
        puzzles = data["puzzles"]
        unsolvable = data["unsolvable_tests"]

        self.assertEqual(len(puzzles), 27)
        self.assertEqual(len(unsolvable), 3)

        for p in puzzles:
            sol_cnt = count_solutions(p["grid"], limit=2)
            self.assertEqual(sol_cnt, 1, f"Puzzle {p['id']} does not have a unique solution")

        for u in unsolvable:
            sol_cnt = count_solutions(u["grid"], limit=1)
            self.assertEqual(sol_cnt, 0, f"Unsolvable puzzle {u['id']} unexpectedly has a solution")

    def test_benchmark_pipeline_outputs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            summary = run_all_benchmarks(
                output_dir=tmpdir,
                config={
                    "repetitions": 1,
                    "total_runs": 81,
                    "population_size": 15,
                    "max_generations": 20,
                    "timeout": 2.0,
                },
            )
            self.assertEqual(summary["total_runs_executed"], 81)
            self.assertEqual(summary["overall_by_algorithm"]["Backtracking"]["verified_solved"], 27)
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "benchmark_raw_243.csv")))
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "benchmark_summary.csv")))
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "benchmark_summary.json")))
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "convergence_ga.png")))
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "convergence_ma.png")))
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "convergence_ga_vs_ma.png")))
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "success_rate_by_size.png")))


if __name__ == "__main__":
    unittest.main()