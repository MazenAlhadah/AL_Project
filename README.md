# Sudoku Puzzle Solver — Backtracking, Genetic Algorithm (GA), and Memetic Algorithm (MA)

An interactive Python desktop application and automated benchmarking framework for solving Sudoku puzzles across $4 \times 4$, $6 \times 6$, and $9 \times 9$ grids using exact constraint search and evolutionary metaheuristics.

* **Course Project:** #12 — Sudoku Puzzle Solver
* **Repository:** https://github.com/MazenAlhadah/AL_Project
* **Tech Stack:** Python 3, Tkinter (GUI), Matplotlib (Convergence & Benchmark Plots), JSON / CSV

---

## Features

* **Multiple Grid Sizes:** Supports $4 \times 4$ ($2 \times 2$ boxes), $6 \times 6$ ($2 \times 3$ boxes), and $9 \times 9$ ($3 \times 3$ boxes) Sudoku boards.
* **Flexible Puzzle Sources:**
  * 27 standardized unique-solution benchmark puzzles (`data/puzzles_dataset.json`) across Easy, Medium, and Hard difficulties.
  * 3 unsolvable test cases (`UNSOLVABLE_4x4`, `UNSOLVABLE_6x6`, `UNSOLVABLE_9x9`) for timeout and search-space exhaustion verification.
  * External $9 \times 9$ puzzle library (`data/puzzle_library.json`) imported from `certen/Sudoku-1M-Puzzles`.
  * Built-in unique-solution random puzzle generator and manual board editor.
* **Configurable AI Solvers:**
  * **Backtracking Search (MRV):** Depth-first recursive solver with Minimum Remaining Values cell ordering and configurable timeout.
  * **Genetic Algorithm (GA):** Valid row-permutation encoding with configurable selection (`tournament`, `roulette`, `rank`), crossover (`uniform_row`, `single_point_row`, `two_point_row`), mutation (`swap`, `inversion`), survivor strategy (`elitism`, `mu_plus_lambda`), and stagnation restarts.
  * **Memetic Algorithm (MA):** Hybridizes GA with bounded hill-climbing local search (`targeted` conflict-cell swaps or `random` intra-row swaps) with configurable step depth and application rate.
* **Step-by-Step Visualization & Comparison:** Records search frames for forward/backward playback, compares all three solvers side-by-side on the same board, and generates separate GA and MA convergence plots with PNG export.
* **Automated Benchmarking:** Includes scripts for the 243-run core benchmark and 270-run one-factor-at-a-time operator experiments.

---
<div style="page-break-after: always;"></div>

## Project Structure

```text
AL_Project/
├── main.py
├── algorithms/
│   ├── backtracking.py
│   ├── genetic.py
│   └── memetic.py
├── utils/
│   ├── board_utils.py
│   ├── dataset_loader.py
│   └── puzzle_generator.py
├── gui/
│   └── main_window.py
├── data/
│   ├── puzzles_dataset.json
│   ├── puzzle_library.json
│   └── import_sudoku_dataset.py
├── benchmark/
│   ├── run_benchmarks.py
│   └── run_experiments.py
├── test/
│   ├── test_algorithms.py
│   └── test_dataset_and_benchmark.py
└── results/
    ├── benchmark_summary.csv
    ├── experiments_tables.md
    └── *.png
```

---
<div style="page-break-after: always;"></div>

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/MazenAlhadah/AL_Project.git
   cd AL_Project
   ```

2. **Verify Python 3 and Tkinter:**
   Ensure Python 3.10+ is installed with `tkinter` enabled (included by default on Windows and macOS; on Linux, install `python3-tk` if needed).

3. **Install dependencies:**
   ```bash
   pip install matplotlib
   ```

4. **(Optional) To re-import puzzles from Hugging Face using `data/import_sudoku_dataset.py`:**
   ```bash
   pip install datasets
   ```

---

<div style="page-break-after: always;"></div>

## Usage

### 1. Launch the Desktop GUI
```bash
python main.py
```
From the GUI, select a grid size (`4x4`, `6x6`, `9x9`), load a preset or generate a random puzzle (or type clues manually and click **Lock Manual Board**), adjust solver parameters, and click **Solve Selected** or **Compare All 3**.

### 2. Run the 243-Run Core Benchmark
```bash
python -m benchmark.run_benchmarks
```
Evaluates Backtracking, GA, and MA across all 27 dataset puzzles (3 seeds each) and saves `results/benchmark_summary.csv`, detailed JSON/CSV logs, and comparison charts.

### 3. Run Operator & Parameter Sensitivity Experiments
```bash
python -m benchmark.run_experiments
```
Evaluates selection, crossover, mutation, mutation rate, population size, elitism, survivor selection, and MA local search parameters (270 total runs), exporting `results/experiments_tables.md` and `results/experiments_success.png`.

### 4. Run Unit Tests
```bash
python -m unittest discover -s test -v
```

---

## Benchmark Summary (243 Runs)

Evaluated across 27 unique-solution puzzles ($4 \times 4$, $6 \times 6$, $9 \times 9$; Easy, Medium, Hard) $\times$ 3 runs per puzzle (`population_size = 50`, `max_generations = 300`, `crossover_rate = 0.9`, `mutation_rate = 0.1`, `elitism = 2`, MA `local_search_steps = 5`):

| Algorithm | Runs | Solved | Success Rate (%) | Avg Time (s) | Avg Iterations | Avg Evaluations | Avg Final Conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Backtracking (MRV)** | 81 | 81 | 100.00% | 0.002114 | 54.56 | 54.56 | 0.00 |
| **Genetic Algorithm (GA)** | 81 | 52 | 64.20% | 0.214693 | 113.19 | 5,509.78 | 1.50 |
| **Memetic Algorithm (MA)** | 81 | 61 | 75.31% | 0.808144 | 63.65 | 18,370.93 | 0.64 |




<div style="page-break-after: always;"></div>

### Team Members & Roles

| # | Student Name | Student ID | Level/Dept. | Work Done in Project |
| :---: | :--- | :---: | :---: | :--- |
| 1 | ﻣﺎزن ﻣﺣﻣد عبدالموجود ﻋﺑداﻟﻣﺟﯾد | 212400713 | 3/CS | Genetic - UML - GUI - Backtracking |
| 2 | ﻣﺣﻣد ﺑﻛر ﻋﺛﻣﺎن اﻟﺳﯾد اﻟﺷﺎﻓﻌﻲ | 212401264 | 3/AI | Docs - report - GUI - Memetic |
| 3 | ﻣﺎزن ﻣﺻطﻔﻲ ﺳﻌد اﺣﻣد | 212401648 | 3/AI | Genetic - Benchmark - board Utils |
| 4 | ﻛﯾرﻟس ﻛﻣﺎل ﻟﺑﯾب ﻧﺳﯾم | 212401229 | 3/CS | board Utils - UML - test board - Backtracking |
| 5 | ﯾﺎﻣن ﺳﺎﻣر ﻣﺣﻣود اﺣﻣد رﺿوان | 212401608 | 3/CS | docs - report - Benchmark - Memetic |
| 6 | ﻣﺣﻣد ﺑﻼل ﺳﻌﯾد | 212401046 | 3/CS | loader dataset - generator dataset - test algorithms |