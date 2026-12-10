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
| **Online Sudoku Solvers** | Standard Backtracking or Exact Cover algorithms | Fast solving and lets users type custom boards. | Shows only the final answer without iteration counts, conflicts, or algorithm comparisons. |

---
<div style="page-break-after: always;"></div>


## 3. System Design and Data

The project is organized into four folders: `algorithms/` (the three solvers), `utils/` (board checks, puzzle generator, and dataset loader), `gui/` (Tkinter interface), and `benchmark/` (automated testing).

### 3.1 System Pipeline

```text
+---------------------------------------------------------------------------------------------------+
|                       [1. User Input] (Preset / Generate / Manual Board)                          |
|                                                v                                                  |
|                            [2. Validation] (Check Size 4,6,9 & Clues)                             |
|                                                v                                                  |
|         [3. AI Solver] (Backtracking MRV | Genetic Algorithm | Memetic Algorithm)                 |
|                                                v                                                  |
| [4. Verification] (Clues Kept & Conflicts == 0) ---> [5. Output & GUI] (Solved Grid, Frames, Logs)|
|                                                                                                   |
| Helper Modules: board_utils.py (Rules & Conflict Counter) + puzzle_generator.py (27-Puzzle Set)   |
+---------------------------------------------------------------------------------------------------+
```

### 3.2 Inputs, Outputs, and Board Representation
* **Inputs:** An $N \times N$ 2D integer list (`0` for empty cells, `1..N` for fixed clues), the selected algorithm, and solver settings (timeout, population size, max generations, mutation rate, crossover rate, local search steps).
* **Outputs:** The final board, a list of recorded frames (`board_history`) for step playback, and a `metrics` dictionary containing `solved` (True/False), `time` in seconds, `iterations`, remaining `conflicts`, and `status`.
* **Rules & Constraints:** Box dimensions are set by `get_box_dimensions()`: $2 \times 2$ for size 4, $2 \times 3$ for size 6, and $3 \times 3$ for size 9. A valid solution must keep all original clues unchanged (`clues_preserved`) and have zero duplicate or missing digits across every row, column, and box (`count_conflicts(board) == 0`).

<div style="page-break-after: always;"></div>

### 3.3 Test Dataset
Because Sudoku is a puzzle rather than a machine learning task, it does not need a training dataset. However, to test our algorithms fairly on many cases instead of one fixed puzzle, we wrote `utils/puzzle_generator.py` to generate a standardized dataset (`data/puzzles_dataset.json`) using base seed `20261203`. It contains **27 puzzles** (3 sizes $\times$ 3 difficulties $\times$ 3 puzzles each) plus **3 unsolvable test cases** to check timeout handling. Every generated puzzle is verified with `count_solutions(puzzle, limit=2) == 1` so that each puzzle has a single unique solution. Clue counts are: $4 \times 4$ (Easy: 10, Medium: 8, Hard: 6), $6 \times 6$ (Easy: 22, Medium: 17, Hard: 13), and $9 \times 9$ (Easy: 45, Medium: 36, Hard: 28).

---

## 4. Implemented AI Algorithms

### 4.1 Backtracking Search with MRV
In `algorithms/backtracking.py`, `BacktrackingSolver` fills empty cells recursively while respecting Sudoku rules at every step. Instead of picking empty cells from top-left to bottom-right, `_find_mrv_cell()` scans all empty cells, finds which numbers from $1$ to $N$ are legal in each cell using `is_valid_move()`, and picks the cell with the fewest valid choices (Minimum Remaining Values). If a cell has 0 valid choices, the algorithm immediately backtracks. Each assignment increments `iterations` and records a frame for the GUI (up to 2,000 frames in GUI mode, or 50 during benchmarks). A timer stops the search if it reaches `timeout = 5.0` seconds.

**Execution Flow:**  
`Copy Initial Board` $\rightarrow$ `Check Timeout or Board Full` $\rightarrow$ `Pick MRV Cell & Legal Digits` $\rightarrow$ `Place Valid Digit & Recurse` $\rightarrow$ `Undo (0) and Backtrack if Dead End`

### 4.2 Genetic Algorithm (GA)
In `algorithms/genetic.py`, `GeneticSolver` evolves a population of complete candidate boards:
* **Chromosome Representation:** Each individual is an $N \times N$ board. In `_create_individual()`, fixed clues are locked using `fixed_mask`, and the missing numbers for each row are shuffled into that row's empty cells. Because every row is a valid permutation of $1..N$ from the start, row constraints are never violated.
* **Fitness Function:** We measure error using `count_conflicts(board)`, which adds up missing/duplicate numbers in every row, column, and box:
$$\text{Conflicts}(B) = \text{Row\_Duplicates} + \text{Column\_Duplicates} + \text{Box\_Duplicates} \quad (0 = \text{Solved})$$
* **Selection, Crossover, Mutation, and Restart:** The top `elitism = 2` boards move directly to the next generation. Other children are built using tournament selection (`k = 3`), row-wise uniform crossover (`crossover_rate = 0.9`, swapping whole valid rows between two parents), and swap mutation (`mutation_rate = 0.1` per row, swapping two non-fixed cells in that row). If the best conflict score does not improve for 100 generations, half the population is replaced with new random boards to escape local optima.

<div style="page-break-after: always;"></div>

### 4.3 Memetic Algorithm (MA)
In `algorithms/memetic.py`, `MemeticSolver` extends `GeneticSolver` by adding a local hill-climbing step (`_local_search`) to every candidate after initialization, after restarts (which trigger at 80 stagnant generations), and after crossover/mutation. In `_local_search()`, the algorithm runs up to `local_search_steps = 5` trials: it picks a random row with at least two non-fixed cells, swaps two non-fixed cells, and checks `count_conflicts()`. If the conflict count strictly decreases, the swap is kept; otherwise, it is undone.

**GA / MA Execution Flow:**  
`Initialize Population (Valid Row Permutations)` $\rightarrow$ `[MA Only] Local Search (5 steps)` $\rightarrow$ `Check Conflicts == 0 or Timeout` $\rightarrow$ `Keep Top 2 Elites (+ Restart 50% if Stagnant)` $\rightarrow$ `Tournament Selection` $\rightarrow$ `Row Crossover & Swap Mutation` $\rightarrow$ `[MA Only] Refine Offspring via Local Search` $\rightarrow$ `Repeat`

### 4.4 Chosen Parameters
For all benchmark experiments in `run_benchmarks.py`, we used the same settings so the comparison between GA and MA is fair: `population_size = 50` (big enough to keep board diversity without making each generation slow), `max_generations = 300`, `crossover_rate = 0.9` (high chance to combine good rows from parents), `mutation_rate = 0.1` (small random swaps without breaking good columns), `elitism = 2`, `local_search_steps = 5` for MA (keeps local search fast), and `timeout = 5.0` seconds.

---

## 5. Experiments and Results

We tested all three algorithms on the 27 dataset puzzles, repeating each puzzle 3 times with different random seeds (`seed = 20261203 + run_id`). This gave **243 total runs** (81 runs per algorithm). After every run, `is_solution_valid()` verified that the output had 0 conflicts and kept all initial clues.

### 5.1 Overall Comparison (243 Runs)

| Algorithm | Runs | Solved | Success (%) | Avg Time (s) | Avg Iters | Avg Conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Backtracking (MRV)** | 81 | 81 | **100.00%** | **0.001613** | 54.56 | 0.00 |
| **Genetic Algorithm (GA)** | 81 | 52 | 64.20% | 0.144531 | 114.62 | 1.53 |
| **Memetic Algorithm (MA)** | 81 | 55 | 67.90% | 0.267644 | 103.37 | 1.35 |



<div style="page-break-after: always;"></div>

### 5.2 Results by Grid Size and Difficulty

| Size | Diff. | Algorithm | Solved | Success | Avg Time (s) | Std Time | Iters | Conf. |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| $4\times 4$ | Easy | Backtracking | 9 / 9 | 100.00% | 0.000064 | 0.000023 | 6.00 | 0.00 |
| $4\times 4$ | Easy | GA | 9 / 9 | 100.00% | 0.000567 | 0.000072 | 0.00 | 0.00 |
| $4\times 4$ | Easy | MA | 9 / 9 | 100.00% | 0.000806 | 0.000057 | 0.00 | 0.00 |
| $4\times 4$ | Medium | Backtracking | 9 / 9 | 100.00% | 0.000066 | 0.000009 | 8.00 | 0.00 |
| $4\times 4$ | Medium | GA | 9 / 9 | 100.00% | 0.001054 | 0.001354 | 1.11 | 0.00 |
| $4\times 4$ | Medium | MA | 9 / 9 | 100.00% | 0.001015 | 0.000307 | 0.11 | 0.00 |
| $4\times 4$ | Hard | Backtracking | 9 / 9 | 100.00% | 0.000085 | 0.000017 | 10.00 | 0.00 |
| $4\times 4$ | Hard | GA | 9 / 9 | 100.00% | 0.001706 | 0.000720 | 1.33 | 0.00 |
| $4\times 4$ | Hard | MA | 9 / 9 | 100.00% | 0.001371 | 0.000311 | 0.11 | 0.00 |
| $6\times 6$ | Easy | Backtracking | 9 / 9 | 100.00% | 0.000242 | 0.000125 | 14.00 | 0.00 |
| $6\times 6$ | Easy | GA | 9 / 9 | 100.00% | 0.005240 | 0.003478 | 3.89 | 0.00 |
| $6\times 6$ | Easy | MA | 9 / 9 | 100.00% | 0.004519 | 0.001867 | 0.78 | 0.00 |
| $6\times 6$ | Medium | Backtracking | 9 / 9 | 100.00% | 0.000326 | 0.000197 | 19.00 | 0.00 |
| $6\times 6$ | Medium | GA | 9 / 9 | 100.00% | 0.016269 | 0.005507 | 14.89 | 0.00 |
| $6\times 6$ | Medium | MA | 9 / 9 | 100.00% | 0.012354 | 0.004590 | 6.11 | 0.00 |
| $6\times 6$ | Hard | Backtracking | 9 / 9 | 100.00% | 0.000352 | 0.000058 | 23.00 | 0.00 |
| $6\times 6$ | Hard | GA | 1 / 9 | 11.11% | 0.220903 | 0.075345 | 268.00 | 1.78 |
| $6\times 6$ | Hard | MA | 2 / 9 | 22.22% | 0.434652 | 0.155649 | 260.67 | 1.56 |
| $9\times 9$ | Easy | Backtracking | 9 / 9 | 100.00% | 0.000665 | 0.000072 | 36.00 | 0.00 |
| $9\times 9$ | Easy | GA | 5 / 9 | 55.56% | 0.211623 | 0.183044 | 152.00 | 1.56 |
| $9\times 9$ | Easy | MA | 8 / 9 | 88.89% | 0.185181 | 0.252816 | 62.56 | 0.44 |
| $9\times 9$ | Medium | Backtracking | 9 / 9 | 100.00% | 0.001749 | 0.000320 | 45.00 | 0.00 |
| $9\times 9$ | Medium | GA | 1 / 9 | 11.11% | 0.419986 | 0.033833 | 290.33 | 3.33 |
| $9\times 9$ | Medium | MA | 0 / 9 | 0.00% | 0.898173 | 0.034696 | 300.00 | 4.67 |
| $9\times 9$ | Hard | Backtracking | 9 / 9 | 100.00% | 0.010967 | 0.010253 | 330.00 | 0.00 |
| $9\times 9$ | Hard | GA | 0 / 9 | 0.00% | 0.423434 | 0.008338 | 300.00 | 7.11 |
| $9\times 9$ | Hard | MA | 0 / 9 | 0.00% | 0.870724 | 0.007033 | 300.00 | 5.44 |

### 5.3 Success Rate & Convergence Comparison
The generated benchmark charts (`results/success_rate_by_size.png` and `results/convergence_ga_vs_ma.png`) summarize how each method scales across grid sizes:

| Grid Size | Backtracking | GA Success | MA Success | Convergence Behavior (GA vs. MA) |
| :---: | :---: | :---: | :---: | :--- |
| $4 \times 4$ | 100.0% (27/27) | 100.0% (27/27) | 100.0% (27/27) | MA reaches 0 conflicts by Gen 1; GA finishes by Gen 9. |
| $6 \times 6$ | 100.0% (27/27) | 70.37% (19/27) | 74.07% (20/27) | MA drops from $\sim 6.6$ to $<1$ conflict within 10 generations. |
| $9 \times 9$ | 100.0% (27/27) | 22.22% (6/27) | 29.63% (8/27) | MA drops faster in the first 50 generations ($\sim 30 \rightarrow 4.5$ vs. $\sim 31 \rightarrow 7.0$ for GA). |

---
<div style="page-break-after: always;"></div>
### 5.4

![Success Rate](success_rate_by_size.png)

![GA vs MA Convergence](convergence_ga_vs_ma.png)

---
<div style="page-break-after: always;"></div>

## 6. Analysis and Discussion

* **Why Backtracking Performed Best:** Backtracking solved all 81 runs (100% success) with an average time of 0.0016 seconds (1.6 ms). Using the MRV heuristic lets the solver pick cells that only have 1 or 2 valid numbers left, which immediately cuts off wrong paths before wasting time on full boards.
* **MA vs. GA Performance:** Overall, MA achieved a higher success rate than GA (67.90% vs. 64.20%), finished in fewer average generations (103.37 vs. 114.62), and ended with fewer average conflicts (1.35 vs. 1.53). On $9 \times 9$ Easy puzzles, MA solved 8 out of 9 runs (88.89%) in 62.56 generations on average, compared to 5 out of 9 (55.56%) in 152 generations for GA. MA drops conflicts much faster in the early generations because local hill-climbing fixes simple column and box duplicates right away.
* **Time Overhead in MA:** On hard puzzles where neither GA nor MA reaches 0 conflicts before 300 generations, MA takes roughly twice as long as GA (0.87s vs. 0.42s on $9 \times 9$ Hard) because `_local_search()` calls `count_conflicts()` up to 5 extra times for every child board.
* **Difficulty with Sparse $9 \times 9$ Boards:** Both GA and MA struggled on $9 \times 9$ Medium and Hard boards, getting stuck around 3 to 7 conflicts. Swapping only two cells in one row at a time cannot easily fix conflicts that require rotating numbers across multiple rows and boxes at once.
* **Unsolvable Cases:** When tested on the 3 unsolvable boards, Backtracking finished the $4 \times 4$ case immediately after checking all valid branches and stopped at the 5-second timeout on larger grids, while GA and MA stopped at generation 300 with remaining conflicts.

---

## 7. Conclusion and Future Work

We built a working Sudoku solver in Python that supports $4 \times 4$, $6 \times 6$, and $9 \times 9$ grids using Backtracking (MRV), a Genetic Algorithm, and a Memetic Algorithm. Across 243 test runs, MRV Backtracking proved to be the fastest and most reliable solver (100% solved in 1.6 ms average), while the Memetic Algorithm consistently beat the standard Genetic Algorithm in success rate and convergence speed thanks to its local search step.

For future improvements, we can:
1. Fill obvious single-candidate cells before starting GA/MA to shrink the search space.
2. Improve MA's local search to target cells that currently have conflicts instead of picking random cells.
3. Allow multi-row swaps to escape local optima on Hard $9 \times 9$ boards.