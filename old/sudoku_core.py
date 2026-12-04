"""
sudoku_core.py
Backward-compatible facade re-exporting utilities and split algorithm modules:
  - sudoku_utils.py
  - Algorithms/backtracking_solver.py
  - Algorithms/cultural_solver.py
"""

from Algorithms.backtracking_solver import BacktrackingResult, BacktrackingSudokuSolver
from Algorithms.cultural_solver import BeliefSpace, CulturalResult, CulturalSudokuSolver
from sudoku_utils import (
    GRID_CONFIGS,
    PRESET_PUZZLES,
    DatasetItem,
    DatasetTestResult,
    count_conflicts,
    find_conflict_cells,
    generate_simple_dataset,
    get_box_dims,
    is_valid_solution,
    save_dataset_json,
    validate_puzzle,
    verify_dataset,
)

__all__ = [
    "GRID_CONFIGS",
    "PRESET_PUZZLES",
    "DatasetItem",
    "DatasetTestResult",
    "get_box_dims",
    "validate_puzzle",
    "count_conflicts",
    "is_valid_solution",
    "find_conflict_cells",
    "generate_simple_dataset",
    "verify_dataset",
    "save_dataset_json",
    "BacktrackingResult",
    "BacktrackingSudokuSolver",
    "BeliefSpace",
    "CulturalResult",
    "CulturalSudokuSolver",
]

if __name__ == "__main__":
    for size in (4, 6, 9):
        for diff in ("Easy", "Medium", "Hard"):
            puz = PRESET_PUZZLES[size][diff]
            ok, msg = validate_puzzle(puz)
            bt = BacktrackingSudokuSolver(use_mrv=True, record_trace=False).solve(puz)
            ca = CulturalSudokuSolver(pop_size=120, max_generations=600, seed=42, record_trace=False).solve(puz)
            print(
                f"[{size}x{size} {diff:6s}] valid={ok} | "
                f"BT: solved={bt.solved}, iters={bt.iterations:4d}, bt={bt.backtracks:4d}, {bt.elapsed_ms:6.2f}ms | "
                f"CA: solved={ca.solved}, gens={ca.generations:3d}, conf={ca.final_conflicts:2d}, {ca.elapsed_ms:6.1f}ms"
            )
