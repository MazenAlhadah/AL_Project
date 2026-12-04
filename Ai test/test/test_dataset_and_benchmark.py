import os
from utils.dataset_loader import load_or_create_dataset
from utils.board_utils import is_initial_board_valid, is_solution_valid
from benchmark.run_benchmarks import run_all_benchmarks


def test_dataset_has_27_valid_unique_puzzles(tmp_path):
    ds_path = os.path.join(tmp_path, "test_ds.json")
    ds = load_or_create_dataset(filepath=ds_path, seed_base=20261203)
    puzzles = ds["puzzles"]
    assert len(puzzles) == 27

    seen_ids = set()
    for p in puzzles:
        assert p["id"] not in seen_ids
        seen_ids.add(p["id"])
        assert is_initial_board_valid(p["grid"]) is True
        assert is_solution_valid(p["grid"], p["solution"]) is True


def test_benchmark_pipeline_runs_and_exports(tmp_path):
    summary = run_all_benchmarks(
        output_dir=str(tmp_path),
        config={
            "population_size": 10,
            "max_generations": 15,
            "repetitions": 1,
            "total_runs": 27,
            "timeout": 1.0,
        },
    )
    assert summary["total_runs_executed"] == 27
    assert summary["overall_by_algorithm"]["Backtracking"]["verified_solved"] == 27
    assert os.path.exists(os.path.join(tmp_path, "benchmark_raw_243.csv"))
    assert os.path.exists(os.path.join(tmp_path, "benchmark_summary.csv"))
    assert os.path.exists(os.path.join(tmp_path, "benchmark_summary.json"))
    assert os.path.exists(os.path.join(tmp_path, "convergence_ga_vs_ma.png"))
    assert os.path.exists(os.path.join(tmp_path, "success_rate_by_size.png"))