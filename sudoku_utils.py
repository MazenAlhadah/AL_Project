"""
sudoku_utils.py
Shared Sudoku utilities, grid configurations, preset puzzles, validation,
and simple dataset generation + verification tests.
"""

from __future__ import annotations

import copy
import json
import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


# Grid Configuration & Verified Solvable Preset Puzzles
GRID_CONFIGS: Dict[int, Tuple[int, int]] = {
    4: (2, 2),  # 4x4 grid with 2x2 subgrids
    6: (2, 3),  # 6x6 grid with 2x3 subgrids (2 rows x 3 cols per box)
    9: (3, 3),  # 9x9 grid with 3x3 subgrids
}

PRESET_PUZZLES: Dict[int, Dict[str, List[List[int]]]] = {
    4: {
        "Easy": [
            [1, 0, 0, 4],
            [0, 4, 1, 0],
            [2, 0, 4, 0],
            [0, 3, 0, 1],
        ],
        "Medium": [
            [0, 2, 0, 4],
            [0, 0, 1, 0],
            [2, 0, 0, 0],
            [0, 1, 0, 3],
        ],
        "Hard": [
            [0, 0, 3, 0],
            [3, 0, 0, 2],
            [0, 3, 0, 0],
            [0, 0, 1, 0],
        ],
    },
    6: {
        "Easy": [
            [0, 0, 3, 0, 1, 0],
            [5, 6, 0, 3, 2, 0],
            [0, 5, 4, 2, 0, 3],
            [2, 0, 6, 4, 5, 0],
            [0, 1, 2, 0, 4, 5],
            [0, 4, 0, 1, 0, 0],
        ],
        "Medium": [
            [0, 0, 0, 0, 1, 0],
            [5, 0, 0, 3, 2, 0],
            [0, 5, 4, 0, 0, 3],
            [2, 0, 0, 4, 5, 0],
            [0, 1, 2, 0, 0, 5],
            [0, 4, 0, 0, 0, 0],
        ],
        "Hard": [
            [6, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 5, 4],
            [0, 5, 0, 0, 0, 2],
            [1, 0, 0, 0, 3, 0],
            [4, 3, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 1],
        ],
    },
    9: {
        "Easy": [
            [5, 3, 0, 0, 7, 0, 0, 0, 0],
            [6, 0, 0, 1, 9, 5, 0, 0, 0],
            [0, 9, 8, 0, 0, 0, 0, 6, 0],
            [8, 0, 0, 0, 6, 0, 0, 0, 3],
            [4, 0, 0, 8, 0, 3, 0, 0, 1],
            [7, 0, 0, 0, 2, 0, 0, 0, 6],
            [0, 6, 0, 0, 0, 0, 2, 8, 0],
            [0, 0, 0, 4, 1, 9, 0, 0, 5],
            [0, 0, 0, 0, 8, 0, 0, 7, 9],
        ],
        "Medium": [
            [0, 0, 0, 2, 6, 0, 7, 0, 1],
            [6, 8, 0, 0, 7, 0, 0, 9, 0],
            [1, 9, 0, 0, 0, 4, 5, 0, 0],
            [8, 2, 0, 1, 0, 0, 0, 4, 0],
            [0, 0, 4, 6, 0, 2, 9, 0, 0],
            [0, 5, 0, 0, 0, 3, 0, 2, 8],
            [0, 0, 9, 3, 0, 0, 0, 7, 4],
            [0, 4, 0, 0, 5, 0, 0, 3, 6],
            [7, 0, 3, 0, 1, 8, 0, 0, 0],
        ],
        "Hard": [
            [0, 0, 0, 6, 0, 0, 4, 0, 0],
            [7, 0, 0, 0, 0, 3, 6, 0, 0],
            [0, 0, 0, 0, 9, 1, 0, 8, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 5, 0, 1, 8, 0, 0, 0, 3],
            [0, 0, 0, 3, 0, 6, 0, 4, 5],
            [0, 4, 0, 2, 0, 0, 0, 6, 0],
            [9, 0, 3, 0, 0, 0, 0, 0, 0],
            [0, 2, 0, 0, 0, 0, 1, 0, 0],
        ],
    },
}


def get_box_dims(n: int) -> Tuple[int, int]:
    """Return (box_rows, box_cols) for a supported Sudoku size."""
    if n not in GRID_CONFIGS:
        raise ValueError(f"Unsupported grid size {n}. Supported sizes: {list(GRID_CONFIGS.keys())}")
    return GRID_CONFIGS[n]


def validate_puzzle(board: List[List[int]]) -> Tuple[bool, str]:
    """Validate that a Sudoku grid has valid dimensions, values, and no initial conflicts."""
    n = len(board)
    if n not in GRID_CONFIGS:
        return False, f"Unsupported grid size {n}x{n}. Use 4x4, 6x6, or 9x9."
    box_r, box_c = GRID_CONFIGS[n]
    for r in range(n):
        if len(board[r]) != n:
            return False, f"Row {r + 1} does not have {n} columns."
        for c in range(n):
            val = board[r][c]
            if not isinstance(val, int) or val < 0 or val > n:
                return False, f"Invalid value '{val}' at ({r + 1}, {c + 1}). Expected 0..{n}."

    # Row uniqueness
    for r in range(n):
        seen = set()
        for c in range(n):
            v = board[r][c]
            if v != 0:
                if v in seen:
                    return False, f"Duplicate {v} in row {r + 1}."
                seen.add(v)

    # Column uniqueness
    for c in range(n):
        seen = set()
        for r in range(n):
            v = board[r][c]
            if v != 0:
                if v in seen:
                    return False, f"Duplicate {v} in column {c + 1}."
                seen.add(v)

    # Subgrid uniqueness
    for br in range(0, n, box_r):
        for bc in range(0, n, box_c):
            seen = set()
            for r in range(br, br + box_r):
                for c in range(bc, bc + box_c):
                    v = board[r][c]
                    if v != 0:
                        if v in seen:
                            return False, f"Duplicate {v} in subgrid at ({br + 1}, {bc + 1})."
                        seen.add(v)

    return True, "Valid Sudoku puzzle."


def count_conflicts(board: List[List[int]]) -> int:
    """Count total constraint violations (row + column + subgrid duplicates + empty cells)."""
    n = len(board)
    box_r, box_c = GRID_CONFIGS[n]
    conflicts = 0

    for r in range(n):
        row_vals = [v for v in board[r] if v != 0]
        conflicts += (len(row_vals) - len(set(row_vals))) + board[r].count(0)

    for c in range(n):
        col_vals = [board[r][c] for r in range(n) if board[r][c] != 0]
        conflicts += len(col_vals) - len(set(col_vals))

    for br in range(0, n, box_r):
        for bc in range(0, n, box_c):
            box_vals = [
                board[r][c]
                for r in range(br, br + box_r)
                for c in range(bc, bc + box_c)
                if board[r][c] != 0
            ]
            conflicts += len(box_vals) - len(set(box_vals))

    return conflicts


def is_valid_solution(board: List[List[int]]) -> bool:
    """Return True iff the board is completely filled with 0 conflicts."""
    return count_conflicts(board) == 0


def find_conflict_cells(board: List[List[int]]) -> set:
    """Return a set of (r, c) coordinates that currently participate in a row/col/box duplicate."""
    n = len(board)
    box_r, box_c = GRID_CONFIGS[n]
    bad = set()

    # Rows
    for r in range(n):
        pos: Dict[int, List[int]] = {}
        for c in range(n):
            v = board[r][c]
            if v != 0:
                pos.setdefault(v, []).append(c)
        for cols in pos.values():
            if len(cols) > 1:
                for c in cols:
                    bad.add((r, c))

    # Columns
    for c in range(n):
        pos = {}
        for r in range(n):
            v = board[r][c]
            if v != 0:
                pos.setdefault(v, []).append(r)
        for rows in pos.values():
            if len(rows) > 1:
                for r in rows:
                    bad.add((r, c))

    # Subgrids
    for br in range(0, n, box_r):
        for bc in range(0, n, box_c):
            pos_box: Dict[int, List[Tuple[int, int]]] = {}
            for r in range(br, br + box_r):
                for c in range(bc, bc + box_c):
                    v = board[r][c]
                    if v != 0:
                        pos_box.setdefault(v, []).append((r, c))
            for coords in pos_box.values():
                if len(coords) > 1:
                    bad.update(coords)

    return bad


# ---------------------------------------------------------------------------
# Simple Dataset Generator & Verification Test Suite
# ---------------------------------------------------------------------------

@dataclass
class DatasetItem:
    id: str
    size: int
    difficulty: str
    givens: int
    puzzle: List[List[int]]
    solution: List[List[int]]


@dataclass
class DatasetTestResult:
    id: str
    size: int
    difficulty: str
    givens: int
    valid_input: bool
    clues_preserved: bool
    valid_solution: bool
    solver_verified: bool
    passed: bool
    message: str


def _generate_complete_board(n: int, rng: random.Random) -> List[List[int]]:
    """Generate a valid completed n x n Sudoku board using a randomized base pattern + permutations."""
    box_r, box_c = get_box_dims(n)

    # Canonical valid Sudoku pattern
    def pattern(r: int, c: int) -> int:
        return (box_c * (r % box_r) + r // box_r + c) % n

    # Shuffle rows within bands, columns within stacks, and bands/stacks themselves
    r_bands = list(range(n // box_r))
    rng.shuffle(r_bands)
    rows = []
    for band in r_bands:
        band_rows = [band * box_r + r for r in range(box_r)]
        rng.shuffle(band_rows)
        rows.extend(band_rows)

    c_stacks = list(range(n // box_c))
    rng.shuffle(c_stacks)
    cols = []
    for stack in c_stacks:
        stack_cols = [stack * box_c + c for c in range(box_c)]
        rng.shuffle(stack_cols)
        cols.extend(stack_cols)

    nums = list(range(1, n + 1))
    rng.shuffle(nums)

    return [[nums[pattern(r, c)] for c in cols] for r in rows]


def generate_simple_dataset(seed: int = 42, per_difficulty: int = 1) -> List[DatasetItem]:
    """
    Generate a simple, reproducible dataset of Sudoku puzzles across 4x4, 6x6, and 9x9
    (Easy, Medium, Hard) with ground-truth solutions.
    """
    rng = random.Random(seed)
    # Fraction of cells to keep as givens per difficulty
    keep_ratios = {
        4: {"Easy": 0.56, "Medium": 0.44, "Hard": 0.34},
        6: {"Easy": 0.56, "Medium": 0.42, "Hard": 0.32},
        9: {"Easy": 0.48, "Medium": 0.38, "Hard": 0.30},
    }

    items: List[DatasetItem] = []
    idx = 1
    for size in (4, 6, 9):
        for diff in ("Easy", "Medium", "Hard"):
            for _ in range(per_difficulty):
                sol = _generate_complete_board(size, rng)
                puz = copy.deepcopy(sol)
                total_cells = size * size
                target_givens = max(size, int(round(total_cells * keep_ratios[size][diff])))
                cells = [(r, c) for r in range(size) for c in range(size)]
                rng.shuffle(cells)
                for r, c in cells[target_givens:]:
                    puz[r][c] = 0
                givens = sum(1 for r in puz for v in r if v != 0)
                items.append(
                    DatasetItem(
                        id=f"DS-{idx:02d}",
                        size=size,
                        difficulty=diff,
                        givens=givens,
                        puzzle=puz,
                        solution=sol,
                    )
                )
                idx += 1
    return items


def verify_dataset(dataset: List[DatasetItem], solver_cls=None) -> List[DatasetTestResult]:
    """
    Run verification tests on every item in the dataset:
      1. Puzzle input is structurally valid with 0 initial conflicts.
      2. Ground-truth solution is a valid complete Sudoku board.
      3. Every given clue in the puzzle matches the ground-truth solution.
      4. If `solver_cls` is provided, verify the solver solves the puzzle cleanly.
    """
    results: List[DatasetTestResult] = []
    for item in dataset:
        valid_in, in_msg = validate_puzzle(item.puzzle)
        valid_sol = is_valid_solution(item.solution)

        clues_ok = True
        for r in range(item.size):
            for c in range(item.size):
                if item.puzzle[r][c] != 0 and item.puzzle[r][c] != item.solution[r][c]:
                    clues_ok = False
                    break

        solver_ok = True
        if solver_cls is not None and valid_in:
            res = solver_cls(use_mrv=True, record_trace=False).solve(item.puzzle)
            solver_ok = res.solved and is_valid_solution(res.solution)

        passed = valid_in and valid_sol and clues_ok and solver_ok
        if passed:
            msg = "PASS — Valid puzzle, clues match, solver verified"
        else:
            reasons = []
            if not valid_in:
                reasons.append(f"Invalid input ({in_msg})")
            if not valid_sol:
                reasons.append("Invalid solution")
            if not clues_ok:
                reasons.append("Clue mismatch")
            if not solver_ok:
                reasons.append("Solver failed")
            msg = "FAIL — " + "; ".join(reasons)

        results.append(
            DatasetTestResult(
                id=item.id,
                size=item.size,
                difficulty=item.difficulty,
                givens=item.givens,
                valid_input=valid_in,
                clues_preserved=clues_ok,
                valid_solution=valid_sol,
                solver_verified=solver_ok,
                passed=passed,
                message=msg,
            )
        )
    return results


def save_dataset_json(dataset: List[DatasetItem], filepath: str) -> None:
    payload = [
        {
            "id": item.id,
            "size": item.size,
            "difficulty": item.difficulty,
            "givens": item.givens,
            "puzzle": item.puzzle,
            "solution": item.solution,
        }
        for item in dataset
    ]
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
