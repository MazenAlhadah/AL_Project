import pytest
from utils.board_utils import (
    get_box_dimensions,
    is_valid_move,
    is_initial_board_valid,
    count_conflicts,
    clues_preserved,
    is_solution_valid,
)


def test_box_dimensions():
    assert get_box_dimensions(4) == (2, 2)
    assert get_box_dimensions(6) == (2, 3)
    assert get_box_dimensions(9) == (3, 3)
    with pytest.raises(ValueError):
        get_box_dimensions(5)


def test_4x4_validation_and_conflicts():
    puzzle = [
        [1, 0, 0, 4],
        [0, 0, 1, 0],
        [0, 1, 0, 0],
        [4, 0, 0, 2],
    ]
    solved = [
        [1, 2, 3, 4],
        [3, 4, 1, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1],
    ]
    assert is_initial_board_valid(puzzle) is True
    assert count_conflicts(solved) == 0
    assert is_solution_valid(puzzle, solved) is True
    assert is_valid_move(puzzle, 0, 1, 1) is False  # row conflict
    assert is_valid_move(puzzle, 1, 0, 1) is False  # col conflict
    assert is_valid_move(puzzle, 1, 1, 1) is False  # 2x2 box conflict
    assert is_valid_move(puzzle, 0, 1, 2) is True


def test_invalid_boards_rejected():
    dup_row = [
        [1, 1, 0, 4],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    out_of_range = [
        [9, 0, 0, 4],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    assert is_initial_board_valid(dup_row) is False
    assert is_initial_board_valid(out_of_range) is False
    assert clues_preserved(dup_row, [[2, 1, 3, 4], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]) is False