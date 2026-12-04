"""
backtracking_solver.py
Systematic Constraint-Satisfaction Backtracking Solver (DFS + optional MRV heuristic)
for 4x4, 6x6, and 9x9 Sudoku puzzles.
"""

from __future__ import annotations

import copy
import time
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import os
import sys

_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from sudoku_utils import get_box_dims


@dataclass
class BacktrackingResult:
    solved: bool
    solution: List[List[int]]
    iterations: int
    backtracks: int
    elapsed_ms: float
    trace: List[Tuple[str, int, int, int]] = field(default_factory=list)


class BacktrackingSudokuSolver:
    """
    Systematic Constraint-Satisfaction Backtracking Solver.
    Follows the is_safe() + recursive DFS backtracking structure,
    with an optional Minimum Remaining Values (MRV) heuristic.
    """

    def __init__(self, use_mrv: bool = False, record_trace: bool = True, max_trace_steps: int = 8000):
        self.use_mrv = use_mrv
        self.record_trace = record_trace
        self.max_trace_steps = max_trace_steps

    @staticmethod
    def is_safe(board: List[List[int]], row: int, col: int, num: int, box_r: int, box_c: int) -> bool:
        """Check whether placing `num` at (row, col) satisfies row, column, and subgrid constraints."""
        n = len(board)
        for j in range(n):
            if board[row][j] == num:
                return False
        for i in range(n):
            if board[i][col] == num:
                return False
        start_r = (row // box_r) * box_r
        start_c = (col // box_c) * box_c
        for i in range(start_r, start_r + box_r):
            for j in range(start_c, start_c + box_c):
                if board[i][j] == num:
                    return False
        return True

    def _find_next_empty(self, board: List[List[int]], box_r: int, box_c: int) -> Optional[Tuple[int, int, List[int]]]:
        n = len(board)
        if not self.use_mrv:
            for r in range(n):
                for c in range(n):
                    if board[r][c] == 0:
                        candidates = [
                            num for num in range(1, n + 1)
                            if self.is_safe(board, r, c, num, box_r, box_c)
                        ]
                        return r, c, candidates
            return None

        best_cell = None
        best_candidates = None
        for r in range(n):
            for c in range(n):
                if board[r][c] == 0:
                    candidates = [
                        num for num in range(1, n + 1)
                        if self.is_safe(board, r, c, num, box_r, box_c)
                    ]
                    if best_candidates is None or len(candidates) < len(best_candidates):
                        best_cell = (r, c)
                        best_candidates = candidates
                        if len(best_candidates) <= 1:
                            return r, c, best_candidates
        if best_cell is None:
            return None
        return best_cell[0], best_cell[1], best_candidates

    def solve(self, puzzle: List[List[int]]) -> BacktrackingResult:
        """Solve the given Sudoku puzzle using DFS Backtracking."""
        board = copy.deepcopy(puzzle)
        n = len(board)
        box_r, box_c = get_box_dims(n)

        iterations = 0
        backtracks = 0
        trace: List[Tuple[str, int, int, int]] = []

        t0 = time.perf_counter()

        def backtrack() -> bool:
            nonlocal iterations, backtracks
            nxt = self._find_next_empty(board, box_r, box_c)
            if nxt is None:
                return True

            r, c, candidates = nxt
            for num in candidates:
                iterations += 1
                board[r][c] = num
                if self.record_trace and len(trace) < self.max_trace_steps:
                    trace.append(("place", r, c, num))

                if backtrack():
                    return True

                board[r][c] = 0
                backtracks += 1
                if self.record_trace and len(trace) < self.max_trace_steps:
                    trace.append(("backtrack", r, c, 0))

            return False

        solved = backtrack()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return BacktrackingResult(
            solved=solved,
            solution=board,
            iterations=iterations,
            backtracks=backtracks,
            elapsed_ms=elapsed_ms,
            trace=trace,
        )
