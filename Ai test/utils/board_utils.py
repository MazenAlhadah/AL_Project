import copy


def get_box_dimensions(size: int) -> tuple[int, int]:
    """Returns (box_rows, box_cols) for supported Sudoku grid sizes."""
    if size == 4:
        return 2, 2
    elif size == 6:
        return 2, 3
    elif size == 9:
        return 3, 3
    raise ValueError(f"Unsupported board size: {size}. Expected 4, 6, or 9.")


def is_valid_move(board: list[list[int]], row: int, col: int, num: int) -> bool:
    """Checks if placing `num` at (row, col) violates row, column, or box constraints."""
    size = len(board)
    if num < 1 or num > size:
        return False
    box_r, box_c = get_box_dimensions(size)

    for i in range(size):
        if board[row][i] == num and i != col:
            return False
        if board[i][col] == num and i != row:
            return False

    start_r = (row // box_r) * box_r
    start_c = (col // box_c) * box_c
    for r in range(start_r, start_r + box_r):
        for c in range(start_c, start_c + box_c):
            if board[r][c] == num and (r != row or c != col):
                return False

    return True


def is_initial_board_valid(board: list[list[int]]) -> bool:
    """Validates board shape, value range, and absence of initial rule violations."""
    if not board or len(board) not in (4, 6, 9):
        return False
    size = len(board)
    for row in board:
        if len(row) != size:
            return False

    for r in range(size):
        for c in range(size):
            val = board[r][c]
            if not isinstance(val, int) or val < 0 or val > size:
                return False
            if val != 0 and not is_valid_move(board, r, c, val):
                return False
    return True


def count_conflicts(board: list[list[int]]) -> int:
    """Counts missing/duplicate numbers across rows, columns, and subgrids. 0 means solved."""
    size = len(board)
    box_r, box_c = get_box_dimensions(size)
    conflicts = 0

    for r in range(size):
        seen = set()
        for c in range(size):
            val = board[r][c]
            if val < 1 or val > size or val in seen:
                conflicts += 1
            else:
                seen.add(val)

    for c in range(size):
        seen = set()
        for r in range(size):
            val = board[r][c]
            if val < 1 or val > size or val in seen:
                conflicts += 1
            else:
                seen.add(val)

    for start_r in range(0, size, box_r):
        for start_c in range(0, size, box_c):
            seen = set()
            for r in range(start_r, start_r + box_r):
                for c in range(start_c, start_c + box_c):
                    val = board[r][c]
                    if val < 1 or val > size or val in seen:
                        conflicts += 1
                    else:
                        seen.add(val)

    return conflicts


def clues_preserved(initial_board: list[list[int]], candidate_board: list[list[int]]) -> bool:
    """Ensures every non-zero initial clue remains unchanged in the candidate solution."""
    if len(initial_board) != len(candidate_board):
        return False
    size = len(initial_board)
    for r in range(size):
        if len(initial_board[r]) != size or len(candidate_board[r]) != size:
            return False
        for c in range(size):
            if initial_board[r][c] != 0 and candidate_board[r][c] != initial_board[r][c]:
                return False
    return True


def is_solution_valid(initial_board: list[list[int]], candidate_board: list[list[int]]) -> bool:
    """Independently verifies that a candidate board is a complete, legal solution matching clues."""
    if not is_initial_board_valid(initial_board):
        return False
    if not clues_preserved(initial_board, candidate_board):
        return False
    return count_conflicts(candidate_board) == 0


def clone_board(board: list[list[int]]) -> list[list[int]]:
    return copy.deepcopy(board)