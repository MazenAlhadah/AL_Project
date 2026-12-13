# Sudoku Puzzle Solver Using Backtracking, Genetic Algorithm (GA), and Memetic Algorithm (MA)

---

### Project Information

| Field | Details |
| :--- | :--- |
| **Project Number & Title** | #12 Sudoku Puzzle Solver (Backtracking, Genetic Algorithm, and Memetic Algorithm) |
| **Development Platform** | Python 3, Tkinter (GUI), Matplotlib (Plots), JSON & CSV for data and logs |
| **Shared Folder Link** | https://github.com/MazenAlhadah/AL_Project |

### Team Members & Roles

| # | Student Name | Student ID | Level/Dept. | Work Done in Project |
| :---: | :--- | :---: | :---: | :--- |
| 1 | ﻣﺎزن ﻣﺣﻣد عبدالموجود ﻋﺑداﻟﻣﺟﯾد | 212400713 | 3/CS | Genetic - UML - GUI - Backtracking |
| 2 | ﻣﺣﻣد ﺑﻛر ﻋﺛﻣﺎن اﻟﺳﯾد اﻟﺷﺎﻓﻌﻲ | 212401264 | 3/AI | Docs - report - GUI - Memetic |
| 3 | ﻣﺎزن ﻣﺻطﻔﻲ ﺳﻌد اﺣﻣد | 212401648 | 3/AI | Genetic - Benchmark - board Utils |
| 4 | ﻛﯾرﻟس ﻛﻣﺎل ﻟﺑﯾب ﻧﺳﯾم | 212401229 | 3/CS | board Utils - UML - test board - Backtracking |
| 5 | ﯾﺎﻣن ﺳﺎﻣر ﻣﺣﻣود اﺣﻣد رﺿوان | 212401608 | 3/CS | docs - report - Benchmark - Memetic |
| 6 | ﻣﺣﻣد ﺑﻼل ﺳﻌﯾد | 212401046 | 3/CS | loader dataset - generator dataset - test algorithms |

---
<div style="page-break-after: always;"></div>

## 1. Introduction and Project Overview

Sudoku is a number-placement puzzle played on an $N \times N$ grid divided into smaller boxes. The goal is to fill every empty cell with a number from $1$ to $N$ so that no number is repeated in any row, column, or box. While a $4 \times 4$ board is easy to solve quickly, larger grids like $9 \times 9$ have a huge number of possible combinations, making brute-force search impractical.

In this project, we built a Python desktop application that solves Sudoku puzzles using three different AI algorithms: **Backtracking Search**, a **Genetic Algorithm (GA)**, and a **Memetic Algorithm (MA)**. Instead of only returning the final solved grid, the program lets the user pick the board size, load or generate different puzzles, adjust algorithm settings, watch how the solution progresses step by step, and compare the speed and accuracy of all three methods.

### 1.1 Main Functionalities
* **Multiple Grid Sizes:** Works on $4 \times 4$ ($2 \times 2$ boxes), $6 \times 6$ ($2 \times 3$ boxes), and $9 \times 9$ ($3 \times 3$ boxes) boards.
* **Different Ways to Load Puzzles:** Users can choose from 27 saved benchmark puzzles, test 3 unsolvable puzzles, generate a new random puzzle (Easy, Medium, or Hard), or type in their own custom board.
* **Three Solvers:** Users can run Backtracking, GA, or MA on the same puzzle and change parameters like population size, max generations, mutation rate, crossover rate, local search steps, and timeout.
* **Step-by-Step Visualization:** Saves search states during execution so the user can step forward and backward through the solving process.
* **Benchmarking & Results Export:** Includes a benchmark script that runs 243 tests automatically and saves CSV/JSON reports and comparison charts.

### 1.2 Similar Applications

| Application | How It Works | Similarities | Differences |
| :--- | :--- | :--- | :--- |
| **Hodoku** | Uses human logic rules and falls back to Backtracking | Highlights cells step by step and checks board rules automatically. | Only supports $9 \times 9$ boards and does not include GA or MA. |
| **SudokuWiki Solver (Web)** | SApplies logical strategies one step at a time on candidate digits | Custom puzzle input, forward and backward steps | Explains human strategies; no evolutionary algorithms or convergence plots |
| **Sudoku.com (Mobile)** | A game where the user solves, helped by hints and auto-check | Difficulty levels, error highlighting | Built for playing, not for comparing solving algorithms |

HoDoKu: https://hodoku.sourceforge.net
SudokuWiki: https://sudokuwiki.org/sudoku.htm
Sudoku.com: https://easybrain.com/sudoku

---
<div style="page-break-after: always;"></div>

## 2. Papers

Several research studies have explored exact search, evolutionary algorithms, and hybrid local search methods for solving Sudoku puzzles:

1. **Techniques for Solving Sudoku Puzzles (Chi & Lange, 2012):** Compares Backtracking, Simulated Annealing, and Alternating Projections across easy to difficult $9 \times 9$ puzzles. The authors show that Backtracking—especially when ordering empty cells by the fewest compatible digits (MRV)—outperforms the approximate methods in both speed and reliability on most puzzles.
2. **A Study of Sudoku Solving Algorithms: Backtracking and Heuristic (Bhattarai et al., 2025):** Evaluates standard recursive Backtracking against a heuristic-guided solver combining constraint propagation with Minimum Remaining Values (MRV) and Least Constraining Value (LCV) on 500 puzzles across five difficulty levels. The heuristic approach consistently outperformed plain Backtracking, achieving speedups from $1.27\times$ on Beginner puzzles up to $2.91\times$ on Expert puzzles (123.80 ms vs. 360.72 ms).
3. **An Empirical Analysis of Genetic Algorithm with Different Mutation and Crossover Operators for Solving Sudoku (Srivatsa et al., 2019):** Tests six combinations of crossover (one-point, two-point, uniform) and mutation (random resetting, swap) operators for solving $9 \times 9$ Sudoku with a Genetic Algorithm. The results show that uniform crossover achieved up to an 80% (8/10) success rate on tested instances, whereas swap mutation paired with one-point crossover failed (0/10) because standard GAs often get trapped in local optima.
4. **Comparative Analysis of the Performance Testing Results of the Backtracking and Genetics Algorithm in Solving Sudoku Games (Indriyono et al., 2023):** Compares Backtracking and Genetic Algorithms in terms of solving behavior and execution time, confirming that while both can solve valid Sudoku boards, Backtracking provides deterministic completion while GA performance depends heavily on population evolution and parameter settings.
5. **Harmony Search Based Memetic Algorithms for Solving Sudoku (Assad & Deep, 2018):** Combines global exploration with a Hill-Climbing local search step to form a Memetic Algorithm for Sudoku. By balancing population-level diversification with local exploitation, the memetic approach escapes local optima much more effectively than standalone metaheuristics.
6. **A Novel Evolutionary Algorithm with Column and Sub-Block Local Search for Sudoku Puzzles (Wang et al., 2024):** Proposes a Local Search Genetic Algorithm (LSGA) that initializes rows as valid permutations of $1..N$ and applies targeted column and sub-block swap local search alongside elite population learning. This design significantly accelerates convergence and improves success rates on hard $9 \times 9$ puzzles compared to standard evolutionary approaches.
<div style="page-break-after: always;"></div>

### Summary Comparison with Our Implementation

| Study | Method Studied | Key Finding | Relation to Our Project |
| :--- | :--- | :--- | :--- |
| **Chi & Lange (2012)** | Backtracking vs. Simulated Annealing & Projections | MRV-ordered Backtracking beats approximate methods on most puzzles. | Supports our result where MRV Backtracking achieved 100% success in 2.11 ms average. |
| **Bhattarai et al. (2025)** | Plain Backtracking vs. Heuristic (MRV + LCV) | Heuristic ordering reduces solving time by up to $2.91\times$ on hard boards. | Validates our use of `_find_mrv_cell()` in `BacktrackingSolver`. |
| **Srivatsa et al. (2019)** | GA Crossover & Mutation Operators | Uniform crossover outperforms single-point crossover; GAs stall in local optima. | Motivated our row-wise uniform crossover (`crossover_rate = 0.9`) and stagnation restarts. |
| **Indriyono et al. (2023)** | Backtracking vs. Genetic Algorithm | Backtracking is faster and more consistent than pure GA. | Aligns with our 243-run benchmark (100% Backtracking vs. 64.20% GA). |
| **Assad & Deep (2018)** | Memetic Algorithm (Global Search + Hill Climbing) | Adding local hill-climbing overcomes premature convergence. | Directly matches our `MemeticSolver` adding `_local_search()` on top of GA. |
| **Wang et al. (2024)** | LSGA (Row Permutations + Column/Box Local Search) | Valid row initialization + targeted local swaps speed up convergence. | Matches our valid row-permutation encoding and points to targeted column/box swaps for future work. |

<div style="page-break-after: always;"></div>

## 3. State Space Formulation, System Design, and Data

### 3.1 Formal Problem Formulation (States, Actions, Transition Model, State Space)
We formulate Sudoku under two complementary representations matching our exact search and evolutionary paradigms:

1. **Constructive Search Formulation (Used by MRV Backtracking):**
   - **Initial State ($s_0$):** The input $N \times N$ board $B_0$ where given clue cells hold fixed values in $\{1, \dots, N\}$ and empty cells hold $0$.
   - **State ($s$):** A partial board assignment where a subset of empty cells has been assigned digits from $\{1, \dots, N\}$ without violating any row, column, or box constraint.
   - **Actions ($\text{Actions}(s)$):** Select the unassigned cell $(r, c)$ with the Minimum Remaining Values (MRV) and assign a legal digit $v \in \{1, \dots, N\}$ such that $v$ does not already appear in row $r$, column $c$, or the box containing $(r, c)$.
   - **Transition Model ($\text{Result}(s, a)$):** Returns a new board state $s'$ identical to $s$ except $s'[r][c] = v$. If $\text{Actions}(s) = \emptyset$ while empty cells remain, the search backtracks to the parent state.
   - **Goal Test:** Every cell is non-zero ($s[r][c] \neq 0$) and $\text{Conflicts}(s) = 0$.
   - **State Space Size:** With $k$ empty cells, the unpruned constructive tree has at most $N^k$ leaves (up to $9^{53} \approx 3.76 \times 10^{50}$ on a 28-clue $9 \times 9$ Hard puzzle), which MRV ordering and forward legality checks prune dramatically.

2. **Combinatorial Optimization Formulation (Used by GA and MA):**
   - **State / Candidate Solution ($B$):** A complete $N \times N$ matrix where all initial clues in `fixed_mask` are preserved and every row $r \in \{0, \dots, N-1\}$ is a valid permutation of $\{1, \dots, N\}$.
   - **Actions / Operators:**
     - *Row-Wise Crossover:* Exchanges whole valid rows between two parent boards (`uniform_row`, `single_point_row`, or `two_point_row`).
     - *Intra-Row Mutation:* Applies either `swap` (exchanging two non-fixed cells in a row) or `inversion` (reversing a sub-segment of non-fixed cells in a row), strictly preserving row permutations and fixed clues.
     - *Local Search Move (MA):* Swaps two non-fixed cells within a row (`targeted` on conflicting cells or `random`) and accepts the move if $\text{Conflicts}(B') \le \text{Conflicts}(B)$.
   - **State Space Size:** Because every row $r$ with $m_r$ empty cells is constrained to valid permutations of missing digits, the effective state space size is reduced from $N^k$ down to $\prod_{r=0}^{N-1} (m_r!)$, which is bounded above by $(N!)^N$ ($\approx 1.09 \times 10^{50}$ for $9 \times 9$, $\approx 1.39 \times 10^{17}$ for $6 \times 6$, and $\approx 3.32 \times 10^5$ for $4 \times 4$).

---

<div style="page-break-after: always;"></div>

### 3.2 System Architecture and Pipeline
The codebase is modularized into five packages:
- `algorithms/`: `backtracking.py`, `genetic.py`, `memetic.py`
- `utils/`: `board_utils.py`, `puzzle_generator.py`, `dataset_loader.py`
- `gui/`: `main_window.py`
- `benchmark/`: `run_benchmarks.py`, `run_experiments.py`
- `test/`: `test_algorithms.py`, `test_dataset_and_benchmark.py`

```text
+---------------------------------------------------------------------------------------------------+
|            [1. Puzzle Source] (27-Puzzle Dataset / HF-1M Library / Generator / Manual)            |
|                                                v                                                  |
|                 [2. Board & Parameter Validation] (Grid Size 4, 6, 9 & Bounds)                    |
|                                                v                                                  |
|         [3. AI Solver Engine] (Backtracking MRV | Genetic Algorithm | Memetic Algorithm)          |
|                                                v                                                  |
| [4. Solution Verifier] (Clues Preserved & Conflicts == 0) --> [5. Output] (Board, Frames, Plots)  |
+---------------------------------------------------------------------------------------------------+
```

### 3.3 Inputs, Outputs, and Board Representation
* **Inputs:** An $N \times N$ 2D integer list (`0` for empty cells, `1..N` for fixed clues), the selected algorithm, and solver settings (timeout, population size, max generations, mutation rate, crossover rate, local search steps).
* **Outputs:** The final board, a list of recorded frames (`board_history`) for step playback, and a `metrics` dictionary containing `solved` (True/False), `time` in seconds, `iterations`, remaining `conflicts`, and `status`.
* **Rules & Constraints:** Box dimensions are set by `get_box_dimensions()`: $2 \times 2$ for size 4, $2 \times 3$ for size 6, and $3 \times 3$ for size 9. A valid solution must keep all original clues unchanged (`clues_preserved`) and have zero duplicate or missing digits across every row, column, and box (`count_conflicts(board) == 0`).

<div style="page-break-after: always;"></div>

### 3.4 Datasets

1. **Standardized Benchmark Dataset (`data/puzzles_dataset.json`)**: Generated deterministically by `utils/puzzle_generator.py` with base seed `20261203`. It contains 27 unique-solution puzzles across 3 sizes ($4 \times 4$, $6 \times 6$, $9 \times 9$) $\times$ 3 difficulties (Easy, Medium, Hard) $\times$ 3 instances each, verified via `count_solutions(grid, limit=2) == 1`, plus 3 unsolvable test cases (`UNSOLVABLE_4x4`, `UNSOLVABLE_6x6`, `UNSOLVABLE_9x9`) for timeout and exhaustion testing.
   - **Clue Counts**: $4 \times 4$ (Easy: 10, Medium: 8, Hard: 6); $6 \times 6$ (Easy: 22, Medium: 17, Hard: 13); $9 \times 9$ (Easy: 45, Medium: 36, Hard: 28).

2. **External Hugging Face Library (`data/puzzle_library.json`)**: Contains 5,000 real $9 \times 9$ puzzles imported from `certen/Sudoku-1M-Puzzles` and integrated directly into the GUI preset selector for interactive testing.

---

### 4. Implemented AI Algorithms

#### 4.1 Backtracking Search with MRV (`algorithms/backtracking.py`)
`BacktrackingSolver` performs depth-first recursive constraint search:
- **MRV Heuristic (`_find_mrv_cell`)**: Scans all empty cells $(r, c)$ and computes the legal candidate set $\{v \in \{1..N\} : \text{is\_valid\_move}(B, r, c, v)\}$. It selects the cell with the minimum number of legal candidates (short-circuiting immediately if a cell has $\le 1$ candidate).
- **Pruning & Backtracking**: If an empty cell has $0$ valid candidates, the branch fails immediately without deeper recursion. Otherwise, each candidate is placed, `iterations` is incremented, a visualization frame is recorded, and recursion continues. If a deeper branch fails, the cell is reset to `0`.
- **Termination**: Stops when all cells are filled (`Solved`), when the search tree is exhausted (`No Solution`), or when elapsed time exceeds timeout (`Timeout`).

<div style="page-break-after: always;"></div>

#### 4.2 Genetic Algorithm (`algorithms/genetic.py`)
`GeneticSolver` evolves a population of $P$ candidate boards over up to $G_{\max}$ generations:
- **Chromosome Encoding (`_create_individual`)**: Each individual is a 2D $N \times N$ integer grid. Fixed clues (`fixed_mask[r][c] == True`) are copied verbatim; missing digits $\{1..N\} \setminus \text{clues}(r)$ are shuffled randomly into the non-fixed cells of row $r$. Thus, every row starts and remains a valid permutation with zero row conflicts.
- **Objective / Fitness Function (`count_conflicts`)**: Evaluates total constraint violations across rows, columns, and boxes:
  $$f(B) = \sum_{r=0}^{N-1} (N - |\text{set}(B_{r,\cdot})|) + \sum_{c=0}^{N-1} (N - |\text{set}(B_{\cdot,c})|) + \sum_{b=0}^{N-1} (N - |\text{set}(\text{Box}_b)|)$$
  where $f(B) = 0$ indicates a valid solved Sudoku board.
- **Selection Operators**: Supports tournament ($k = 3$), roulette (fitness-proportionate using $1 / (1 + f(B))$), and rank (linear rank weighting).
- **Crossover Operators**: Operates at the row level (`crossover_rate = 0.9`) via `uniform_row`, `single_point_row`, or `two_point_row`, exchanging intact rows between parents so row permutations are never broken.
- **Mutation Operators**: Applied per row (`mutation_rate = 0.1`) via `swap` (swapping two non-fixed cells in a row) or `inversion` (reversing a slice of non-fixed cells in a row).
- **Survivor Selection & Stagnation Restart**: Supports elitism (preserving the top `elitism = 2` individuals) and `mu_plus_lambda` ($\mu + \lambda$ truncation over parents + offspring). If the best conflict score stagnates for 100 generations, the worst 50% of the population is reinitialized to restore diversity.

<div style="page-break-after: always;"></div>

#### 4.3 Memetic Algorithm (`algorithms/memetic.py`)
`MemeticSolver` extends `GeneticSolver` by coupling global evolutionary search with individual local hill-climbing (`_local_search`):
- **Local Search Mechanism**: Applied to initial individuals, restarted individuals (stagnation threshold = 80 generations), and newly generated offspring (with probability `local_search_rate`, default `1.0`) for up to `local_search_steps` (default `5`) iterations per individual:
  - **Targeted Local Search (Default)**: Identifies rows containing cells involved in column or box conflicts, selects a conflicting non-fixed cell and another non-fixed cell in the same row, swaps them, and accepts the swap if $f(B') \le f(B)$ (reverting otherwise).
  - **Random Local Search**: Picks a random row with at least two non-fixed cells, swaps two random non-fixed cells, and accepts the move if $f(B') \le f(B)$.
- **Evaluation Accounting**: Every initial evaluation, offspring evaluation, and local search trial increments `evaluations` accurately so computational effort is tracked fairly alongside wall-clock time.

---

<div style="page-break-after: always;"></div>

## 5. Experiments, Benchmark Results, and Generation Plots

### 5.1 Experiments
We evaluated `BacktrackingSolver`, `GeneticSolver` (GA), and `MemeticSolver` (MA) across all **27 standardized puzzles** ($4 \times 4$, $6 \times 6$, and $9 \times 9$; `Easy`, `Medium`, and `Hard`; 3 instances each) with **3 repetitions per puzzle** (`seed = 20261203 + run_id`), totaling **243 runs** (81 runs per algorithm). After every run, `is_solution_valid()` verified that the output had 0 conflicts and preserved all initial clues. Baseline GA and MA used `population_size = 50`, `max_generations = 300`, `crossover_rate = 0.9` (`uniform_row`), `mutation_rate = 0.1` (`swap`), `elitism = 2`, `selection_method = "tournament"`, `survivor_method = "elitism"`, and for MA `local_search_method = "targeted"`, `local_search_steps = 5`, `local_search_rate = 1.0`.

We tested all three algorithms on the 27 dataset puzzles, repeating each puzzle 3 times with different random seeds (`seed = 20261203 + run_id`). This gave **243 total runs** (81 runs per algorithm). After every run, `is_solution_valid()` verified that the output had 0 conflicts and kept all initial clues.




### 5.2 Overall Benchmark Summary (243 Runs)

| Algorithm | Runs | Solved | Success Rate (%) | Avg Time (s) | Avg Iterations | Avg Evaluations | Avg Final Conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Backtracking (MRV)** | 81 | 81 | **100.00%** | **0.002114** | 54.56 | 54.56 | **0.00** |
| **Genetic Algorithm (GA)** | 81 | 52 | 64.20% | 0.214693 | 113.19 | 5,509.78 | 1.50 |
| **Memetic Algorithm (MA)** | 81 | 61 | 75.31% | 0.808144 | 63.65 | 18,370.93 | 0.64 |



<div style="page-break-after: always;"></div>

### 5.3 Detailed Results by Grid Size and Difficulty (`benchmark_summary.csv`)
| Size | Difficulty | Algorithm | Runs | Solved | Success (%) | Avg Time (s) | Std Time (s) | Avg Iters | Avg Evals | Avg Final Conf. |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $4 \times 4$ | Easy | Backtracking | 9 | 9 | 100.00% | 0.000071 | 0.000022 | 6.00 | 6.00 | 0.00 |
| $4 \times 4$ | Easy | GA | 9 | 9 | 100.00% | 0.000743 | 0.000275 | 0.00 | 50.00 | 0.00 |
| $4 \times 4$ | Easy | MA | 9 | 9 | 100.00% | 0.002144 | 0.000730 | 0.00 | 152.67 | 0.00 |
| $4 \times 4$ | Medium | Backtracking | 9 | 9 | 100.00% | 0.000136 | 0.000067 | 8.00 | 8.00 | 0.00 |
| $4 \times 4$ | Medium | GA | 9 | 9 | 100.00% | 0.001798 | 0.001975 | 1.11 | 103.33 | 0.00 |
| $4 \times 4$ | Medium | MA | 9 | 9 | 100.00% | 0.002850 | 0.000489 | 0.00 | 235.56 | 0.00 |
| $4 \times 4$ | Hard | Backtracking | 9 | 9 | 100.00% | 0.000104 | 0.000050 | 10.00 | 10.00 | 0.00 |
| $4 \times 4$ | Hard | GA | 9 | 9 | 100.00% | 0.002193 | 0.001086 | 1.33 | 114.00 | 0.00 |
| $4 \times 4$ | Hard | MA | 9 | 9 | 100.00% | 0.004390 | 0.001420 | 0.00 | 276.89 | 0.00 |
| $6 \times 6$ | Easy | Backtracking | 9 | 9 | 100.00% | 0.000176 | 0.000023 | 14.00 | 14.00 | 0.00 |
| $6 \times 6$ | Easy | GA | 9 | 9 | 100.00% | 0.008133 | 0.007624 | 3.89 | 236.67 | 0.00 |
| $6 \times 6$ | Easy | MA | 9 | 9 | 100.00% | 0.007673 | 0.001866 | 0.11 | 317.33 | 0.00 |
| $6 \times 6$ | Medium | Backtracking | 9 | 9 | 100.00% | 0.000261 | 0.000035 | 19.00 | 19.00 | 0.00 |
| $6 \times 6$ | Medium | GA | 9 | 9 | 100.00% | 0.018958 | 0.005672 | 14.89 | 764.67 | 0.00 |
| $6 \times 6$ | Medium | MA | 9 | 9 | 100.00% | 0.014658 | 0.006902 | 1.11 | 600.78 | 0.00 |
| $6 \times 6$ | Hard | Backtracking | 9 | 9 | 100.00% | 0.000463 | 0.000148 | 23.00 | 23.00 | 0.00 |
| $6 \times 6$ | Hard | GA | 9 | 1 | 11.11% | 0.348931 | 0.146728 | 268.00 | 12,977.89 | 1.78 |
| $6 \times 6$ | Hard | MA | 9 | 8 | 88.89% | 0.213382 | 0.495079 | 36.78 | 10,940.22 | 0.22 |
| $9 \times 9$ | Easy | Backtracking | 9 | 9 | 100.00% | 0.000851 | 0.000334 | 36.00 | 36.00 | 0.00 |
| $9 \times 9$ | Easy | GA | 9 | 6 | 66.67% | 0.236349 | 0.217393 | 133.11 | 6,467.11 | 1.33 |
| $9 \times 9$ | Easy | MA | 9 | 9 | 100.00% | 0.070935 | 0.015127 | 6.22 | 2,089.44 | 0.00 |
| $9 \times 9$ | Medium | Backtracking | 9 | 9 | 100.00% | 0.002360 | 0.000799 | 45.00 | 45.00 | 0.00 |
| $9 \times 9$ | Medium | GA | 9 | 0 | 0.00% | 0.551462 | 0.050192 | 300.00 | 14,505.56 | 4.11 |
| $9 \times 9$ | Medium | MA | 9 | 3 | 33.33% | 2.506849 | 1.461330 | 215.44 | 62,647.11 | 2.44 |
| $9 \times 9$ | Hard | Backtracking | 9 | 9 | 100.00% | 0.013548 | 0.012412 | 330.00 | 330.00 | 0.00 |
| $9 \times 9$ | Hard | GA | 9 | 0 | 0.00% | 0.622579 | 0.077239 | 300.00 | 14,494.44 | 7.22 |
| $9 \times 9$ | Hard | MA | 9 | 1 | 11.11% | 3.135216 | 1.068485 | 269.33 | 78,234.11 | 3.11 |


<div style="page-break-after: always;"></div>

### 5.4 Grid-Size Summary & Generation Convergence Plots

| Grid Size | Backtracking Success | GA Success | MA Success | Generation & Convergence Behavior |
| :--- | :---: | :---: | :---: | :--- |
| $4 \times 4$ | 100.00% (27/27) | 100.00% (27/27) | 100.00% (27/27) | MA resolves conflicts immediately during initialization (0 avg gens); GA finishes in 0–1.33 gens. |
| $6 \times 6$ | 100.00% (27/27) | 70.37% (19/27) | 88.89% (24/27) | MA solves Easy/Medium in 0.11–1.11 gens and reaches 88.89% on Hard (0.22 avg conflicts vs. 1.78 for GA). |
| $9 \times 9$ | 100.00% (27/27) | 22.22% (6/27) | 37.04% (10/27) | MA solves 100% of Easy in 6.22 gens (vs. 66.67% in 133.11 gens for GA) and reaches 33.33% Medium and 11.11% Hard. |

<img src="convergence_ga.png" alt="Success Rate" width="500">
<img src="convergence_ma.png" alt="Convergence Plot" width="500">

<img src="convergence_ga_vs_ma.png" alt="Success Rate" width="500">
<img src="success_rate_by_size.png" alt="Convergence Plot" width="500">

---

<div style="page-break-after: always;"></div>

## 6. Detailed Results Analysis, Implementation, and Conclusion

### 6.1 One-Factor-at-a-Time Operator and Parameter Analysis
To evaluate each operator and parameter independently, we ran controlled experiments (27 runs per setting across `6x6 Hard`, `9x9 Easy`, and `9x9 Medium` — 3 puzzles $\times$ 3 difficulties/sizes $\times$ 3 seeds) starting from the baseline GA (`tournament`, `uniform_row` crossover `0.9`, `swap` mutation `0.1`, `population = 50`, `elitism = 2`, `max_generations = 300`) and baseline MA (`targeted` local search, `5` steps, `rate = 1.0`).

#### Operator & Parameter Experiments Success Plot 
<img src="experiments_success.png" alt="Convergence Plot">

<div style="page-break-after: always;"></div>

1. **Selection Method (`tournament` vs. `roulette` vs. `rank`):**
   - `tournament` achieved the highest success rate (**44.4%**), lowest average generations (**195.9**), and lowest final conflicts (**2.26**), outperforming `rank` (**33.3%**, 221.9 gens, 2.56 conflicts) and `roulette` (**29.6%**, 234.4 gens, 2.59 conflicts).
   - Tournament selection maintains steady selection pressure without letting a single moderately fit chromosome dominate the pool early (as fitness-proportionate `roulette` can when conflict counts are small).

2. **Crossover Method (`uniform_row` vs. `single_point_row` vs. `two_point_row`):**
   - `uniform_row` outperformed both positional row crossovers, reaching **44.4%** success (195.9 avg gens, 2.26 conflicts) versus **37.0%** for `two_point_row` (206.8 gens, 2.44 conflicts) and **29.6%** for `single_point_row` (224.5 gens, 2.67 conflicts).
   - Uniformly mixing rows across parents breaks contiguous row-block biases and preserves diverse valid row combinations across the board.

3. **Mutation Operator (`swap` vs. `inversion`):**
   - Intra-row `swap` achieved **44.4%** success (195.9 avg gens, 2.26 conflicts), doubling the **22.2%** success of `inversion` (244.1 avg gens, 3.96 conflicts).
   - Reversing a multi-cell segment (`inversion`) disturbs multiple column and subgrid alignments simultaneously, whereas a single `swap` makes a finer perturbation within a row.

4. **Mutation Rate (`0.02` vs. `0.1` vs. `0.3`):**
   - Mutation rate `0.1` achieved the best balance (**44.4%** success, 195.9 avg gens, 2.26 conflicts).
   - Too low (`0.02`) led to premature convergence and higher final conflicts (**22.2%** success, 252.5 gens, 3.78 conflicts), while too high (`0.3`) disrupted promising column/box structures (**29.6%** success, 243.1 gens, 2.59 conflicts).

5. **Population Size (`20` vs. `50` vs. `100` vs. `200`):**
   - Increasing population size from `20` to `200` substantially boosted success from **22.2%** (3.44 conflicts) to **63.0%** (1.04 conflicts) and cut average generations from **248.0** to **127.7**, at the cost of higher evaluations (25,600 vs. 4,506) and runtime (0.941 s vs. 0.163 s).
   - Size `50` (44.4% success, 0.303 s) offers a practical middle ground for interactive GUI runs, while larger populations (`200`) are advantageous when higher solve rates on $9 \times 9$ boards are prioritized.

6. **Elitism Count (`0` vs. `2` vs. `10`):**
   - `elitism = 2` and `elitism = 0` both achieved **44.4%** success (with `elitism = 0` yielding slightly lower final conflicts at 1.85 vs. 2.26).
   - Over-preserving elites (`elitism = 10`) sharply degraded performance to **18.5%** success (250.1 avg gens, 3.41 conflicts) due to loss of diversity and premature convergence around suboptimal boards.

7. **Survivor Selection (`elitism` vs. `mu_plus_lambda`):**
   - `elitism` achieved **44.4%** success (195.9 avg gens, 2.26 conflicts, 0.431 s) compared to **33.3%** for `mu_plus_lambda` (220.6 avg gens, 3.26 conflicts, 0.652 s).

<div style="page-break-after: always;"></div>


8. **MA Local Search Steps (`1` vs. `5` vs. `10` vs. `20`):**
   - Increasing `ls_steps` steadily improved MA success: **55.6%** (1 step), **70.4%** (5 steps), **85.2%** (10 steps), and **88.9%** (20 steps), reducing average generations from **151.1** down to **35.1** and final conflicts from **1.85** down to **0.22**.
   - More local hill-climbing steps resolve column and box conflicts within each generation far more effectively before the next recombination cycle.

9. **MA Local Search Type (`targeted` vs. `random`):**
   - `targeted` local search reached **70.4%** success (103.3 avg gens, 30,186 evals, 1.163 s, 0.67 conflicts) versus **59.3%** for `random` local search (131.0 avg gens, 38,182 evals, 1.273 s, 1.52 conflicts), proving that focusing swaps on conflicting cells is both more accurate and more evaluation-efficient.

10. **MA Local Search Rate (`0.25` vs. `0.5` vs. `1.0`):**
    - Applying local search with probability `0.5` achieved **77.8%** success in **76.7** average generations and **0.482 s** (13,147 evals), compared to **66.7%** at `0.25` and **70.4%** at `1.0` (0.924 s, 30,186 evals). A moderate application rate preserves population diversity while saving local search evaluations.

---

### 6.2 Implementation Highlights
- **GUI (`gui/main_window.py`):** Built with Tkinter and embedded Matplotlib canvases, supporting $4 \times 4$, $6 \times 6$, and $9 \times 9$ grids, preset dataset and `puzzle_library.json` loading, unique-puzzle generation, manual board entry/locking, full parameter and operator controls, single-solver and 3-algorithm comparison execution on background threads, step-by-step playback (`First`, `Prev`, `Play/Pause`, `Next`, `Last`, speed slider), and separate GA & MA generation plots with PNG export.
- **Verification & Unit Tests (`test/`):** Automated `unittest` suites verify MRV Backtracking, GA/MA operator validity, clue preservation, monotonic local search improvement, generation limits, unsolvable board handling, dataset uniqueness, and benchmark output generation.

---


<div style="page-break-after: always;"></div>

## 7. Papers

To position our Sudoku solver within existing research, we reviewed six studies covering exact search with heuristics, pure Genetic Algorithms (GA), and hybrid Memetic Algorithms (MA), and compared their experimental setups and results with our 243-run benchmark and operator experiments.

## 7.1 Backtracking & Heuristic Search Papers

### 1. Techniques for Solving Sudoku Puzzles (Chi & Lange, 2012)
- **Methodology & Setup:** Compares Backtracking (ordering empty cells by fewest legal digits—MRV) against Simulated Annealing ($2 \times 10^5$ iterations) and Alternating Projections on 412 $9\times 9$ puzzles (87 Easy, 130 Medium, 100 Hard, and 95 Top-95 very hard puzzles).
- **Reported Results:** Backtracking achieved 100% success across all categories with mean CPU times of 8 ms (Easy/Medium) and 9 ms (Hard), whereas Simulated Annealing dropped to 97% on Hard and 3% on Top-95, and Alternating Projections dropped to 72% on Hard and 41% on Top-95 due to local minima.
- **Comparison with Our Project:** Our `BacktrackingSolver` uses MRV ordering (`_find_mrv_cell()`) and achieved 100% success across all 81 runs, with a mean solving time of 0.85 ms on $9\times 9$ Easy, 2.36 ms on $9\times 9$ Medium, 13.55 ms on $9\times 9$ Hard, and 2.11 ms overall. Consistent with Chi & Lange's observation of local minima on harder boards, our baseline GA stalled at 4.11 average conflicts on $9\times 9$ Medium and 7.22 conflicts on $9\times 9$ Hard within 300 generations, while MA reduced final conflicts to 2.44 and 3.11 respectively.

| Aspect | Chi & Lange (2012) | Our Project |
| :--- | :--- | :--- |
| **Algorithms Tested** | Backtracking (MRV), Simulated Annealing (SA), and Alternating Projections | Backtracking (MRV), Genetic Algorithm (GA), and Memetic Algorithm (MA) |
| **Grid Sizes & Dataset** | $9\times 9$ only; 412 puzzles (87 Easy, 130 Medium, 100 Hard, 95 Top-95) | $4\times 4$, $6\times 6$, and $9\times 9$; 27 generated puzzles (243 total runs) + 3 unsolvable |
| **Backtracking Success** | 100% across all 412 puzzles | 100% across all 81 runs (all grid sizes and difficulties) |
| **Backtracking Avg Time** | 8 ms (Easy/Medium), 9 ms (Hard) in C | 0.85 ms ($9\times 9$ Easy), 2.36 ms ($9\times 9$ Medium), 13.55 ms ($9\times 9$ Hard) in Python |

---
<div style="page-break-after: always;"></div>

### 2. A Study of Sudoku Solving Algorithms: Backtracking and Heuristic (Bhattarai et al., 2025)
- **Methodology & Setup:** Compares plain recursive Backtracking (row-by-row scan) against a Heuristic solver combining constraint propagation with Minimum Remaining Values (MRV) and Least Constraining Value (LCV) on 500 $9\times 9$ puzzles (100 per level: Beginner 50 clues, Easy 40, Medium 35, Hard 27, Extreme 20).
- **Reported Results:** The MRV+LCV heuristic solver outperformed plain Backtracking at every difficulty level, achieving speedups of $1.27\times$ on Beginner (0.73 ms vs. 0.93 ms), $1.39\times$ on Easy (3.27 ms vs. 4.56 ms), $1.79\times$ on Medium (8.26 ms vs. 14.78 ms), $2.20\times$ on Hard (78.88 ms vs. 173.45 ms), and $2.91\times$ on Extreme (123.80 ms vs. 360.72 ms).
- **Comparison with Our Project:** Because we implemented MRV cell selection inside `BacktrackingSolver`, our $9\times 9$ solve times (0.85 ms Easy with 45 clues, 2.36 ms Medium with 36 clues, 13.55 ms Hard with 28 clues) stay well below the heuristic curve reported by Bhattarai et al. (3.27 ms, 8.26 ms, and 78.88 ms), confirming that MRV cell ordering avoids exponential search growth as clues decrease.

| Aspect | Bhattarai et al. (2025) | Our Project |
| :--- | :--- | :--- |
| **Algorithms Compared** | Plain Recursive Backtracking (row-by-row) vs. Heuristic Solver (MRV + LCV + constraint propagation) | MRV Backtracking vs. GA and MA |
| **Grid Sizes & Dataset** | $9\times 9$ only; 500 puzzles (Beginner 50 clues, Easy 40, Medium 35, Hard 27, Extreme 20) | $4\times 4$, $6\times 6$, and $9\times 9$ ($9\times 9$ clues: Easy 45, Medium 36, Hard 28) |
| **Easy Solving Time ($9\times 9$)** | Plain Backtracking: 4.56 ms \| Heuristic (MRV+LCV): 3.27 ms | MRV Backtracking: 0.85 ms (36.00 avg iterations) |
| **Medium Solving Time ($9\times 9$)** | Plain Backtracking: 14.78 ms \| Heuristic (MRV+LCV): 8.26 ms | MRV Backtracking: 2.36 ms (45.00 avg iterations) |
| **Hard Solving Time ($9\times 9$)** | Plain Backtracking: 173.45 ms \| Heuristic (MRV+LCV): 78.88 ms | MRV Backtracking: 13.55 ms (330.00 avg iterations) |
| **Key Takeaway** | MRV+LCV achieves $1.27\times$ to $2.91\times$ speedup over unguided Backtracking | Direct MRV cell selection in Python solves $9\times 9$ Hard boards in 13.55 ms on average |

---
<div style="page-break-after: always;"></div>

## 7.2 Genetic Algorithm (GA) Papers

### 1. An Empirical Analysis of Genetic Algorithm with Different Mutation and Crossover Operators for Solving Sudoku (Srivatsa et al., 2019)
- **Methodology & Setup:** Evaluates six combinations of two mutations (Random Resetting, Swap) and three crossovers (One-point, Two-point, Uniform) on a $9\times 9$ puzzle over 10 runs (up to 2,000 generations), scoring row, column, and box uniqueness up to an optimal score of 243.
- **Reported Results:** Random Resetting with Uniform crossover achieved the highest success rate at 80% (8/10) in an average of 871 generations (37.43 s) for successful runs, followed by One-point (70%, 702.29 gens) and Two-point (40%, 299.61 gens). In contrast, Swap mutation failed completely (0/10) with One-point, Two-point, and Uniform crossovers, stalling at scores 256–263.2 after 2,000 generations.
- **Comparison with Our Project:** Unlike Srivatsa et al., whose unguided swap mutation had 0% success because row validity was not enforced, our `GeneticSolver` initializes every row as a valid permutation of $1..N$ and applies row-wise uniform crossover (`crossover_rate = 0.9`) with intra-row swap mutation (`mutation_rate = 0.1`). As a result, our GA solved 100% of $4\times 4$ boards, 70.37% of $6\times 6$ boards (100% Easy, 100% Medium, 11.11% Hard), and 66.67% (6/9) of $9\times 9$ Easy boards in 0.24 s (133.11 average generations), while still facing local-optima stagnation on $9\times 9$ Medium and Hard boards (0% within 300 generations).

| Aspect | Srivatsa et al. (2019) | Our Project |
| :--- | :--- | :--- |
| **Chromosome Encoding** | 2D $9\times 9$ array without enforcing valid row permutations | $N\times N$ board where every row is initialized as a valid permutation of $1..N$ |
| **Crossover & Mutation** | Tested 6 pairs: One-point, Two-point, Uniform $\times$ Random Resetting, Swap | Row-wise Uniform Crossover (`crossover_rate = 0.9`) + Intra-row Swap Mutation (`mutation_rate = 0.1`) |
| **Generations & Budget** | Up to 2,000 generations per run (10 runs on $9\times 9$) | Up to 300 generations, `population_size = 50`, `timeout = 5.0 s` |
| **Swap Mutation Performance** | 0% success (0/10) across all three crossovers (stalled at 2,000 gens, ~95–112 s) | 64.20% overall GA success (100% on $4\times 4$, 70.37% on $6\times 6$, 66.67% on $9\times 9$ Easy) |
| **Best GA Result ($9\times 9$)** | Random Resetting + Uniform Crossover: 80% (8/10) in 871 avg gens (37.43 s) | $9\times 9$ Easy: 66.67% (6/9) in 133.11 avg gens (0.24 s); $9\times 9$ Medium/Hard: 0% in 300 gens |
| **Main Conclusion** | Pure GA easily gets trapped in local optima on puzzles with many empty cells | Valid row-permutation encoding makes swap mutation effective, though pure GA stalls on sparse $9\times 9$ Medium/Hard boards |

---
<div style="page-break-after: always;"></div>

### 2. Comparative Analysis of the Performance Testing Results of the Backtracking and Genetics Algorithm in Solving Sudoku Games (Indriyono et al., 2023)
- **Methodology & Setup:** Compares Backtracking (tested on 10 $9\times 9$ boards with 43–45 empty cells) against a decimal-encoded Genetic Algorithm (tested on 10 Light and Severe $9\times 9$ cases) in terms of execution steps and completion time.
- **Reported Results:** Backtracking completed all 10 boards deterministically in 628 to 2,835 steps (mean 123.43 ms), whereas the GA required 21 to 680 generations (1.50 s to 48.04 s) on Light cases and up to 3,004 generations (117.67 s) on Severe cases. The authors concluded that Backtracking is significantly faster and simpler than GA as puzzle difficulty grows.
- **Comparison with Our Project:** Our 243-run benchmark directly mirrors this finding: our MRV Backtracking solver needed only 36 to 330 iterations (0.85 ms to 13.55 ms) on $9\times 9$ boards, whereas our GA took 133.11 to 300 generations (0.24 s to 0.62 s) and failed to solve $9\times 9$ Medium or Hard puzzles within 300 generations.

| Aspect | Indriyono et al. (2023) | Our Project |
| :--- | :--- | :--- |
| **Algorithms Compared** | Standard Backtracking vs. Decimal-Encoded Genetic Algorithm | MRV Backtracking vs. Permutation-Based GA (and MA) |
| **Test Setup** | $9\times 9$ boards (10 trials with 43–45 empty cells for Backtracking; 10 Light & 10 Severe for GA) | 243 total runs across $4\times 4$, $6\times 6$, and $9\times 9$ (28 to 53 empty cells on $9\times 9$) |
| **Backtracking Steps & Time** | 628 to 2,835 steps; mean completion time 123.43 ms (in Delphi) | 36 to 330 iterations on $9\times 9$; mean time 0.85 ms to 13.55 ms (overall 2.11 ms) |
| **GA Generations & Time** | Light: 21–680 gens (1.50–48.04 s) \| Severe: 8–3,004 gens (0.33–117.67 s) | $9\times 9$ Easy: 133.11 avg gens (0.24 s, 66.67%) \| $9\times 9$ Hard: 300 gens (0.62 s, 0% solved) |
| **Core Finding** | Backtracking requires fewer steps and finishes much faster than GA on difficult boards | Confirms Backtracking's deterministic speed (100% in 2.11 ms) vs. GA's higher iteration count and stagnation |

---
<div style="page-break-after: always;"></div>

## 7.3 Memetic Algorithm (MA) Papers

### 1. Harmony Search Based Memetic Algorithms for Solving Sudoku (Assad & Deep, 2018)
- **Methodology & Setup:** Hybridizes Harmony Search with a cell-swapping Hill Climbing local search and catastrophic population reinitialization (RHSHC, $\text{HMS} = 40$, $\text{NH\_SIZE} = 120$, 35 s timeout), testing 25 $9\times 9$ puzzles across five levels (30 runs each) and comparing against Retrievable GA.
- **Reported Results:** RHSHC achieved 100% success on Beginner/Easy, 93.33% on Medium, 88.67% on Hard, and 80.00% on Expert (vs. only ~7% for Retrievable GA on Expert), requiring $6.34 \times 10^5$ to $2.03 \times 10^6$ function evaluations and 3.10 s to 13.58 s on average.
- **Comparison with Our Project:** Both RHSHC and our `MemeticSolver` combine valid row-permutation initialization, hill-climbing swaps, and stagnation restarts (at 80 stagnant generations in our code) to outperform standalone GA. Consistent with Assad & Deep, our MA outperformed our GA overall (75.31% vs. 64.20% success; 100% vs. 66.67% on $9\times 9$ Easy; 33.33% vs. 0% on $9\times 9$ Medium; 11.11% vs. 0% on $9\times 9$ Hard). However, because our benchmark capped runs at 300 generations with `local_search_steps = 5` (up to ~78,234 evaluations, $<3.14\text{ s}$) rather than $2 \times 10^6$ evaluations over 35 s, our MA stopped with 2.44 average conflicts on $9\times 9$ Medium and 3.11 conflicts on $9\times 9$ Hard.

| Aspect | Assad & Deep (2018) | Our Project |
| :--- | :--- | :--- |
| **Hybrid / Memetic Design** | Harmony Search + cell-swapping Hill Climbing + catastrophic population reinitialization (RHSHC) | Genetic Algorithm + 5-step targeted/random row-swap Hill Climbing (`_local_search`) + 50% stagnation restart |
| **Initialization & Constraints** | Valid row permutations ($1..N$); givens enforced via penalty weight ($W=8$) | Valid row permutations ($1..N$); givens strictly locked via `fixed_mask` |
| **Search Budget & Timeout** | $\text{HMS} = 40$, $\text{NH\_SIZE} = 120$, 35 s timeout (~$6.3 \times 10^5$ to $2.03 \times 10^6$ evaluations) | `population_size = 50`, `max_generations = 300`, `local_search_steps = 5` (~2k–78k evaluations, $<3.14\text{ s}$) |
| **Success Rate ($9\times 9$)** | 100% Beginner/Easy, 93.33% Medium, 88.67% Hard, 80.00% Expert | 100% $9\times 9$ Easy, 33.33% $9\times 9$ Medium, 11.11% $9\times 9$ Hard (within 300 generations) |
| **Execution Time ($9\times 9$)** | 3.10 s (Beginner) up to 13.58 s (Expert) | 0.071 s ($9\times 9$ Easy), 2.507 s ($9\times 9$ Medium), 3.135 s ($9\times 9$ Hard) |
| **Comparison vs. Pure GA** | RHSHC beat Retrievable GA on Expert (80% vs. ~7%) | Our MA beat GA overall (75.31% vs. 64.20%) and across all $9\times 9$ levels (100%, 33.33%, 11.11%) |

---
<div style="page-break-after: always;"></div>

### 2. A Novel Evolutionary Algorithm with Column and Sub-Block Local Search for Sudoku Puzzles (Wang et al., 2024)
- **Methodology & Setup:** Proposes LSGA ($\text{population} = 150$, up to $10^4$ generations), encoding boards with valid row permutations, row-wise crossover, swap/reinitialization mutations, an elite learning queue, and a targeted Column and Sub-Block Local Search that pairs illegal columns or boxes and swaps their duplicate digits on the same row. Tested on 120 WebSudoku puzzles (30 per level) and 3 super-difficult puzzles (SD1, AI Escargot, SD3).
- **Reported Results:** LSGA achieved 100% success across all difficulty levels, converging in a mean of 4.8 generations (Easy), 17.3 (Medium), 70.4 (Hard), 107.6 (Evil), and 424–3,926 generations on super-difficult puzzles.
- **Comparison with Our Project:** While our `MemeticSolver` shares LSGA's valid row-permutation encoding, row crossover, and elitism, our `_local_search()` runs `local_search_steps = 5` intra-row swaps with a population of 50 (reaching 88.9% success in operator experiments when `ls_steps = 20`), whereas LSGA uses a larger population (150), higher generation ceiling ($10^4$), and coordinated column/box conflict swaps. This explains why our MA converges rapidly on $4\times 4$ (0.00 gens), $6\times 6$ Easy/Medium (0.11–1.11 gens), and $9\times 9$ Easy (6.22 gens), while harder $9\times 9$ puzzles benefit from more local search steps (`ls_steps = 20`) and targeted column/box moves.

| Aspect | Wang et al. (2024) — LSGA | Our Project — `MemeticSolver` |
| :--- | :--- | :--- |
| **Chromosome & Crossover** | Matrix encoding with valid row permutations + row-wise exchange ($PC_1 = 0.2$, $PC_2 = 0.1$) | 2D list with valid row permutations + row-wise uniform crossover (`crossover_rate = 0.9`) |
| **Local Search Mechanism** | Targeted Column & Sub-Block Local Search (pairs illegal columns/boxes and swaps duplicate digits on the same row) | Targeted/Random Intra-Row Swap Local Search (`local_search_steps = 5` in baseline; up to 20 in experiments) |
| **Population & Generations** | $\text{population} = 150$, $\text{elite} = 50$, up to $10^4$ generations | `population = 50`, `elitism = 2`, up to 300 generations |
| **Success Rate ($9\times 9$)** | 100% across Easy, Medium, Hard, Evil (120 WebSudoku puzzles) + 3 super-difficult puzzles | 100% on $9\times 9$ Easy, 33.33% on Medium, 11.11% on Hard in baseline 243-run benchmark |
| **Avg Generations ($9\times 9$)** | 4.8 (Easy), 17.3 (Medium), 70.4 (Hard), 107.6 (Evil) | 6.22 ($9\times 9$ Easy), 215.44 (Medium), 269.33 (Hard) |
| **Design Insight** | Targeted column/box conflict swaps + larger population (150) resolve multi-constraint stalls | Confirms that increasing local search depth (`ls_steps = 20` gave 88.9% success) and targeting column/box conflicts improves hard-board convergence |

---
<div style="page-break-after: always;"></div>

## 7.4 Direct Benchmark Comparison Summary

| Study | Algorithm / Variant | Grid & Budget | Paper Key Result | Comparison with Our Benchmark (243 Runs) |
| :--- | :--- | :--- | :--- | :--- |
| **Chi & Lange (2012)** | MRV Backtracking vs. SA & Projections | $9\times 9$ (412 puzzles) | Backtracking: 100% (8–9 ms); SA/Proj: 3%–41% on Top-95. | Matches our MRV Backtracking (100%, 0.85–13.55 ms on $9\times 9$) and explains local-minima stalls on hard boards. |
| **Bhattarai et al. (2025)** | Plain Backtracking vs. MRV+LCV | $9\times 9$ (500 puzzles) | Heuristic is $1.27\times$–$2.91\times$ faster (3.27 ms Easy, 78.88 ms Hard). | Our MRV solver runs in 0.85 ms (Easy), 2.36 ms (Medium), and 13.55 ms (Hard) on $9\times 9$. |
| **Srivatsa et al. (2019)** | GA (6 Crossover/Mutation pairs) | $9\times 9$, 2,000 gens | Uniform + Resetting: 80% (871 gens); Swap mutation: 0%. | Our valid-row encoding makes swap mutation effective, yielding 64.20% overall GA success (66.67% on $9\times 9$ Easy in 133.11 gens). |
| **Indriyono et al. (2023)** | Backtracking vs. Decimal GA | $9\times 9$ (20 trials) | Backtracking: 123.43 ms; GA: up to 3,004 gens (117.67 s). | Confirms Backtracking's speed advantage (2.11 ms overall avg) over GA (0.215 s overall avg). |
| **Assad & Deep (2018)** | RHSHC (Harmony Search + Hill Climbing) | $9\times 9$, 35 s (~$2\times 10^6$ evals) | 100% Easy, 93.3% Medium, 88.7% Hard (3.1–13.6 s). | Our MA beats GA (75.31% vs. 64.20%), reaching 100% Easy, 33.33% Medium, and 11.11% Hard within 300 generations. |
| **Wang et al. (2024)** | LSGA (Column & Sub-Block Local Search) | $9\times 9$, pop 150, $10^4$ gens | 100% across Easy–Evil (4.8–107.6 avg gens). | Aligns with our `ls_steps = 20` experiment (88.9% success) and highlights targeted column/box moves for harder $9\times 9$ boards. |


<div style="page-break-after: always;"></div>

## 8. Conclusion and Future Work

We developed a Python-based Sudoku solver supporting 4×4, 6×6, and 9×9 grids using three AI approaches: MRV-based Backtracking, Genetic Algorithm (GA), and Memetic Algorithm (MA).

Across 243 benchmark runs, Backtracking achieved a 100% success rate, demonstrating its reliability and efficiency for the tested puzzles. The Genetic Algorithm achieved an overall success rate of 64.20%, while the Memetic Algorithm improved this to 75.31%, showing the benefit of combining population-based exploration with local search.

The experiments also demonstrated that algorithm performance depends on puzzle size, difficulty, and parameter configuration. In particular, increasing the local search depth and using targeted local search improved the Memetic Algorithm's ability to solve more difficult puzzles.

### Future Work

1. Develop coordinated multi-row and column/sub-grid local search operators to resolve multiple conflicts more effectively.
2. Introduce adaptive local search depth based on population diversity and stagnation.
3. Investigate larger populations and higher generation limits for difficult 9×9 puzzles.
4. Explore adaptive mutation rates to balance exploration and exploitation.
5. Improve the visualization of algorithm execution and provide more detailed performance analysis.

Overall, the project demonstrates the strengths and limitations of exact search and evolutionary approaches when applied to Sudoku constraint satisfaction and optimization problems.

<div style="page-break-after: always;"></div>

### Advantages and Limitations of the Implemented Algorithms

| Algorithm | Advantages | Limitations |
|---|---|---|
| Backtracking with MRV | Complete search for valid inputs, deterministic behavior, and excellent performance on the tested puzzles. | May require extensive search on difficult instances without effective pruning. |
| Genetic Algorithm | Explores multiple candidate solutions simultaneously and supports configurable evolutionary operators. | Can suffer from premature convergence and may fail to find a valid solution within the generation or time limit. |
| Memetic Algorithm | Combines global exploration with local improvement, achieving higher success rates than the baseline GA in our experiments. | Local search increases computational cost and may still become trapped in local optima. |

The experimental results indicate that Backtracking is the most reliable approach for the tested Sudoku instances, while GA and MA provide useful opportunities to investigate evolutionary search and the impact of different optimization operators.

<div style="page-break-after: always;"></div>


### Advantages and Disadvantages

| Algorithm | Advantages | Disadvantages |
|---|---|---|
| **Backtracking (MRV)** | Complete and exact. Solved 81/81 runs in about 2 ms on average. Can prove that a puzzle has no solution if the search finishes before the timeout. | Exponential in the worst case. Its cost depends on the puzzle and on cell and value ordering. |
| **Genetic Algorithm (GA)** | Explores many candidate boards at once. Row-permutation encoding keeps clues and rows always valid. Solved all 4×4 runs. | Not guaranteed to find a solution and cannot prove unsolvability. Stuck in local optima: 0% on 9×9 Medium and Hard. Sensitive to parameters. |
| **Memetic Algorithm (MA)** | Local search repairs conflicts early. Success rose to 81.48% (GA: 64.20%), and on 6×6 Hard to 88.89% (GA: 11.11%). | About 3× more fitness evaluations than GA and slower on average. Still weak on 9×9 Medium (33.33%) and Hard (11.11%). Adds more parameters to tune. |

### Why They Behave This Way

**Backtracking:**

Backtracking rejects an illegal digit immediately and MRV picks the most constrained cell first, so large parts of the search tree are never explored.

**Genetic Algorithm (GA):**

GA guarantees valid rows only, while columns and boxes are strongly linked. A change that removes one conflict often creates another, and row-level crossover cannot rearrange digits inside a row.

**Memetic Algorithm (MA):**

MA adds hill climbing, which fixes many of these conflicts. It accepts only strictly better swaps, so it can also get trapped when a solution needs several changes at once.

### Summary

| Criterion | Best |
|---|---|
| Speed (average) | Backtracking |
| Reliability | Backtracking |
| Best evolutionary method | Memetic |
| Fewer fitness evaluations (GA vs. MA) | GA |

<div style="page-break-after: always;"></div>


## 9. References

* Russell, S., & Norvig, P. (2021). *Artificial Intelligence: A Modern Approach* (4th Global ed.). Pearson.
* Chi, E. C., & Lange, K. (2012). *Techniques for Solving Sudoku Puzzles*. arXiv:1203.2295.
* Bhattarai, A., Uprety, D., Pathak, P., Shrestha, S. N., Narkarmi, S., & Sigdel, S. (2025). *A Study of Sudoku Solving Algorithms: Backtracking and Heuristic*. arXiv:2507.09708.
* Srivatsa, D., Krishna Teja, T. P. V., Prathyusha, I., & Jeyakumar, G. (2019). An Empirical Analysis of Genetic Algorithm with Different Mutation and Crossover Operators for Solving Sudoku. In *Pattern Recognition and Machine Intelligence (PReMI 2019)* (pp. 1–9). Springer. DOI: `10.1007/978-3-030-34869-4_39`
* Indriyono, B. V., Pamungkas, N., Pratama, Z., Mintorini, E., Dimentieva, I., & Mellati, P. (2023). Comparative Analysis of the Performance Testing Results of the Backtracking and Genetics Algorithm in Solving Sudoku Games. *International Journal of Artificial Intelligence & Robotics (IJAIR)*, 5(1), 29–35. DOI: `10.25139/ijair.v5i1.6501`
* Assad, A., & Deep, K. (2018). Harmony Search Based Memetic Algorithms for Solving Sudoku. *International Journal of System Assurance Engineering and Management*, 9(4), 741–754. DOI: `10.1007/s13198-017-0620-x`
* Wang, C., Sun, B., Du, K.-J., Li, J.-Y., Zhan, Z.-H., Jeon, S.-W., Wang, H., & Zhang, J. (2024). A Novel Evolutionary Algorithm with Column and Sub-Block Local Search for Sudoku Puzzles. *IEEE Transactions on Games*, 16(1), 162–172. DOI: `10.1109/TG.2023.3236490`
