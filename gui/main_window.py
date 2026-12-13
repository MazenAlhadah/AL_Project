import copy
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from utils.board_utils import get_box_dimensions, is_initial_board_valid, is_solution_valid
from utils.dataset_loader import load_or_create_dataset, load_imported_library
from utils.puzzle_generator import generate_unique_puzzle
from algorithms.backtracking import BacktrackingSolver
from algorithms.genetic import GeneticSolver
from algorithms.memetic import MemeticSolver


class SudokuApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Sudoku AI Solver — Backtracking, Genetic & Memetic Algorithms")
        self.root.geometry("1280x820")
        self.root.minsize(1120, 740)
        self.root.configure(bg="#F8FAFC")

        self.dataset = load_or_create_dataset()
        self.imported_puzzles = load_imported_library(limit=500)
        self.grid_size = 9
        self.initial_board: list[list[int]] = []
        self.current_board: list[list[int]] = []
        self.cells: list[list[tk.Entry]] = []

        self.frames: list[dict] = []
        self.frame_idx = 0
        self.is_playing = False
        self.play_job = None
        self.is_running = False
        self.last_comparison_results: list[dict] = []

        self._build_ui()
        self._load_default_puzzle()

    def _build_ui(self):
        # Top Header
        header = tk.Frame(self.root, bg="#1E293B", height=52)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(
            header,
            text="SUDOKU AI SOLVER  |  Backtracking (MRV)  •  Genetic Algorithm  •  Memetic Algorithm",
            bg="#1E293B",
            fg="#F8FAFC",
            font=("Segoe UI", 12, "bold"),
        ).pack(side=tk.LEFT, padx=16)

        # Main Container
        main_pane = tk.Frame(self.root, bg="#F8FAFC")
        main_pane.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        # Left Panel: Board + Playback
        left_panel = tk.Frame(main_pane, bg="#F8FAFC")
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Dataset & Generator Controls
        top_controls = tk.LabelFrame(
            left_panel, text="Puzzle Source & Board Actions", bg="#FFFFFF", fg="#0F172A", font=("Segoe UI", 9, "bold"), padx=8, pady=6
        )
        top_controls.pack(fill=tk.X, pady=(0, 8))

        row1 = tk.Frame(top_controls, bg="#FFFFFF")
        row1.pack(fill=tk.X, pady=2)

        tk.Label(row1, text="Size:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.size_var = tk.StringVar(value="9x9")
        size_cb = ttk.Combobox(row1, textvariable=self.size_var, values=["4x4", "6x6", "9x9"], width=5, state="readonly")
        size_cb.pack(side=tk.LEFT, padx=(4, 10))
        size_cb.bind("<<ComboboxSelected>>", self._on_size_change)

        tk.Label(row1, text="Preset Dataset:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.preset_var = tk.StringVar()
        self.preset_cb = ttk.Combobox(row1, textvariable=self.preset_var, width=32, state="readonly")
        self.preset_cb.pack(side=tk.LEFT, padx=(4, 6))
        tk.Button(row1, text="Load Preset", command=self._load_selected_preset, bg="#E2E8F0", relief=tk.FLAT, padx=8).pack(side=tk.LEFT, padx=2)

        row2 = tk.Frame(top_controls, bg="#FFFFFF")
        row2.pack(fill=tk.X, pady=(4, 2))

        tk.Label(row2, text="Generate Difficulty:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.diff_var = tk.StringVar(value="Easy")
        ttk.Combobox(row2, textvariable=self.diff_var, values=["Easy", "Medium", "Hard"], width=8, state="readonly").pack(side=tk.LEFT, padx=(4, 6))
        tk.Button(row2, text="Generate Random", command=self._generate_random_puzzle, bg="#DBEAFE", fg="#1E40AF", relief=tk.FLAT, padx=8).pack(side=tk.LEFT, padx=2)
        tk.Button(row2, text="Lock Manual Board", command=self._lock_manual_board, bg="#FEF3C7", fg="#92400E", relief=tk.FLAT, padx=8).pack(side=tk.LEFT, padx=2)
        tk.Button(row2, text="Reset Clues", command=self._reset_to_initial, bg="#E2E8F0", relief=tk.FLAT, padx=8).pack(side=tk.LEFT, padx=2)
        tk.Button(row2, text="Clear", command=self._clear_board, bg="#FEE2E2", fg="#991B1B", relief=tk.FLAT, padx=8).pack(side=tk.LEFT, padx=2)

        # Board Frame
        self.board_container = tk.Frame(left_panel, bg="#1E293B", padx=3, pady=3)
        self.board_container.pack(pady=4)

        # Step-by-Step Playback Controls
        playback_frame = tk.LabelFrame(
            left_panel, text="Step-by-Step Visualization", bg="#FFFFFF", fg="#0F172A", font=("Segoe UI", 9, "bold"), padx=8, pady=6
        )
        playback_frame.pack(fill=tk.X, pady=(6, 0))

        pb_row = tk.Frame(playback_frame, bg="#FFFFFF")
        pb_row.pack(fill=tk.X)

        tk.Button(pb_row, text="|< First", command=self._first_frame, bg="#E2E8F0", relief=tk.FLAT, padx=6).pack(side=tk.LEFT, padx=2)
        tk.Button(pb_row, text="< Prev", command=self._prev_frame, bg="#E2E8F0", relief=tk.FLAT, padx=6).pack(side=tk.LEFT, padx=2)
        self.play_btn = tk.Button(pb_row, text="▶ Play", command=self._toggle_play, bg="#10B981", fg="#FFFFFF", font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=10)
        self.play_btn.pack(side=tk.LEFT, padx=4)
        tk.Button(pb_row, text="Next >", command=self._next_frame, bg="#E2E8F0", relief=tk.FLAT, padx=6).pack(side=tk.LEFT, padx=2)
        tk.Button(pb_row, text="Last >|", command=self._last_frame, bg="#E2E8F0", relief=tk.FLAT, padx=6).pack(side=tk.LEFT, padx=2)

        tk.Label(pb_row, text="Delay (ms):", bg="#FFFFFF", font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=(10, 2))
        self.speed_var = tk.IntVar(value=40)
        tk.Scale(pb_row, from_=5, to=300, orient=tk.HORIZONTAL, variable=self.speed_var, showvalue=True, length=100, bg="#FFFFFF", highlightthickness=0).pack(side=tk.LEFT)

        self.step_label_var = tk.StringVar(value="Frame: 0 / 0 | Ready")
        tk.Label(playback_frame, textvariable=self.step_label_var, bg="#FFFFFF", fg="#334155", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(4, 0))

        # Right Panel: Parameters, Execution & Comparison
        right_panel = tk.Frame(main_pane, bg="#F8FAFC", width=540)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH)
        right_panel.pack_propagate(False)

        # Solver & Full Parameter Configuration
        param_frame = tk.LabelFrame(
            right_panel, text="Solver & Evolutionary Parameters", bg="#FFFFFF", fg="#0F172A", font=("Segoe UI", 9, "bold"), padx=8, pady=6
        )
        param_frame.pack(fill=tk.X, pady=(0, 6))

        # Row A: Algorithm & Timeout & Seed
        r_a = tk.Frame(param_frame, bg="#FFFFFF")
        r_a.pack(fill=tk.X, pady=2)
        tk.Label(r_a, text="Algorithm:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="Backtracking")
        ttk.Combobox(r_a, textvariable=self.algo_var, values=["Backtracking", "GA", "MA"], width=12, state="readonly").pack(side=tk.LEFT, padx=(4, 8))

        tk.Label(r_a, text="Timeout (s):", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.timeout_var = tk.StringVar(value="30.0")
        tk.Entry(r_a, textvariable=self.timeout_var, width=6).pack(side=tk.LEFT, padx=(4, 8))

        tk.Label(r_a, text="Seed (opt):", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.seed_var = tk.StringVar(value="20261203")
        tk.Entry(r_a, textvariable=self.seed_var, width=9).pack(side=tk.LEFT, padx=4)

        # Row B: Pop Size, Max Gens, Elitism
        r_b = tk.Frame(param_frame, bg="#FFFFFF")
        r_b.pack(fill=tk.X, pady=2)
        tk.Label(r_b, text="Pop Size:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.pop_var = tk.StringVar(value="50")
        tk.Entry(r_b, textvariable=self.pop_var, width=6).pack(side=tk.LEFT, padx=(4, 8))

        tk.Label(r_b, text="Max Gens:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.gens_var = tk.StringVar(value="300")
        tk.Entry(r_b, textvariable=self.gens_var, width=6).pack(side=tk.LEFT, padx=(4, 8))

        tk.Label(r_b, text="Elitism:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.elitism_var = tk.StringVar(value="2")
        tk.Entry(r_b, textvariable=self.elitism_var, width=5).pack(side=tk.LEFT, padx=4)

        # Row C: Crossover Rate & Mutation Rate
        r_c = tk.Frame(param_frame, bg="#FFFFFF")
        r_c.pack(fill=tk.X, pady=2)
        tk.Label(r_c, text="Crossover Rate:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.cx_rate_var = tk.StringVar(value="0.9")
        tk.Entry(r_c, textvariable=self.cx_rate_var, width=6).pack(side=tk.LEFT, padx=(4, 10))

        tk.Label(r_c, text="Mutation Rate:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.mut_rate_var = tk.StringVar(value="0.1")
        tk.Entry(r_c, textvariable=self.mut_rate_var, width=6).pack(side=tk.LEFT, padx=4)

        # Row D: Selection & Crossover Operators
        r_d = tk.Frame(param_frame, bg="#FFFFFF")
        r_d.pack(fill=tk.X, pady=2)
        tk.Label(r_d, text="Selection:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.sel_var = tk.StringVar(value="tournament")
        ttk.Combobox(r_d, textvariable=self.sel_var, values=["tournament", "roulette", "rank"], width=11, state="readonly").pack(side=tk.LEFT, padx=(4, 10))

        tk.Label(r_d, text="Crossover:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.cx_method_var = tk.StringVar(value="uniform_row")
        ttk.Combobox(r_d, textvariable=self.cx_method_var, values=["uniform_row", "single_point_row", "two_point_row"], width=14, state="readonly").pack(side=tk.LEFT, padx=4)

        # Row E: Mutation & Survivor Operators
        r_e = tk.Frame(param_frame, bg="#FFFFFF")
        r_e.pack(fill=tk.X, pady=2)
        tk.Label(r_e, text="Mutation:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.mut_method_var = tk.StringVar(value="swap")
        ttk.Combobox(r_e, textvariable=self.mut_method_var, values=["swap", "inversion"], width=11, state="readonly").pack(side=tk.LEFT, padx=(4, 10))

        tk.Label(r_e, text="Survivors:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.surv_var = tk.StringVar(value="elitism")
        ttk.Combobox(r_e, textvariable=self.surv_var, values=["elitism", "mu_plus_lambda"], width=14, state="readonly").pack(side=tk.LEFT, padx=4)

        # Row F: MA Local Search Parameters
        r_f = tk.Frame(param_frame, bg="#FFFFFF")
        r_f.pack(fill=tk.X, pady=2)
        tk.Label(r_f, text="MA LS Type:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.ls_type_var = tk.StringVar(value="targeted")
        ttk.Combobox(r_f, textvariable=self.ls_type_var, values=["targeted", "random"], width=9, state="readonly").pack(side=tk.LEFT, padx=(4, 8))

        tk.Label(r_f, text="LS Steps:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.ls_steps_var = tk.StringVar(value="5")
        tk.Entry(r_f, textvariable=self.ls_steps_var, width=5).pack(side=tk.LEFT, padx=(4, 8))

        tk.Label(r_f, text="LS Rate:", bg="#FFFFFF", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.ls_rate_var = tk.StringVar(value="1.0")
        tk.Entry(r_f, textvariable=self.ls_rate_var, width=5).pack(side=tk.LEFT, padx=4)

        # Action Buttons
        btn_row = tk.Frame(param_frame, bg="#FFFFFF")
        btn_row.pack(fill=tk.X, pady=(6, 2))
        self.solve_btn = tk.Button(
            btn_row, text="▶ Solve Selected", command=self._run_single_solver, bg="#2563EB", fg="#FFFFFF", font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=12, pady=4
        )
        self.solve_btn.pack(side=tk.LEFT, padx=(0, 6))

        self.compare_btn = tk.Button(
            btn_row, text="⚖ Compare All 3", command=self._run_compare_all, bg="#0F172A", fg="#FFFFFF", font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=12, pady=4
        )
        self.compare_btn.pack(side=tk.LEFT, padx=4)

        tk.Button(
            btn_row, text="📈 GA & MA Plots", command=self._show_convergence_plot, bg="#E2E8F0", fg="#0F172A", font=("Segoe UI", 9), relief=tk.FLAT, padx=8, pady=4
        ).pack(side=tk.LEFT, padx=4)

        # Comparison Table
        comp_frame = tk.LabelFrame(
            right_panel, text="Algorithm Comparison Results", bg="#FFFFFF", fg="#0F172A", font=("Segoe UI", 9, "bold"), padx=6, pady=6
        )
        comp_frame.pack(fill=tk.X, pady=(0, 6))

        cols = ("algo", "solved", "time", "iters", "evals", "conflicts", "status")
        self.tree = ttk.Treeview(comp_frame, columns=cols, show="headings", height=4)
        headings = {
            "algo": ("Algorithm", 86),
            "solved": ("Solved", 52),
            "time": ("Time (s)", 70),
            "iters": ("Iters", 50),
            "evals": ("Evals", 62),
            "conflicts": ("Conf.", 46),
            "status": ("Status", 136),
        }
        for col, (title, w) in headings.items():
            self.tree.heading(col, text=title)
            self.tree.column(col, width=w, anchor=tk.CENTER)
        self.tree.pack(fill=tk.X)

        self.best_banner_var = tk.StringVar(value="Best Outcome: Run a solver or 'Compare All 3' to evaluate.")
        tk.Label(
            comp_frame, textvariable=self.best_banner_var, bg="#EFF6FF", fg="#1D4ED8", font=("Segoe UI", 9, "bold"), pady=4
        ).pack(fill=tk.X, pady=(4, 0))

        # Execution Logs
        log_frame = tk.LabelFrame(
            right_panel, text="Execution & Verification Log", bg="#FFFFFF", fg="#0F172A", font=("Segoe UI", 9, "bold"), padx=6, pady=6
        )
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_text = tk.Text(log_frame, height=8, bg="#0F172A", fg="#E2E8F0", font=("Consolas", 8), wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def _log(self, msg: str):
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)

    def _get_unsolvable_list(self) -> list[dict]:
        return self.dataset.get("unsolvable_tests", [])

    def _refresh_preset_list(self):
        items = []
        for p in self.dataset.get("puzzles", []):
            if p["size"] == self.grid_size:
                clues = p.get("clues_count", sum(1 for r in p["grid"] for v in r if v != 0))
                items.append(f"{p['id']} ({p['difficulty']}, {clues} clues)")
        for u in self._get_unsolvable_list():
            if u["size"] == self.grid_size:
                items.append(f"{u['id']} (Unsolvable Test)")
        for imp in self.imported_puzzles:
            if imp["size"] == self.grid_size:
                clues = imp.get("clues_count", sum(1 for r in imp["grid"] for v in r if v != 0))
                items.append(f"{imp['id']} (HF-1M, {clues} clues)")

        self.preset_cb["values"] = items
        if items:
            self.preset_var.set(items[0])

    def _build_board_widgets(self):
        self._stop_play()
        for widget in self.board_container.winfo_children():
            widget.destroy()
        self.cells = []

        size = self.grid_size
        box_r, box_c = get_box_dimensions(size)
        font_size = 18 if size == 4 else (15 if size == 6 else 13)
        cell_w = 4 if size == 4 else 3

        for r in range(size):
            row_entries = []
            for c in range(size):
                pad_top = 3 if (r % box_r == 0 and r != 0) else 1
                pad_left = 3 if (c % box_c == 0 and c != 0) else 1
                e = tk.Entry(
                    self.board_container,
                    width=cell_w,
                    justify=tk.CENTER,
                    font=("Segoe UI", font_size, "bold"),
                    relief=tk.FLAT,
                    bg="#FFFFFF",
                    fg="#0F172A",
                )
                e.grid(row=r, column=c, padx=(pad_left, 1), pady=(pad_top, 1), ipady=4)
                row_entries.append(e)
            self.cells.append(row_entries)

    def _render_board(self, board: list[list[int]], highlight: tuple[int, int] | None = None):
        size = self.grid_size
        for r in range(size):
            for c in range(size):
                e = self.cells[r][c]
                e.config(state=tk.NORMAL)
                e.delete(0, tk.END)
                val = board[r][c]
                if val != 0:
                    e.insert(0, str(val))

                is_clue = self.initial_board[r][c] != 0
                if highlight and highlight == (r, c):
                    e.config(bg="#FEF08A", fg="#B45309")
                elif is_clue:
                    e.config(bg="#E2E8F0", fg="#0F172A")
                else:
                    e.config(bg="#FFFFFF", fg="#2563EB")

    def _load_default_puzzle(self):
        self._refresh_preset_list()
        self._build_board_widgets()
        self._load_selected_preset()

    def _on_size_change(self, _event=None):
        self.grid_size = int(self.size_var.get().split("x")[0])
        self._refresh_preset_list()
        self._build_board_widgets()
        self._load_selected_preset()

    def _load_selected_preset(self):
        selected = self.preset_var.get()
        if not selected:
            return
        pid = selected.split(" ")[0]
        all_items = self.dataset.get("puzzles", []) + self._get_unsolvable_list() + self.imported_puzzles
        for p in all_items:
            if p["id"] == pid:
                self.initial_board = copy.deepcopy(p["grid"])
                self.current_board = copy.deepcopy(p["grid"])
                self.frames = [{"frame": 0, "board": copy.deepcopy(self.initial_board), "highlight": None, "label": f"Loaded {pid}"}]
                self.frame_idx = 0
                self._render_board(self.initial_board)
                self.step_label_var.set(f"Frame: 0 / 0 | Loaded {pid}")
                diff_lbl = p.get("difficulty", "Unsolvable")
                self._log(f"[Dataset] Loaded {pid} ({self.grid_size}x{self.grid_size}, {diff_lbl}).")
                return

    def _generate_random_puzzle(self):
        diff = self.diff_var.get()
        puzzle, _ = generate_unique_puzzle(self.grid_size, diff)
        self.initial_board = copy.deepcopy(puzzle)
        self.current_board = copy.deepcopy(puzzle)
        self.frames = [{"frame": 0, "board": copy.deepcopy(puzzle), "highlight": None, "label": f"Generated {diff}"}]
        self.frame_idx = 0
        self._render_board(puzzle)
        self.step_label_var.set(f"Frame: 0 / 0 | Generated {self.grid_size}x{self.grid_size} {diff}")
        self._log(f"[Generator] Created unique-solution {self.grid_size}x{self.grid_size} ({diff}) puzzle.")

    def _read_board_from_entries(self) -> list[list[int]] | None:
        size = self.grid_size
        board = [[0] * size for _ in range(size)]
        for r in range(size):
            for c in range(size):
                txt = self.cells[r][c].get().strip()
                if txt == "":
                    board[r][c] = 0
                elif txt.isdigit() and 1 <= int(txt) <= size:
                    board[r][c] = int(txt)
                else:
                    messagebox.showerror("Invalid Cell Value", f"Cell ({r+1},{c+1}) must be empty or between 1 and {size}.")
                    return None
        return board

    def _lock_manual_board(self):
        board = self._read_board_from_entries()
        if board is None:
            return
        self.initial_board = copy.deepcopy(board)
        self.current_board = copy.deepcopy(board)
        self.frames = [{"frame": 0, "board": copy.deepcopy(board), "highlight": None, "label": "Manual Board Locked"}]
        self.frame_idx = 0
        self._render_board(board)
        self.step_label_var.set("Frame: 0 / 0 | Manual Board Locked")
        if not is_initial_board_valid(board):
            self._log("[Manual Input] Warning: Board has conflicting clues (unsolvable), locked for solver stress-testing.")
        else:
            self._log("[Manual Input] Custom board validated and locked as fixed clues.")

    def _reset_to_initial(self):
        self._stop_play()
        self.current_board = copy.deepcopy(self.initial_board)
        self.frames = [{"frame": 0, "board": copy.deepcopy(self.initial_board), "highlight": None, "label": "Reset"}]
        self.frame_idx = 0
        self._render_board(self.initial_board)
        self.step_label_var.set("Frame: 0 / 0 | Reset to Initial Clues")

    def _clear_board(self):
        self._stop_play()
        size = self.grid_size
        self.initial_board = [[0] * size for _ in range(size)]
        self.current_board = [[0] * size for _ in range(size)]
        self.frames = []
        self.frame_idx = 0
        self._render_board(self.initial_board)
        self.step_label_var.set("Frame: 0 / 0 | Board Cleared (Enter clues and click Lock Manual Board)")

    def _get_solver_params(self) -> dict | None:
        try:
            timeout = float(self.timeout_var.get())
            pop_size = int(self.pop_var.get())
            max_gens = int(self.gens_var.get())
            elitism = int(self.elitism_var.get())
            cx_rate = float(self.cx_rate_var.get())
            mut_rate = float(self.mut_rate_var.get())
            ls_steps = int(self.ls_steps_var.get())
            ls_rate = float(self.ls_rate_var.get())
            seed_txt = self.seed_var.get().strip()
            seed = int(seed_txt) if seed_txt != "" else None
        except ValueError:
            messagebox.showerror("Invalid Parameter", "Please enter valid numeric values for all solver parameters (and integer or blank for Seed).")
            return None

        if timeout <= 0:
            messagebox.showerror("Invalid Parameter", "Timeout must be greater than 0.")
            return None
        if pop_size < 2:
            messagebox.showerror("Invalid Parameter", "Population Size must be at least 2.")
            return None
        if max_gens < 1:
            messagebox.showerror("Invalid Parameter", "Max Generations must be at least 1.")
            return None
        if elitism < 0 or elitism > pop_size:
            messagebox.showerror("Invalid Parameter", f"Elitism must be between 0 and Population Size ({pop_size}).")
            return None
        if not (0.0 <= cx_rate <= 1.0):
            messagebox.showerror("Invalid Parameter", "Crossover Rate must be between 0.0 and 1.0.")
            return None
        if not (0.0 <= mut_rate <= 1.0):
            messagebox.showerror("Invalid Parameter", "Mutation Rate must be between 0.0 and 1.0.")
            return None
        if ls_steps < 0:
            messagebox.showerror("Invalid Parameter", "Local Search Steps must be 0 or greater.")
            return None
        if not (0.0 <= ls_rate <= 1.0):
            messagebox.showerror("Invalid Parameter", "Local Search Rate must be between 0.0 and 1.0.")
            return None

        return {
            "timeout": timeout,
            "population_size": pop_size,
            "max_generations": max_gens,
            "elitism": elitism,
            "crossover_rate": cx_rate,
            "mutation_rate": mut_rate,
            "selection_method": self.sel_var.get(),
            "crossover_method": self.cx_method_var.get(),
            "mutation_method": self.mut_method_var.get(),
            "survivor_method": self.surv_var.get(),
            "local_search_method": self.ls_type_var.get(),
            "local_search_steps": ls_steps,
            "local_search_rate": ls_rate,
            "seed": seed,
        }

    def _build_solver(self, algo_name: str, params: dict):
        if algo_name == "Backtracking":
            return BacktrackingSolver(timeout=params["timeout"], max_recorded_frames=2000)
        if algo_name == "GA":
            return GeneticSolver(
                population_size=params["population_size"],
                max_generations=params["max_generations"],
                mutation_rate=params["mutation_rate"],
                crossover_rate=params["crossover_rate"],
                elitism=params["elitism"],
                selection_method=params["selection_method"],
                crossover_method=params["crossover_method"],
                mutation_method=params["mutation_method"],
                survivor_method=params["survivor_method"],
                timeout=params["timeout"],
                seed=params["seed"],
            )
        if algo_name == "MA":
            return MemeticSolver(
                population_size=params["population_size"],
                max_generations=params["max_generations"],
                mutation_rate=params["mutation_rate"],
                crossover_rate=params["crossover_rate"],
                elitism=params["elitism"],
                selection_method=params["selection_method"],
                crossover_method=params["crossover_method"],
                mutation_method=params["mutation_method"],
                survivor_method=params["survivor_method"],
                local_search_rate=params["local_search_rate"],
                local_search_steps=params["local_search_steps"],
                local_search_method=params["local_search_method"],
                timeout=params["timeout"],
                seed=params["seed"],
            )
        raise ValueError(f"Unknown algorithm: {algo_name}")

    def _set_running_state(self, running: bool):
        self.is_running = running
        state = tk.DISABLED if running else tk.NORMAL
        self.solve_btn.config(state=state)
        self.compare_btn.config(state=state)

    def _run_single_solver(self):
        if self.is_running:
            return
        params = self._get_solver_params()
        if params is None:
            return

        algo_name = self.algo_var.get()
        self._stop_play()
        self._set_running_state(True)
        self._log(f"[Running] {algo_name} on {self.grid_size}x{self.grid_size} board (seed={params['seed']})...")

        board_copy = copy.deepcopy(self.initial_board)

        def worker():
            solver = self._build_solver(algo_name, params)
            final_board, history_frames, metrics = solver.solve(board_copy)
            verified = is_solution_valid(board_copy, final_board)
            metrics["verified"] = verified
            self.root.after(0, lambda: self._on_single_done(final_board, history_frames, metrics))

        threading.Thread(target=worker, daemon=True).start()

    def _on_single_done(self, final_board: list[list[int]], history_frames: list[dict], metrics: dict):
        self._set_running_state(False)
        self.current_board = final_board
        self.frames = history_frames if history_frames else [{"frame": 0, "board": final_board, "highlight": None, "label": "Done"}]
        self.frame_idx = len(self.frames) - 1
        self._show_frame(self.frame_idx)

        for item in self.tree.get_children():
            self.tree.delete(item)
        evals = metrics.get("evaluations", metrics["iterations"])
        self.tree.insert(
            "",
            tk.END,
            values=(
                metrics["algorithm"],
                "Yes" if metrics["verified"] else "No",
                f"{metrics['time']:.5f}",
                metrics["iterations"],
                evals,
                metrics["conflicts"],
                metrics["status"],
            ),
        )
        self.best_banner_var.set(
            f"Outcome ({metrics['algorithm']}): {metrics['status']} | Time: {metrics['time']:.5f}s | Evals: {evals} | Conflicts: {metrics['conflicts']}"
        )
        self._log(
            f"[Finished] {metrics['algorithm']} -> Status: {metrics['status']}, Verified: {metrics['verified']}, "
            f"Time: {metrics['time']:.5f}s, Iterations: {metrics['iterations']}, Evaluations: {evals}, Conflicts: {metrics['conflicts']}"
        )

    def _run_compare_all(self):
        if self.is_running:
            return
        params = self._get_solver_params()
        if params is None:
            return

        self._stop_play()
        self._set_running_state(True)
        self._log(f"[Compare All 3] Running Backtracking, GA, and MA on {self.grid_size}x{self.grid_size} board (seed={params['seed']})...")

        board_copy = copy.deepcopy(self.initial_board)

        def worker():
            results = []
            best_pack = None
            for algo_name in ("Backtracking", "GA", "MA"):
                solver = self._build_solver(algo_name, params)
                f_board, h_frames, metrics = solver.solve(copy.deepcopy(board_copy))
                verified = is_solution_valid(board_copy, f_board)
                metrics["verified"] = verified
                results.append(metrics)

                score_key = (
                    1 if verified else 0,
                    -metrics["conflicts"],
                    -metrics["time"],
                )
                if best_pack is None or score_key > best_pack[0]:
                    best_pack = (score_key, f_board, h_frames, metrics)

            self.root.after(0, lambda: self._on_comparison_done(results, best_pack))

        threading.Thread(target=worker, daemon=True).start()

    def _on_comparison_done(self, results: list[dict], best_pack):
        self._set_running_state(False)
        self.last_comparison_results = results

        for item in self.tree.get_children():
            self.tree.delete(item)
        for m in results:
            evals = m.get("evaluations", m["iterations"])
            self.tree.insert(
                "",
                tk.END,
                values=(
                    m["algorithm"],
                    "Yes" if m["verified"] else "No",
                    f"{m['time']:.5f}",
                    m["iterations"],
                    evals,
                    m["conflicts"],
                    m["status"],
                ),
            )
            self._log(
                f"  -> {m['algorithm']}: Solved={m['verified']}, Time={m['time']:.5f}s, "
                f"Iters={m['iterations']}, Evals={evals}, Conflicts={m['conflicts']}, Status={m['status']}"
            )

        _, best_board, best_frames, best_metrics = best_pack
        self.current_board = best_board
        self.frames = best_frames
        self.frame_idx = len(self.frames) - 1
        self._show_frame(self.frame_idx)

        self.best_banner_var.set(
            f"Best Outcome: {best_metrics['algorithm']} | Solved: {'Yes' if best_metrics['verified'] else 'No'} | "
            f"Time: {best_metrics['time']:.5f}s | Conflicts: {best_metrics['conflicts']}"
        )

    def _show_convergence_plot(self):
        ga_hist, ga_avg = None, None
        ma_hist, ma_avg = None, None
        for m in self.last_comparison_results:
            if m["algorithm"] == "GA":
                ga_hist = m.get("history")
                ga_avg = m.get("avg_history")
            elif m["algorithm"] == "MA":
                ma_hist = m.get("history")
                ma_avg = m.get("avg_history")

        if not ga_hist and not ma_hist:
            messagebox.showinfo("No Data", "Run 'Compare All 3' first to generate GA and MA convergence histories.")
            return

        win = tk.Toplevel(self.root)
        win.title(f"Convergence Plots — GA & MA Separate ({self.grid_size}x{self.grid_size})")
        win.geometry("1040x460")

        fig = Figure(figsize=(10.2, 4.0), dpi=100)
        ax1, ax2 = fig.subplots(1, 2)

        # 1. GA Separate Plot (Best + Population Average)
        if ga_hist:
            ax1.plot(range(len(ga_hist)), ga_hist, label="GA Best Conflicts", color="#DC2626", linewidth=2, marker="o", markersize=3)
        if ga_avg:
            ax1.plot(range(len(ga_avg)), ga_avg, label="GA Population Avg", color="#64748B", linestyle="--", linewidth=1.6)
        ax1.set_title(f"Genetic Algorithm (GA) — {self.grid_size}x{self.grid_size}", fontweight="bold")
        ax1.set_xlabel("Generation")
        ax1.set_ylabel("Conflicts (0 = Solved)")
        ax1.grid(True, linestyle="--", alpha=0.5)
        ax1.legend()

        # 2. MA Separate Plot (Best + Population Average)
        if ma_hist:
            ax2.plot(range(len(ma_hist)), ma_hist, label="MA Best Conflicts", color="#2563EB", linewidth=2, marker="o", markersize=3)
        if ma_avg:
            ax2.plot(range(len(ma_avg)), ma_avg, label="MA Population Avg", color="#64748B", linestyle="--", linewidth=1.6)
        ax2.set_title(f"Memetic Algorithm (MA) — {self.grid_size}x{self.grid_size}", fontweight="bold")
        ax2.set_xlabel("Generation")
        ax2.set_ylabel("Conflicts (0 = Solved)")
        ax2.grid(True, linestyle="--", alpha=0.5)
        ax2.legend()

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        def save_png():
            path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png")])
            if path:
                fig.savefig(path, dpi=200)
                messagebox.showinfo("Saved", f"Plot saved to {path}")

        tk.Button(win, text="💾 Save Plot as PNG", command=save_png, bg="#2563EB", fg="#FFFFFF", font=("Segoe UI", 9, "bold")).pack(pady=6)

    # Playback Methods
    def _show_frame(self, idx: int):
        if not self.frames:
            return
        idx = max(0, min(idx, len(self.frames) - 1))
        self.frame_idx = idx
        frame_data = self.frames[idx]
        self._render_board(frame_data["board"], frame_data.get("highlight"))
        self.step_label_var.set(f"Frame: {idx} / {len(self.frames) - 1} | {frame_data.get('label', '')}")

    def _first_frame(self):
        self._stop_play()
        self._show_frame(0)

    def _prev_frame(self):
        self._stop_play()
        self._show_frame(self.frame_idx - 1)

    def _next_frame(self):
        self._stop_play()
        self._show_frame(self.frame_idx + 1)

    def _last_frame(self):
        self._stop_play()
        self._show_frame(len(self.frames) - 1)

    def _toggle_play(self):
        if self.is_playing:
            self._stop_play()
        else:
            if not self.frames:
                return
            if self.frame_idx >= len(self.frames) - 1:
                self.frame_idx = 0
            self.is_playing = True
            self.play_btn.config(text="⏸ Pause", bg="#F59E0B")
            self._play_step()

    def _play_step(self):
        if not self.is_playing:
            return
        if self.frame_idx < len(self.frames) - 1:
            self._show_frame(self.frame_idx + 1)
            self.play_job = self.root.after(self.speed_var.get(), self._play_step)
        else:
            self._stop_play()

    def _stop_play(self):
        self.is_playing = False
        self.play_btn.config(text="▶ Play", bg="#10B981")
        if self.play_job is not None:
            self.root.after_cancel(self.play_job)
            self.play_job = None