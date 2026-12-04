import json
import os
from datasets import load_dataset, Features, Value

print("Loading Sudoku dataset...")

# إجبار المكتبة على قراءة الأعمدة كنصوص لمنع خطأ OverflowError
features = Features({
    "puzzle": Value("string"),
    "solution": Value("string")
})

dataset = load_dataset(
    "certen/Sudoku-1M-Puzzles",
    split="train",
    features=features,
    streaming=True  # لجلب أول 5000 صف فوراً دون معالجة المليون صف بالكامل
)

sample = dataset.take(5000)

puzzles = []
seen = set()

for i, row in enumerate(sample):
    puzzle = str(row["puzzle"]).strip()
    solution = str(row["solution"]).strip()

    if len(puzzle) != 81 or len(solution) != 81:
        continue

    if not puzzle.isdigit() or not solution.isdigit():
        continue

    if puzzle in seen:
        continue

    seen.add(puzzle)

    grid = [
        [int(puzzle[r * 9 + c]) for c in range(9)]
        for r in range(9)
    ]

    solved_grid = [
        [int(solution[r * 9 + c]) for c in range(9)]
        for r in range(9)
    ]

    clues = sum(1 for ch in puzzle if ch != "0")

    puzzles.append({
        "id": f"HF_{i + 1:06d}",
        "name": f"9x9 - Imported #{i + 1}",
        "size": 9,
        "difficulty": "Unclassified",
        "clues_count": clues,
        "grid": grid,
        "solution": solved_grid,
        "source": "Sudoku-1M-Puzzles"
    })

# حفظ الملف داخل مجلد data الموجود بجانب السكربت بغض النظر عن مكان التشغيل
base_dir = os.path.dirname(os.path.abspath(__file__))
output_path = os.path.join(base_dir, "puzzle_library.json")

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(
        {"puzzles": puzzles},
        f,
        indent=2
    )

print(f"Imported {len(puzzles)} puzzles")
print(f"Saved to: {output_path}")