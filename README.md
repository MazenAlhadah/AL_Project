# Sudoku Puzzle Solver — Backtracking & Cultural Algorithm

An intelligent Sudoku puzzle solver implementing both the **Backtracking Algorithm (DFS / MRV)** and the **Cultural Algorithm (Population Space + Situational & Normative Belief Space)** in Python 3.9+, with a desktop Tkinter GUI and reproducible experimental suite.

## Project Structure

- `sudoku_core.py` — Core implementations of `BacktrackingSudokuSolver`, `BeliefSpace`, `CulturalSudokuSolver`, puzzle validation, and verified `4x4`, `6x6`, and `9x9` presets.
- `sudoku_gui.py` — Interactive Tkinter desktop application featuring:
  - Grid customisation (`4x4`, `6x6`, `9x9`), preset loader, manual entry, and input validation.
  - Algorithm selector (Backtracking with optional MRV vs. Cultural Algorithm with tunable parameters).
  - Step-by-step solution visualisation (`Play/Pause`, `Step Back`, `Step Next`, `Jump End`, `Reset`, speed slider).
  - Real-time performance metrics dashboard and live CA fitness convergence chart.
- `experiments.py` — Reproducible ablation and benchmark suite generating `results.json` and Matplotlib figures.

## Requirements

- Python 3.9+ (with built-in `tkinter` for GUI)
- `numpy`
- `matplotlib` (for running `experiments.py`)

```bash
pip install numpy matplotlib
```

## How to Run

### 1. Install tkinter library
```bash
sudo apt install python3-tk # For Debian/Ubuntu
sudo pacman -S tk # For Arch
``` 

### 2. Launch the GUI
```bash
python3 sudoku_gui.py
```

### 3. Run the Core CLI Verification
```bash
python3 sudoku_core.py
```

### 4. Reproduce Experimental Results & Plots
```bash
python3 experiments.py
```
