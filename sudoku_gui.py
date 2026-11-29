"""
Interactive Tkinter GUI for the Sudoku Puzzle Solver (Backtracking & Cultural Algorithm).

Features:
  - Grid size customisation: 4x4 (2x2 boxes), 6x6 (2x3 boxes), and 9x9 (3x3 boxes)
  - Preset puzzle loader (Easy, Medium, Hard) + manual puzzle input + input validation
  - Algorithm selector: Backtracking (DFS / MRV) vs. Cultural Algorithm (CA)
  - Configurable CA hyperparameters (Population, Generations, Selection, Crossover,
    Mutation, Elitism, Belief Influence)
  - Step-by-step solution visualisation (Play/Pause, Step Back, Step Next, Jump End,
    Reset View, Speed slider) — clicking Play / Step Next / Jump End also auto-solves
    if you haven't pressed SOLVE PUZZLE yet!
  - Live performance metrics dashboard & generation fitness convergence chart
"""

from __future__ import annotations

import copy
import tkinter as tk
from tkinter import messagebox, ttk
from typing import List, Optional, Set, Tuple

from sudoku_core import (
    GRID_CONFIGS,
    PRESET_PUZZLES,
    BacktrackingResult,
    BacktrackingSudokuSolver,
    CulturalResult,
    CulturalSudokuSolver,
    count_conflicts,
    validate_puzzle,
)

# Color Palette (Clean Academic Indigo & Slate)
BG_APP = "#F4F6FA"
BG_CARD = "#FFFFFF"
PRIMARY = "#1B365D"
ACCENT = "#D97706"
TEAL = "#0F766E"
CORAL = "#C2410C"
TEXT_DARK = "#1E293B"
TEXT_MUTED = "#64748B"
CELL_GIVEN_BG = "#E8EEF7"
CELL_SOLVED_BG = "#ECFDF5"
CELL_ACTIVE_BG = "#FEF3C7"
CELL_BACKTRACK_BG = "#FEE2E2"
CELL_EMPTY_BG = "#FFFFFF"


class SudokuGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Intelligent Sudoku Solver — Backtracking & Cultural Algorithm")
        self.geometry("1180x780")
        self.minsize(1020, 680)
        self.configure(bg=BG_APP)

        # Input / Algorithm State
        self.grid_size = tk.IntVar(value=9)
        self.difficulty = tk.StringVar(value="Medium")
        self.algorithm = tk.StringVar(value="Backtracking")
        self.use_mrv = tk.BooleanVar(value=True)

        # CA Hyperparameters
        self.ca_pop_size = tk.IntVar(value=120)
        self.ca_max_gen = tk.IntVar(value=400)
        self.ca_selection = tk.StringVar(value="tournament")
        self.ca_crossover = tk.StringVar(value="uniform")
        self.ca_mutation = tk.StringVar(value="belief_guided")
        self.ca_survivor = tk.StringVar(value="elitism")
        self.ca_elitism = tk.DoubleVar(value=0.10)
        self.ca_influence = tk.DoubleVar(value=0.70)
        self.ca_belief_enabled = tk.BooleanVar(value=True)

        # Playback State
        self.speed_ms = tk.IntVar(value=45)
        self.initial_board: List[List[int]] = []
        self.display_board: List[List[int]] = []
        self.fixed_mask: List[List[bool]] = []
        self.cell_entries: List[List[tk.Entry]] = []

        self.bt_trace: List[Tuple[str, int, int, int]] = []
        self.ca_snapshots: List[Tuple[int, int, List[List[int]]]] = []
        self.current_step: int = 0
        self.is_playing: bool = False
        self.after_job: Optional[str] = None
        self.last_mode: str = ""
        self.has_solution_trace: bool = False
        self.last_best_hist: List[int] = []
        self.last_avg_hist: List[float] = []

        self._configure_styles()
        self._build_layout()
        self.load_preset()

    def _configure_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=BG_APP)
        style.configure("Card.TFrame", background=BG_CARD, relief="solid", borderwidth=1)
        style.configure("TLabel", background=BG_CARD, foreground=TEXT_DARK, font=("Segoe UI", 10))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=6)

    def _build_layout(self):
        # Top Header Bar
        header = tk.Frame(self, bg=PRIMARY, height=52)
        header.pack(fill="x", side="top")
        tk.Label(
            header,
            text="Sudoku Puzzle Solver — Backtracking & Cultural Algorithm",
            bg=PRIMARY,
            fg="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
            padx=18,
            pady=12,
        ).pack(side="left")
        tk.Label(
            header,
            text="Supports 4x4, 6x6 & 9x9 | Step-by-Step Visualisation & Performance Metrics",
            bg=PRIMARY,
            fg="#CBD5E1",
            font=("Segoe UI", 9),
            padx=18,
        ).pack(side="right")

        # Main 3-Column Body
        body = tk.Frame(self, bg=BG_APP, padx=14, pady=12)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=0, minsize=280)
        body.columnconfigure(1, weight=1, minsize=470)
        body.columnconfigure(2, weight=0, minsize=310)
        body.rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=BG_CARD, bd=1, relief="solid", padx=12, pady=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self._build_inputs_panel(left)

        center = tk.Frame(body, bg=BG_CARD, bd=1, relief="solid", padx=14, pady=10)
        center.grid(row=0, column=1, sticky="nsew", padx=(0, 10))
        self._build_grid_panel(center)

        right = tk.Frame(body, bg=BG_CARD, bd=1, relief="solid", padx=12, pady=10)
        right.grid(row=0, column=2, sticky="nsew")
        self._build_outputs_panel(right)

    def _build_inputs_panel(self, parent: tk.Frame):
        tk.Label(parent, text="1. Puzzle Input & Size", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))

        size_row = tk.Frame(parent, bg=BG_CARD)
        size_row.pack(fill="x", pady=2)
        tk.Label(size_row, text="Grid Size:", bg=BG_CARD, fg=TEXT_DARK).pack(side="left")
        for sz in (4, 6, 9):
            tk.Radiobutton(
                size_row,
                text=f"{sz}x{sz}",
                variable=self.grid_size,
                value=sz,
                bg=BG_CARD,
                command=self.load_preset,
            ).pack(side="left", padx=4)

        diff_row = tk.Frame(parent, bg=BG_CARD)
        diff_row.pack(fill="x", pady=4)
        tk.Label(diff_row, text="Preset:", bg=BG_CARD, fg=TEXT_DARK).pack(side="left")
        diff_cb = ttk.Combobox(diff_row, textvariable=self.difficulty, values=["Easy", "Medium", "Hard"], state="readonly", width=11)
        diff_cb.pack(side="left", padx=6)
        diff_cb.bind("<<ComboboxSelected>>", lambda _e: self.load_preset())

        btn_row = tk.Frame(parent, bg=BG_CARD)
        btn_row.pack(fill="x", pady=4)
        ttk.Button(btn_row, text="Load Preset", command=self.load_preset).pack(side="left", expand=True, fill="x", padx=(0, 3))
        ttk.Button(btn_row, text="Clear Grid", command=self.clear_grid).pack(side="left", expand=True, fill="x", padx=(3, 0))

        ttk.Button(parent, text="Validate Custom Input", command=self.validate_current_input).pack(fill="x", pady=(2, 8))

        ttk.Separator(parent, orient="horizontal").pack(fill="x", pady=6)

        tk.Label(parent, text="2. Solver Selection", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))
        for algo_name in ("Backtracking", "Cultural Algorithm"):
            tk.Radiobutton(
                parent,
                text=algo_name,
                variable=self.algorithm,
                value=algo_name,
                bg=BG_CARD,
                font=("Segoe UI", 10, "bold"),
                command=self._on_algorithm_changed,
            ).pack(anchor="w")

        # Backtracking options
        self.bt_frame = tk.LabelFrame(parent, text="Backtracking Options", bg=BG_CARD, fg=TEXT_MUTED, padx=8, pady=6)
        tk.Checkbutton(
            self.bt_frame,
            text="Use MRV Heuristic (Min Remaining Values)",
            variable=self.use_mrv,
            bg=BG_CARD,
            command=self._invalidate_trace,
        ).pack(anchor="w")

        # Cultural Algorithm options
        self.ca_frame = tk.LabelFrame(parent, text="Cultural Algorithm Parameters", bg=BG_CARD, fg=TEXT_MUTED, padx=8, pady=6)
        self._add_spin(self.ca_frame, "Population Size:", self.ca_pop_size, 20, 400, 10)
        self._add_spin(self.ca_frame, "Max Generations:", self.ca_max_gen, 50, 1500, 50)
        self._add_combo(self.ca_frame, "Parent Selection:", self.ca_selection, ["tournament", "rank", "truncation", "roulette"])
        self._add_combo(self.ca_frame, "Crossover:", self.ca_crossover, ["uniform", "single_point", "two_point"])
        self._add_combo(self.ca_frame, "Mutation:", self.ca_mutation, ["belief_guided", "swap", "inversion"])
        self._add_combo(self.ca_frame, "Survivors:", self.ca_survivor, ["elitism", "mu_plus_lambda", "generational"])
        self._add_spin(self.ca_frame, "Elitism Rate:", self.ca_elitism, 0.0, 0.4, 0.05)
        self._add_spin(self.ca_frame, "Belief Influence (β):", self.ca_influence, 0.0, 1.0, 0.1)
        tk.Checkbutton(
            self.ca_frame,
            text="Enable Belief Space (CA vs GA)",
            variable=self.ca_belief_enabled,
            bg=BG_CARD,
            command=self._invalidate_trace,
        ).pack(anchor="w", pady=(3, 0))

        self._toggle_param_frames()

        solve_btn = tk.Button(
            parent,
            text="SOLVE PUZZLE",
            bg=PRIMARY,
            fg="#FFFFFF",
            activebackground="#102542",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            pady=8,
            cursor="hand2",
            command=lambda: self.run_solver(auto_play=True),
        )
        solve_btn.pack(fill="x", side="bottom", pady=(10, 0))

    def _add_spin(self, parent, label, var, lo, hi, inc):
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill="x", pady=2)
        tk.Label(row, text=label, bg=BG_CARD, fg=TEXT_DARK, font=("Segoe UI", 9)).pack(side="left")
        tk.Spinbox(row, from_=lo, to=hi, increment=inc, textvariable=var, width=8, command=self._invalidate_trace).pack(side="right")

    def _add_combo(self, parent, label, var, values):
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill="x", pady=2)
        tk.Label(row, text=label, bg=BG_CARD, fg=TEXT_DARK, font=("Segoe UI", 9)).pack(side="left")
        cb = ttk.Combobox(row, textvariable=var, values=values, state="readonly", width=13)
        cb.pack(side="right")
        cb.bind("<<ComboboxSelected>>", lambda _e: self._invalidate_trace())

    def _on_algorithm_changed(self):
        self._invalidate_trace()
        self._toggle_param_frames()

    def _toggle_param_frames(self):
        if self.algorithm.get() == "Backtracking":
            self.ca_frame.pack_forget()
            self.bt_frame.pack(fill="x", pady=8)
        else:
            self.bt_frame.pack_forget()
            self.ca_frame.pack(fill="x", pady=8)

    def _invalidate_trace(self):
        self.stop_playback()
        self.has_solution_trace = False
        self.bt_trace = []
        self.ca_snapshots = []
        self.current_step = 0

    def _build_grid_panel(self, parent: tk.Frame):
        top_bar = tk.Frame(parent, bg=BG_CARD)
        top_bar.pack(fill="x", pady=(0, 8))
        tk.Label(top_bar, text="Interactive Sudoku Grid", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 11, "bold")).pack(side="left")
        self.step_label = tk.Label(top_bar, text="Ready — Click SOLVE or Play / Step Next", bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 9))
        self.step_label.pack(side="right")

        self.grid_container = tk.Frame(parent, bg=PRIMARY, padx=3, pady=3)
        self.grid_container.pack(expand=True)

        # Playback Controls
        ctrl = tk.Frame(parent, bg=BG_CARD, pady=8)
        ctrl.pack(fill="x", side="bottom")

        btn_bar = tk.Frame(ctrl, bg=BG_CARD)
        btn_bar.pack(fill="x", pady=(0, 6))
        for col in range(5):
            btn_bar.columnconfigure(col, weight=1, uniform="playback")
        self.btn_play = ttk.Button(btn_bar, text="Play", width=8, command=self.toggle_play)
        self.btn_play.grid(row=0, column=0, sticky="ew", padx=2)
        ttk.Button(btn_bar, text="Step Back", width=9, command=self.step_back).grid(row=0, column=1, sticky="ew", padx=2)
        ttk.Button(btn_bar, text="Step Next", width=9, command=self.step_forward).grid(row=0, column=2, sticky="ew", padx=2)
        ttk.Button(btn_bar, text="Jump End", width=9, command=self.jump_end).grid(row=0, column=3, sticky="ew", padx=2)
        ttk.Button(btn_bar, text="Clear", width=7, command=self.reset_playback).grid(row=0, column=4, sticky="ew", padx=2)

        spd_row = tk.Frame(ctrl, bg=BG_CARD)
        spd_row.pack(fill="x")
        tk.Label(spd_row, text="Animation Delay (ms):", bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 9)).pack(side="left")
        tk.Scale(spd_row, from_=5, to=400, orient="horizontal", variable=self.speed_ms, bg=BG_CARD, highlightthickness=0, length=240).pack(side="right", fill="x", expand=True, padx=(8, 0))

    def _build_outputs_panel(self, parent: tk.Frame):
        tk.Label(parent, text="3. Performance Metrics", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))

        metrics_grid = tk.Frame(parent, bg=BG_CARD)
        metrics_grid.pack(fill="x", pady=(0, 10))
        metrics_grid.columnconfigure(0, weight=1)
        metrics_grid.columnconfigure(1, weight=1)

        self.metric_vars = {
            "status": tk.StringVar(value="Idle"),
            "iters": tk.StringVar(value="—"),
            "secondary": tk.StringVar(value="—"),
            "conflicts": tk.StringVar(value="—"),
            "time": tk.StringVar(value="—"),
            "grid": tk.StringVar(value="9x9"),
        }
        cards = [
            ("Status", "status", 0, 0),
            ("Grid Size", "grid", 0, 1),
            ("Iterations / Gens", "iters", 1, 0),
            ("Backtracks / Evals", "secondary", 1, 1),
            ("Final Conflicts", "conflicts", 2, 0),
            ("Elapsed Time", "time", 2, 1),
        ]
        for title, key, r, c in cards:
            card = tk.Frame(metrics_grid, bg=BG_APP, bd=1, relief="solid", padx=8, pady=6)
            card.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)
            tk.Label(card, text=title, bg=BG_APP, fg=TEXT_MUTED, font=("Segoe UI", 8)).pack(anchor="w")
            tk.Label(card, textvariable=self.metric_vars[key], bg=BG_APP, fg=PRIMARY, font=("Segoe UI", 12, "bold")).pack(anchor="w")

        ttk.Separator(parent, orient="horizontal").pack(fill="x", pady=6)
        tk.Label(parent, text="CA Convergence Curve (Conflicts vs. Gen)", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 4))

        self.plot_canvas = tk.Canvas(parent, width=280, height=220, bg="#FAFBFD", bd=1, relief="solid", highlightthickness=0)
        self.plot_canvas.pack(fill="x", pady=4)
        self._draw_empty_plot()

        leg = tk.Frame(parent, bg=BG_CARD)
        leg.pack(fill="x", pady=(4, 8))
        tk.Label(leg, text="■ Best Fitness", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 10))
        tk.Label(leg, text="■ Avg Population", bg=BG_CARD, fg=ACCENT, font=("Segoe UI", 8, "bold")).pack(side="left")

        tk.Label(parent, text="Solver Log", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(4, 2))
        self.log_text = tk.Text(parent, height=7, width=32, bg="#F8FAFC", fg=TEXT_DARK, font=("Consolas", 8), relief="solid", bd=1)
        self.log_text.pack(fill="both", expand=True)

    # -----------------------------------------------------------------------
    # Grid Rendering & Input Handling
    # -----------------------------------------------------------------------

    def _rebuild_grid_widgets(self, n: int):
        for w in self.grid_container.winfo_children():
            w.destroy()

        box_r, box_c = GRID_CONFIGS[n]
        self.cell_entries = [[None] * n for _ in range(n)]
        font_sz = 20 if n == 4 else (16 if n == 6 else 13)
        cell_w = 3 if n <= 6 else 2

        for br in range(0, n, box_r):
            for bc in range(0, n, box_c):
                box_frame = tk.Frame(self.grid_container, bg=PRIMARY, padx=1, pady=1)
                box_frame.grid(row=br // box_r, column=bc // box_c, padx=2, pady=2)
                for dr in range(box_r):
                    for dc in range(box_c):
                        r, c = br + dr, bc + dc
                        entry = tk.Entry(
                            box_frame,
                            width=cell_w,
                            justify="center",
                            font=("Segoe UI", font_sz, "bold"),
                            bd=1,
                            relief="solid",
                            bg=CELL_EMPTY_BG,
                            fg=TEXT_DARK,
                        )
                        entry.grid(row=dr, column=dc, padx=1, pady=1, ipady=4 if n == 9 else 8)
                        entry.bind("<KeyRelease>", lambda _e: self._invalidate_trace())
                        self.cell_entries[r][c] = entry

    def load_preset(self):
        self._invalidate_trace()
        n = self.grid_size.get()
        diff = self.difficulty.get()
        puz = copy.deepcopy(PRESET_PUZZLES[n][diff])
        self._rebuild_grid_widgets(n)
        self.initial_board = puz
        self.display_board = copy.deepcopy(puz)
        self.fixed_mask = [[puz[r][c] != 0 for c in range(n)] for r in range(n)]
        self._render_board(puz)
        self.metric_vars["grid"].set(f"{n}x{n}")
        self.metric_vars["status"].set("Ready")
        self.metric_vars["iters"].set("—")
        self.metric_vars["secondary"].set("—")
        self.metric_vars["conflicts"].set("—")
        self.metric_vars["time"].set("—")
        self.step_label.config(text=f"Loaded {n}x{n} {diff} — Click SOLVE or Play / Step Next")
        self._log(f"Loaded {n}x{n} {diff} preset puzzle.")

    def clear_grid(self):
        self._invalidate_trace()
        n = self.grid_size.get()
        empty = [[0] * n for _ in range(n)]
        self._rebuild_grid_widgets(n)
        self.initial_board = empty
        self.display_board = copy.deepcopy(empty)
        self.fixed_mask = [[False] * n for _ in range(n)]
        self._render_board(empty)
        self.metric_vars["status"].set("Cleared")
        self.step_label.config(text="Empty grid — type digits 1..N to enter a custom puzzle")

    def _read_grid_from_ui(self) -> Optional[List[List[int]]]:
        n = self.grid_size.get()
        board = [[0] * n for _ in range(n)]
        for r in range(n):
            for c in range(n):
                raw = self.cell_entries[r][c].get().strip()
                if raw == "" or raw == "0":
                    board[r][c] = 0
                else:
                    try:
                        val = int(raw)
                    except ValueError:
                        messagebox.showerror("Invalid Input", f"Cell ({r + 1}, {c + 1}) contains '{raw}'. Enter an integer 1..{n}.")
                        return None
                    if val < 1 or val > n:
                        messagebox.showerror("Out of Range", f"Cell ({r + 1}, {c + 1}) must be between 1 and {n}.")
                        return None
                    board[r][c] = val
        return board

    def validate_current_input(self):
        board = self._read_grid_from_ui()
        if board is None:
            return
        ok, msg = validate_puzzle(board)
        if ok:
            messagebox.showinfo("Validation Passed", msg)
        else:
            messagebox.showwarning("Validation Failed", msg)

    def _render_board(
        self,
        board: List[List[int]],
        highlight: Optional[Tuple[int, int, str]] = None,
        changed_cells: Optional[Set[Tuple[int, int]]] = None,
    ):
        n = len(board)
        for r in range(n):
            for c in range(n):
                entry = self.cell_entries[r][c]
                entry.delete(0, tk.END)
                v = board[r][c]
                if v != 0:
                    entry.insert(0, str(v))
                if self.fixed_mask[r][c]:
                    entry.config(bg=CELL_GIVEN_BG, fg=PRIMARY)
                elif changed_cells and (r, c) in changed_cells:
                    entry.config(bg=CELL_ACTIVE_BG, fg=ACCENT)
                elif v != 0:
                    entry.config(bg=CELL_SOLVED_BG, fg=TEAL)
                else:
                    entry.config(bg=CELL_EMPTY_BG, fg=TEXT_DARK)
        if highlight is not None:
            hr, hc, kind = highlight
            bg = CELL_ACTIVE_BG if kind == "place" else CELL_BACKTRACK_BG
            fg = ACCENT if kind == "place" else CORAL
            self.cell_entries[hr][hc].config(bg=bg, fg=fg)

    # -----------------------------------------------------------------------
    # Solver Execution & Visualization
    # -----------------------------------------------------------------------

    def run_solver(self, auto_play: bool = True) -> bool:
        """Run the selected solver, store its step trace, and optionally start playback."""
        self.stop_playback()
        board = self._read_grid_from_ui()
        if board is None:
            return False
        ok, msg = validate_puzzle(board)
        if not ok:
            messagebox.showerror("Invalid Puzzle", msg)
            return False

        n = len(board)
        self.initial_board = copy.deepcopy(board)
        self.display_board = copy.deepcopy(board)
        self.fixed_mask = [[board[r][c] != 0 for c in range(n)] for r in range(n)]

        algo = self.algorithm.get()
        self.last_mode = algo
        self.bt_trace = []
        self.ca_snapshots = []
        self.current_step = 0
        self.has_solution_trace = False

        self.metric_vars["status"].set("Solving...")
        self.step_label.config(text=f"Running {algo}...")
        self.update_idletasks()

        if algo == "Backtracking":
            solver = BacktrackingSudokuSolver(use_mrv=self.use_mrv.get(), record_trace=True, max_trace_steps=6000)
            res: BacktrackingResult = solver.solve(board)
            self.bt_trace = res.trace
            self.has_solution_trace = True
            self.metric_vars["status"].set("Solved" if res.solved else "Unsolvable")
            self.metric_vars["iters"].set(str(res.iterations))
            self.metric_vars["secondary"].set(f"{res.backtracks} bt")
            self.metric_vars["conflicts"].set(str(count_conflicts(res.solution)))
            self.metric_vars["time"].set(f"{res.elapsed_ms:.2f} ms")
            self._draw_empty_plot("Backtracking (No Generation Curve)")
            self._log(
                f"[Backtracking MRV={self.use_mrv.get()}] solved={res.solved}, "
                f"iters={res.iterations}, backtracks={res.backtracks}, {res.elapsed_ms:.2f} ms"
            )
            self._apply_step_index(0)
        else:
            max_g = self.ca_max_gen.get()
            solver = CulturalSudokuSolver(
                pop_size=self.ca_pop_size.get(),
                max_generations=max_g,
                parent_selection=self.ca_selection.get(),
                crossover_method=self.ca_crossover.get(),
                mutation_method=self.ca_mutation.get(),
                survivor_selection=self.ca_survivor.get(),
                elitism_rate=self.ca_elitism.get(),
                influence_rate=self.ca_influence.get(),
                belief_enabled=self.ca_belief_enabled.get(),
                record_trace=True,
                trace_stride=max(1, max_g // 200),
            )
            res: CulturalResult = solver.solve(board)
            # Prepend the initial puzzle as snapshot 0 so Play/Step always animates from start
            self.ca_snapshots = [(-1, count_conflicts(board), copy.deepcopy(board))] + res.trace_snapshots
            self.has_solution_trace = True
            self.last_best_hist = res.best_fitness_history
            self.last_avg_hist = res.avg_fitness_history
            self.metric_vars["status"].set("Solved" if res.solved else f"Best ({res.final_conflicts} conf)")
            self.metric_vars["iters"].set(f"{res.generations} gen")
            self.metric_vars["secondary"].set(f"{res.evaluations} eval")
            self.metric_vars["conflicts"].set(str(res.final_conflicts))
            self.metric_vars["time"].set(f"{res.elapsed_ms:.1f} ms")
            self._draw_fitness_plot(res.best_fitness_history, res.avg_fitness_history)
            self._log(
                f"[CA belief={self.ca_belief_enabled.get()}] solved={res.solved}, "
                f"gens={res.generations}, conflicts={res.final_conflicts}, {res.elapsed_ms:.1f} ms"
            )
            self._apply_step_index(0)

        if auto_play and self._max_step_index() > 0:
            self.start_playback()
        return True

    def _ensure_solved(self) -> bool:
        """If the user clicks Play / Step Next / Jump End before SOLVE, solve automatically."""
        if not self.has_solution_trace:
            return self.run_solver(auto_play=False)
        return True

    # -----------------------------------------------------------------------
    # Step-by-Step Playback Controls
    # -----------------------------------------------------------------------

    def _max_step_index(self) -> int:
        if self.last_mode == "Backtracking":
            return len(self.bt_trace)
        if self.last_mode == "Cultural Algorithm":
            return max(0, len(self.ca_snapshots) - 1)
        return 0

    def _apply_step_index(self, idx: int):
        max_idx = self._max_step_index()
        idx = max(0, min(idx, max_idx))
        self.current_step = idx

        if self.last_mode == "Backtracking":
            board = copy.deepcopy(self.initial_board)
            last_hl = None
            for k in range(idx):
                action, r, c, val = self.bt_trace[k]
                board[r][c] = val
                if k == idx - 1:
                    last_hl = (r, c, action)
            self.display_board = board
            self._render_board(board, highlight=last_hl)
            self.step_label.config(text=f"Backtracking Step {idx} / {max_idx}")
        elif self.last_mode == "Cultural Algorithm" and self.ca_snapshots:
            gen, conf, snap_board = self.ca_snapshots[idx]
            changed: Set[Tuple[int, int]] = set()
            if idx > 0:
                prev_board = self.ca_snapshots[idx - 1][2]
                n = len(snap_board)
                for r in range(n):
                    for c in range(n):
                        if not self.fixed_mask[r][c] and snap_board[r][c] != prev_board[r][c]:
                            changed.add((r, c))
            self.display_board = snap_board
            self._render_board(snap_board, changed_cells=changed if idx < max_idx else None)
            if gen < 0:
                self.step_label.config(text=f"Initial Puzzle (Step 0 / {max_idx})")
            else:
                self.step_label.config(text=f"CA Step {idx}/{max_idx} — Gen {gen}, Conflicts: {conf}")

    def step_forward(self):
        self.stop_playback()
        if not self._ensure_solved():
            return
        if self.current_step < self._max_step_index():
            self._apply_step_index(self.current_step + 1)

    def step_back(self):
        self.stop_playback()
        if not self.has_solution_trace:
            self.step_label.config(text="Nothing to step back — click SOLVE or Play first")
            return
        if self.current_step > 0:
            self._apply_step_index(self.current_step - 1)

    def jump_end(self):
        self.stop_playback()
        if not self._ensure_solved():
            return
        self._apply_step_index(self._max_step_index())

    def reset_playback(self):
        self.stop_playback()
        if self.has_solution_trace:
            self._apply_step_index(0)
        else:
            self.current_step = 0
            self._render_board(self.initial_board)
            self.step_label.config(text="Reset to initial puzzle")

    def toggle_play(self):
        if self.is_playing:
            self.stop_playback()
            return
        if not self._ensure_solved():
            return
        if self._max_step_index() == 0:
            return
        if self.current_step >= self._max_step_index():
            self._apply_step_index(0)
        self.start_playback()

    def start_playback(self):
        self.is_playing = True
        self.btn_play.config(text="Pause")
        self._animate_tick()

    def stop_playback(self):
        self.is_playing = False
        if self.after_job is not None:
            try:
                self.after_cancel(self.after_job)
            except tk.TclError:
                pass
            self.after_job = None
        if hasattr(self, "btn_play"):
            self.btn_play.config(text="Play")

    def _animate_tick(self):
        if not self.is_playing:
            return
        if self.current_step < self._max_step_index():
            self._apply_step_index(self.current_step + 1)
            self.after_job = self.after(max(5, self.speed_ms.get()), self._animate_tick)
        else:
            self.stop_playback()

    # -----------------------------------------------------------------------
    # Embedded Live Fitness Plot (Pure Tkinter Canvas)
    # -----------------------------------------------------------------------

    def _draw_empty_plot(self, msg: str = "Run Cultural Algorithm to plot convergence"):
        c = self.plot_canvas
        c.delete("all")
        c.create_text(140, 110, text=msg, fill=TEXT_MUTED, font=("Segoe UI", 9), width=230, justify="center")

    def _draw_fitness_plot(self, best_hist: List[int], avg_hist: List[float]):
        c = self.plot_canvas
        c.delete("all")
        if len(best_hist) < 2:
            self._draw_empty_plot("Solved at Generation 0 (0 Conflicts)")
            return

        w, h = 280, 220
        pad_l, pad_r, pad_t, pad_b = 34, 14, 16, 26
        pw, ph = w - pad_l - pad_r, h - pad_t - pad_b

        max_y = max(max(avg_hist), max(best_hist), 1.0)
        max_x = len(best_hist) - 1

        c.create_line(pad_l, pad_t, pad_l, h - pad_b, fill="#94A3B8")
        c.create_line(pad_l, h - pad_b, w - pad_r, h - pad_b, fill="#94A3B8")
        for frac in (0.0, 0.5, 1.0):
            yy = h - pad_b - frac * ph
            c.create_line(pad_l, yy, w - pad_r, yy, fill="#E2E8F0", dash=(2, 2))
            c.create_text(pad_l - 4, yy, text=f"{int(round(frac * max_y))}", anchor="e", fill=TEXT_MUTED, font=("Segoe UI", 7))
        c.create_text(pad_l, h - 8, text="0", fill=TEXT_MUTED, font=("Segoe UI", 7))
        c.create_text(w - pad_r, h - 8, text=f"Gen {max_x}", anchor="e", fill=TEXT_MUTED, font=("Segoe UI", 7))

        def to_xy(g, val):
            x = pad_l + (g / max_x) * pw
            y = h - pad_b - (val / max_y) * ph
            return x, y

        pts_avg = []
        for g, val in enumerate(avg_hist):
            pts_avg.extend(to_xy(g, val))
        if len(pts_avg) >= 4:
            c.create_line(*pts_avg, fill=ACCENT, width=1.5)

        pts_best = []
        for g, val in enumerate(best_hist):
            pts_best.extend(to_xy(g, val))
        if len(pts_best) >= 4:
            c.create_line(*pts_best, fill=PRIMARY, width=2.2)

    def _log(self, msg: str):
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)


if __name__ == "__main__":
    app = SudokuGUI()
    app.mainloop()