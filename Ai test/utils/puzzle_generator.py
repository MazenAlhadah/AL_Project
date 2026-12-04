import json
import os
import random
from utils.board_utils import get_box_dimensions, is_valid_move, clone_board


CLUES_BY_DIFFICULTY = {
    4: {"Easy": 10, "Medium": 8, "Hard": 6},
    6: {"Easy": 22, "Medium": 17, "Hard": 13},
    9: {"Easy": 45, "Medium": 36, "Hard": 28},
}


def generate_complete_board(size: int, rng: random.Random) -> list[list[int]]:
    """Generates a valid solved Sudoku board using band/stack/symbol permutations."""
    box_r, box_c = get_box_dimensions(size)

    def pattern(r: int, c: int) -> int:
        return (box_c * (r % box_r) + r // box_r + c) % size

    def shuffle_groups(base: int) -> list[int]:
        groups = list(range(base))
        rng.shuffle(groups)
        return groups

    rows = [g * box_r + r for g in shuffle_groups(size // box_r) for r in shuffle_groups(box_r)]
    cols = [g * box_c + c for g in shuffle_groups(size // box_c) for c in shuffle_groups(box_c)]
    nums = list(range(1, size + 1))
    rng.shuffle(nums)

    return [[nums[pattern(r, c)] for c in cols] for r in rows]


def count_solutions(board: list[list[int]], limit: int = 2) -> int:
    """Counts valid solutions up to `limit` using MRV Backtracking to verify uniqueness."""
    size = len(board)
    work = clone_board(board)

    def find_mrv():
        best_cell = None
        best_cands = None
        for r in range(size):
            for c in range(size):
                if work[r][c] == 0:
                    cands = [n for n in range(1, size + 1) if is_valid_move(work, r, c, n)]
                    if best_cands is None or len(cands) < len(best_cands):
                        best_cell = (r, c)
                        best_cands = cands
                        if len(best_cands) <= 1:
                            return best_cell, best_cands
        return best_cell, best_cands

    def backtrack(found: int) -> int:
        if found >= limit:
            return found
        cell, cands = find_mrv()
        if cell is None:
            return found + 1
        if not cands:
            return found
        r, c = cell
        for n in cands:
            work[r][c] = n
            found = backtrack(found)
            work[r][c] = 0
            if found >= limit:
                break
        return found

    return backtrack(0)


def generate_unique_puzzle(size: int, difficulty: str, seed: int | None = None) -> tuple[list[list[int]], list[list[int]]]:
    """Generates a (puzzle, solution) pair with a verified unique solution."""
    if size not in CLUES_BY_DIFFICULTY:
        raise ValueError(f"Unsupported size: {size}")
    if difficulty not in CLUES_BY_DIFFICULTY[size]:
        raise ValueError(f"Unsupported difficulty: {difficulty}")

    rng = random.Random(seed)
    target_clues = CLUES_BY_DIFFICULTY[size][difficulty]

    for _attempt in range(15):
        solution = generate_complete_board(size, rng)
        puzzle = clone_board(solution)
        coords = [(r, c) for r in range(size) for c in range(size)]
        rng.shuffle(coords)

        current_clues = size * size
        for r, c in coords:
            if current_clues <= target_clues:
                break
            backup = puzzle[r][c]
            puzzle[r][c] = 0
            if count_solutions(puzzle, limit=2) != 1:
                puzzle[r][c] = backup
            else:
                current_clues -= 1

        if current_clues <= target_clues + 2:
            return puzzle, solution

    return puzzle, solution


def generate_full_dataset(seed_base: int = 20261203) -> dict:
    """
    Generates the standardized 27-puzzle benchmark dataset:
    3 sizes (4x4, 6x6, 9x9) x 3 difficulties (Easy, Medium, Hard) x 3 puzzles = 27 puzzles,
    plus 3 unsolvable test cases for timeout/failure testing.
    """
    puzzles = []
    idx = 0
    for size in (4, 6, 9):
        for difficulty in ("Easy", "Medium", "Hard"):
            for instance_num in range(1, 4):
                idx += 1
                puzzle_seed = seed_base + idx * 101
                grid, solution = generate_unique_puzzle(size, difficulty, seed=puzzle_seed)
                clues_count = sum(1 for r in grid for val in r if val != 0)
                puzzles.append(
                    {
                        "id": f"P{idx:02d}_{size}x{size}_{difficulty}_{instance_num}",
                        "name": f"{size}x{size} - {difficulty} #{instance_num} ({clues_count} clues)",
                        "size": size,
                        "difficulty": difficulty,
                        "clues_count": clues_count,
                        "seed": puzzle_seed,
                        "grid": grid,
                        "solution": solution,
                    }
                )

    unsolvable_tests = [
        {
            "id": "UNSOLVABLE_4x4",
            "name": "4x4 - Unsolvable (Timeout Test)",
            "size": 4,
            "difficulty": "Unsolvable",
            "grid": [
                [1, 2, 3, 0],
                [0, 0, 0, 4],
                [0, 0, 0, 0],
                [0, 0, 0, 0],
            ],
        },
        {
            "id": "UNSOLVABLE_6x6",
            "name": "6x6 - Unsolvable (Timeout Test)",
            "size": 6,
            "difficulty": "Unsolvable",
            "grid": [
                [1, 2, 3, 4, 5, 0],
                [0, 0, 0, 0, 0, 6],
                [0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0],
            ],
        },
        {
            "id": "UNSOLVABLE_9x9",
            "name": "9x9 - Unsolvable (Timeout Test)",
            "size": 9,
            "difficulty": "Unsolvable",
            "grid": [
                [5, 3, 0, 0, 7, 0, 0, 0, 0],
                [6, 0, 0, 1, 9, 5, 0, 0, 0],
                [0, 9, 8, 0, 0, 0, 0, 6, 0],
                [8, 0, 0, 0, 6, 0, 0, 0, 3],
                [4, 0, 0, 8, 0, 3, 0, 0, 1],
                [7, 0, 0, 0, 2, 0, 0, 0, 6],
                [0, 6, 0, 0, 0, 0, 2, 8, 0],
                [0, 0, 0, 4, 1, 9, 0, 0, 5],
                [0, 0, 0, 0, 8, 0, 0, 7, 1],
            ],
        },
    ]

    return {
        "metadata": {
            "total_benchmark_puzzles": len(puzzles),
            "sizes": [4, 6, 9],
            "difficulties": ["Easy", "Medium", "Hard"],
            "puzzles_per_group": 3,
            "seed_base": seed_base,
        },
        "puzzles": puzzles,
        "unsolvable_tests": unsolvable_tests,
    }


def save_dataset(filepath: str, seed_base: int = 20261203) -> dict:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    data = generate_full_dataset(seed_base=seed_base)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return data


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_path = os.path.join(base_dir, "data", "puzzles_dataset.json")
    ds = save_dataset(out_path)
    print(f"Generated {ds['metadata']['total_benchmark_puzzles']} verified unique puzzles at: {out_path}")