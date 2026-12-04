from utils.board_utils import is_solution_valid, clues_preserved
from utils.puzzle_generator import generate_unique_puzzle
from algorithms.backtracking import BacktrackingSolver
from algorithms.genetic import GeneticSolver
from algorithms.memetic import MemeticSolver


def test_backtracking_solves_all_sizes():
    for size in (4, 6, 9):
        puzzle, expected = generate_unique_puzzle(size, "Easy", seed=100 + size)
        sol, frames, metrics = BacktrackingSolver(timeout=3.0).solve(puzzle)
        assert metrics["solved"] is True
        assert is_solution_valid(puzzle, sol) is True
        assert sol == expected
        assert len(frames) >= 2
        assert frames[-1]["board"] == sol


def test_backtracking_unsolvable_and_invalid():
    unsolvable_4x4 = [
        [1, 2, 3, 0],
        [0, 0, 0, 4],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    _, _, metrics = BacktrackingSolver(timeout=2.0).solve(unsolvable_4x4)
    assert metrics["solved"] is False
    assert "No Solution" in metrics["status"]


def test_ga_and_ma_invariants_and_reproducibility():
    puzzle, _ = generate_unique_puzzle(4, "Easy", seed=42)

    ga1 = GeneticSolver(population_size=40, max_generations=150, seed=999, timeout=3.0)
    ga2 = GeneticSolver(population_size=40, max_generations=150, seed=999, timeout=3.0)
    b1, f1, m1 = ga1.solve(puzzle)
    b2, _, m2 = ga2.solve(puzzle)

    assert b1 == b2
    assert m1["history"] == m2["history"]
    assert clues_preserved(puzzle, b1) is True
    assert len(f1) == len(m1["history"])
    if m1["solved"]:
        assert is_solution_valid(puzzle, b1) is True

    ma = MemeticSolver(population_size=40, max_generations=150, local_search_rate=0.5, local_search_steps=5, seed=999, timeout=3.0)
    b_ma, f_ma, m_ma = ma.solve(puzzle)
    assert clues_preserved(puzzle, b_ma) is True
    assert len(f_ma) == len(m_ma["history"])
    if m_ma["solved"]:
        assert is_solution_valid(puzzle, b_ma) is True