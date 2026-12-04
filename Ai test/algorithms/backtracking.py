import time
from utils.board_utils import is_valid_move, is_initial_board_valid, clone_board, count_conflicts


class BacktrackingSolver:
    def __init__(self, timeout: float = 5.0, max_recorded_frames: int = 2000):
        self.timeout = timeout
        self.max_recorded_frames = max_recorded_frames

    def _get_candidates(self, board: list[list[int]], row: int, col: int) -> list[int]:
        size = len(board)
        return [num for num in range(1, size + 1) if is_valid_move(board, row, col, num)]

    def _find_mrv_cell(self, board: list[list[int]]):
        size = len(board)
        best_cell = None
        best_candidates = None

        for r in range(size):
            for c in range(size):
                if board[r][c] == 0:
                    candidates = self._get_candidates(board, r, c)
                    if best_candidates is None or len(candidates) < len(best_candidates):
                        best_cell = (r, c)
                        best_candidates = candidates
                        if len(best_candidates) <= 1:
                            return best_cell, best_candidates
        return best_cell, best_candidates

    def solve(self, initial_board: list[list[int]]):
        start_time = time.perf_counter()
        board = clone_board(initial_board)
        board_history = [
            {
                "frame": 0,
                "board": clone_board(board),
                "highlight": None,
                "label": "Initial Puzzle State",
            }
        ]

        metrics = {
            "algorithm": "Backtracking",
            "solved": False,
            "time": 0.0,
            "iterations": 0,
            "conflicts": count_conflicts(board),
            "status": "Unsolvable",
            "history": [],
        }

        if not is_initial_board_valid(board):
            metrics["time"] = time.perf_counter() - start_time
            metrics["status"] = "No Solution (Invalid Initial Clues)"
            return board, board_history, metrics

        timed_out = [False]

        def record_frame(r: int, c: int, val: int, action: str):
            if len(board_history) < self.max_recorded_frames:
                board_history.append(
                    {
                        "frame": len(board_history),
                        "board": clone_board(board),
                        "highlight": (r, c, action),
                        "label": f"Step {metrics['iterations']}: ({r+1},{c+1}) = {val} [{action}]",
                    }
                )

        def backtrack() -> bool:
            if time.perf_counter() - start_time >= self.timeout:
                timed_out[0] = True
                return False

            cell, candidates = self._find_mrv_cell(board)
            if cell is None:
                return True

            if not candidates:
                return False

            r, c = cell
            for num in candidates:
                metrics["iterations"] += 1
                board[r][c] = num
                record_frame(r, c, num, "try")

                if backtrack():
                    return True

                if timed_out[0]:
                    return False

                board[r][c] = 0
                record_frame(r, c, 0, "backtrack")

            return False

        solved = backtrack()
        elapsed = time.perf_counter() - start_time

        # Ensure final state is always the last frame
        if board_history[-1]["board"] != board:
            board_history.append(
                {
                    "frame": len(board_history),
                    "board": clone_board(board),
                    "highlight": None,
                    "label": "Final Solved State" if solved else "Search Terminated",
                }
            )

        metrics["solved"] = solved
        metrics["time"] = elapsed
        metrics["conflicts"] = count_conflicts(board) if solved else count_conflicts(initial_board)

        if solved:
            metrics["status"] = "Solved"
        elif timed_out[0]:
            metrics["status"] = f"No Solution (Timeout {self.timeout}s)"
        else:
            metrics["status"] = "No Solution (Exhausted Search Space)"

        return board, board_history, metrics