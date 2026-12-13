import json
import os
from utils.puzzle_generator import save_dataset


def get_default_dataset_path() -> str:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "data", "puzzles_dataset.json")


def get_imported_library_path() -> str:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "data", "puzzle_library.json")


def load_or_create_dataset(filepath: str | None = None, seed_base: int = 20261203) -> dict:
    if filepath is None:
        filepath = get_default_dataset_path()

    if not os.path.exists(filepath):
        return save_dataset(filepath, seed_base=seed_base)

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "puzzles" not in data or len(data["puzzles"]) != 27:
        return save_dataset(filepath, seed_base=seed_base)

    return data


def load_imported_library(limit: int = 500) -> list[dict]:
    """Loads imported Hugging Face puzzles from data/puzzle_library.json or root puzzle_library.json."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "data", "puzzle_library.json"),
        os.path.join(base_dir, "puzzle_library.json"),
    ]
    for path in candidates:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data.get("puzzles", [])[:limit]
    return []