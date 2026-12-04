"""
sudoku_gui.py
Interactive Tkinter GUI for the Sudoku Puzzle Solver.

Features:
  - Tab 1 (Play & Solve):
      * 2 Play Modes:
          1. Play Yourself (Human) — locked givens, live conflict highlight, timer, Hint, Check Solution, Reset
          2. Solve with Machine (AI) — Backtracking (DFS/MRV) & Cultural Algorithm (CA) with step-by-step playback
      * Grid customisation (4x4, 6x6, 9x9), preset loader, manual input, validation
      * Performance metrics dashboard & live CA convergence curve
  - Tab 2 (Dataset & Verification):
      * Generate a simple multi-size Sudoku dataset (4x4, 6x6, 9x9)
      * Run automated verification tests (valid input, clues preserved, valid solution, solver verified)
      * Load any dataset puzzle directly into the Play & Solve board or export to JSON
  - Tab 3 (Algorithm Comparison):
      * Benchmark Backtracking (Standard DFS), Backtracking (MRV), and Cultural Algorithm (CA)
        on either the current puzzle or the entire generated dataset
      * Side-by-side metrics table + visual Time (ms) & Performance bar charts
"""

from __future__ import annotations

import copy
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional, Set, Tuple

from Algorithms.backtracking_solver import BacktrackingResult, BacktrackingSudokuSolver
from Algorithms.cultural_solver import CulturalResult, CulturalSudokuSolver
from sudoku_utils import (
    GRID_CONFIGS,
    PRESET_PUZZLES,
    DatasetItem,
    count_conflicts,
    find_conflict_cells,
    generate_simple_dataset,
    is_valid_solution,
    save_dataset_json,
    validate_puzzle,
    verify_dataset,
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
CELL_CONFLICT_BG = "#FECACA"
CELL_EMPTY_BG = "#FFFFFF"


class SudokuGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Intelligent Sudoku Solver — Human Play, AI Solvers, Dataset & Comparison")
        self.geometry("1220x820")
        self.minsize(1060, 700)
        self.configure(bg=BG_APP)

        # Play Mode & Puzzle State
        self.play_mode = tk.StringVar(value="Machine")  # "Human" | "Machine"
        self.grid_size = tk.IntVar(value=9)
        self.difficulty = tk.StringVar(value="Medium")
        self.algorithm = tk.StringVar(value="Backtracking")
        self.use_mrv = tk.BooleanVar(value=True)

        # CA Hyperparameters
        self.ca_pop_size = tk.IntVar(value=120)
        self.ca_max_gen = tk.IntVar(value=350)
        self.ca_selection = tk.StringVar(value="tournament")
        self.ca_crossover = tk.StringVar(value="uniform")
        self.ca_mutation = tk.StringVar(value="belief_guided")
        self.ca_survivor = tk.StringVar(value="elitism")
        self.ca_elitism = tk.DoubleVar(value=0.10)
        self.ca_influence = tk.DoubleVar(value=0.70)
        self.ca_belief_enabled = tk.BooleanVar(value=True)

        # Human Mode State
        self.human_start_time: Optional[float] = None
        self.human_timer_job: Optional[str] = None
        self.human_timer_var = tk.StringVar(value="00:00")
        self.human_progress_var = tk.StringVar(value="0 / 0 cells")
        self.human_conflicts_var = tk.StringVar(value="0")
        self.human_solution_cache: Optional[List[List[int]]] = None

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

        # Dataset State
        self.dataset_seed = tk.IntVar(value=42)
        self.dataset_per_diff = tk.IntVar(value=1)
        self.dataset_items: List[DatasetItem] = []

        # Comparison State
        self.comp_scope = tk.StringVar(value="Current Puzzle")

        self._configure_styles()
        self._build_layout()
        self.load_preset()
        self.generate_dataset_action(silent=True)

    def _configure_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=BG_APP)
        style.configure("Card.TFrame", background=BG_CARD, relief="solid", borderwidth=1)
        style.configure("TLabel", background=BG_CARD, foreground=TEXT_DARK, font=("Segoe UI", 10))
        style.configure("TNotebook", background=BG_APP)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=[14, 6])

    def _build_layout(self):
        # Top Header Bar
        header = tk.Frame(self, bg=PRIMARY, height=52)
        header.pack(fill="x", side="top")
        tk.Label(
            header,
            text="Sudoku Puzzle Solver — Play, AI Solvers, Dataset Tests & Comparison",
            bg=PRIMARY,
            fg="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
            padx=18,
            pady=12,
        ).pack(side="left")
        tk.Label(
            header,
            text="Backtracking (DFS / MRV) & Cultural Algorithm | 4x4, 6x6, 9x9",
            bg=PRIMARY,
            fg="#CBD5E1",
            font=("Segoe UI", 9),
            padx=18,
        ).pack(side="right")

        # Main Notebook
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_play = tk.Frame(self.notebook, bg=BG_APP)
        self.tab_dataset = tk.Frame(self.notebook, bg=BG_APP)
        self.tab_compare = tk.Frame(self.notebook, bg=BG_APP)

        self.notebook.add(self.tab_play, text="1. Play & Solve")
        self.notebook.add(self.tab_dataset, text="2. Dataset & Verification")
        self.notebook.add(self.tab_compare, text="3. Algorithm Comparison")

        self._build_play_tab(self.tab_play)
        self._build_dataset_tab(self.tab_dataset)
        self._build_compare_tab(self.tab_compare)

    # =======================================================================
    # TAB 1: PLAY & SOLVE (Human Mode + Machine Mode)
    # =======================================================================

    def _build_play_tab(self, parent: tk.Frame):
        body = tk.Frame(parent, bg=BG_APP, padx=6, pady=6)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=0, minsize=295)
        body.columnconfigure(1, weight=1, minsize=470)
        body.columnconfigure(2, weight=0, minsize=315)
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
        # Play Mode Selector (2 options: Human vs Machine)
        tk.Label(parent, text="1. Choose Play Mode", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 4))
        mode_box = tk.Frame(parent, bg=BG_APP, bd=1, relief="solid", padx=8, pady=6)
        mode_box.pack(fill="x", pady=(0, 8))
        tk.Radiobutton(
            mode_box,
            text="Play Yourself (Human Solve)",
            variable=self.play_mode,
            value="Human",
            bg=BG_APP,
            fg=TEAL,
            font=("Segoe UI", 10, "bold"),
            command=self._on_play_mode_changed,
        ).pack(anchor="w")
        tk.Radiobutton(
            mode_box,
            text="Solve with Machine (AI Solver)",
            variable=self.play_mode,
            value="Machine",
            bg=BG_APP,
            fg=PRIMARY,
            font=("Segoe UI", 10, "bold"),
            command=self._on_play_mode_changed,
        ).pack(anchor="w")

        ttk.Separator(parent, orient="horizontal").pack(fill="x", pady=5)

        # Puzzle Size & Presets
        tk.Label(parent, text="2. Puzzle Input & Size", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 4))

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
        ttk.Button(parent, text="Validate Custom Input", command=self.validate_current_input).pack(fill="x", pady=(2, 6))

        ttk.Separator(parent, orient="horizontal").pack(fill="x", pady=5)

        # Dynamic Mode Container (swaps between Human controls and Machine controls)
        self.mode_controls_container = tk.Frame(parent, bg=BG_CARD)
        self.mode_controls_container.pack(fill="both", expand=True)

        # --- Human Controls Frame ---
        self.human_controls_frame = tk.Frame(self.mode_controls_container, bg=BG_CARD)
        tk.Label(self.human_controls_frame, text="3. Human Play Controls", bg=BG_CARD, fg=TEAL, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))
        tk.Label(
            self.human_controls_frame,
            text="Type digits 1..N into empty cells.\nGiven clues are locked. Conflicts highlight in red.",
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9),
            justify="left",
        ).pack(anchor="w", pady=(0, 8))

        stats_box = tk.Frame(self.human_controls_frame, bg=BG_APP, bd=1, relief="solid", padx=8, pady=6)
        stats_box.pack(fill="x", pady=(0, 8))
        for lbl, var in [("Timer:", self.human_timer_var), ("Filled:", self.human_progress_var), ("Conflicts:", self.human_conflicts_var)]:
            r = tk.Frame(stats_box, bg=BG_APP)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=lbl, bg=BG_APP, fg=TEXT_MUTED, font=("Segoe UI", 9)).pack(side="left")
            tk.Label(r, textvariable=var, bg=BG_APP, fg=PRIMARY, font=("Segoe UI", 10, "bold")).pack(side="right")

        tk.Button(
            self.human_controls_frame,
            text="CHECK MY SOLUTION",
            bg=TEAL,
            fg="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            pady=7,
            cursor="hand2",
            command=self.human_check_solution,
        ).pack(fill="x", pady=3)
        ttk.Button(self.human_controls_frame, text="Give Me a Hint", command=self.human_give_hint).pack(fill="x", pady=3)
        ttk.Button(self.human_controls_frame, text="Reset My Moves", command=self.human_reset_moves).pack(fill="x", pady=3)
        ttk.Button(self.human_controls_frame, text="Reveal Full Solution", command=self.human_reveal_solution).pack(fill="x", pady=3)

        # --- Machine Controls Frame ---
        self.machine_controls_frame = tk.Frame(self.mode_controls_container, bg=BG_CARD)
        tk.Label(self.machine_controls_frame, text="3. AI Solver Selection", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 4))
        for algo_name in ("Backtracking", "Cultural Algorithm"):
            tk.Radiobutton(
                self.machine_controls_frame,
                text=algo_name,
                variable=self.algorithm,
                value=algo_name,
                bg=BG_CARD,
                font=("Segoe UI", 10, "bold"),
                command=self._on_algorithm_changed,
            ).pack(anchor="w")

        self.bt_frame = tk.LabelFrame(self.machine_controls_frame, text="Backtracking Options", bg=BG_CARD, fg=TEXT_MUTED, padx=8, pady=6)
        tk.Checkbutton(
            self.bt_frame,
            text="Use MRV Heuristic (Min Remaining Values)",
            variable=self.use_mrv,
            bg=BG_CARD,
            command=self._invalidate_trace,
        ).pack(anchor="w")

        self.ca_frame = tk.LabelFrame(self.machine_controls_frame, text="Cultural Algorithm Parameters", bg=BG_CARD, fg=TEXT_MUTED, padx=8, pady=5)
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
        ).pack(anchor="w", pady=(2, 0))

        self.solve_btn = tk.Button(
            self.machine_controls_frame,
            text="SOLVE PUZZLE (AI)",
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
        self.solve_btn.pack(fill="x", side="bottom", pady=(8, 0))

        self._toggle_param_frames()
        self._on_play_mode_changed()

    def _add_spin(self, parent, label, var, lo, hi, inc):
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill="x", pady=1)
        tk.Label(row, text=label, bg=BG_CARD, fg=TEXT_DARK, font=("Segoe UI", 9)).pack(side="left")
        tk.Spinbox(row, from_=lo, to=hi, increment=inc, textvariable=var, width=8, command=self._invalidate_trace).pack(side="right")

    def _add_combo(self, parent, label, var, values):
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill="x", pady=1)
        tk.Label(row, text=label, bg=BG_CARD, fg=TEXT_DARK, font=("Segoe UI", 9)).pack(side="left")
        cb = ttk.Combobox(row, textvariable=var, values=values, state="readonly", width=13)
        cb.pack(side="right")
        cb.bind("<<ComboboxSelected>>", lambda _e: self._invalidate_trace())

    def _on_play_mode_changed(self):
        self.stop_playback()
        mode = self.play_mode.get()
        if mode == "Human":
            self.machine_controls_frame.pack_forget()
            self.human_controls_frame.pack(fill="both", expand=True)
            if hasattr(self, "playback_ctrl_frame"):
                self.playback_ctrl_frame.pack_forget()
            self._start_human_session()
        else:
            self.human_controls_frame.pack_forget()
            self.machine_controls_frame.pack(fill="both", expand=True)
            if hasattr(self, "playback_ctrl_frame"):
                self.playback_ctrl_frame.pack(fill="x", side="bottom")
            self._stop_human_timer()
            self._set_cells_editable_for_machine()
            if hasattr(self, "step_label"):
                self.step_label.config(text="Machine Mode — Click SOLVE PUZZLE or Play / Step Next")

    def _on_algorithm_changed(self):
        self._invalidate_trace()
        self._toggle_param_frames()

    def _toggle_param_frames(self):
        if self.algorithm.get() == "Backtracking":
            self.ca_frame.pack_forget()
            self.bt_frame.pack(fill="x", pady=6)
        else:
            self.bt_frame.pack_forget()
            self.ca_frame.pack(fill="x", pady=6)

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
        self.step_label = tk.Label(top_bar, text="Ready", bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 9))
        self.step_label.pack(side="right")

        self.grid_container = tk.Frame(parent, bg=PRIMARY, padx=3, pady=3)
        self.grid_container.pack(expand=True)

        # Playback Controls (shown in Machine mode)
        self.playback_ctrl_frame = tk.Frame(parent, bg=BG_CARD, pady=8)
        self.playback_ctrl_frame.pack(fill="x", side="bottom")

        btn_bar = tk.Frame(self.playback_ctrl_frame, bg=BG_CARD)
        btn_bar.pack(fill="x", pady=(0, 6))
        for col in range(5):
            btn_bar.columnconfigure(col, weight=1, uniform="playback")
        self.btn_play = ttk.Button(btn_bar, text="Play", width=8, command=self.toggle_play)
        self.btn_play.grid(row=0, column=0, sticky="ew", padx=2)
        ttk.Button(btn_bar, text="Step Back", width=9, command=self.step_back).grid(row=0, column=1, sticky="ew", padx=2)
        ttk.Button(btn_bar, text="Step Next", width=9, command=self.step_forward).grid(row=0, column=2, sticky="ew", padx=2)
        ttk.Button(btn_bar, text="Jump End", width=9, command=self.jump_end).grid(row=0, column=3, sticky="ew", padx=2)
        ttk.Button(btn_bar, text="Reset", width=7, command=self.reset_playback).grid(row=0, column=4, sticky="ew", padx=2)

        spd_row = tk.Frame(self.playback_ctrl_frame, bg=BG_CARD)
        spd_row.pack(fill="x")
        tk.Label(spd_row, text="Animation Delay (ms):", bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 9)).pack(side="left")
        tk.Scale(spd_row, from_=5, to=400, orient="horizontal", variable=self.speed_ms, bg=BG_CARD, highlightthickness=0, length=240).pack(side="right", fill="x", expand=True, padx=(8, 0))

    def _build_outputs_panel(self, parent: tk.Frame):
        tk.Label(parent, text="Performance Metrics", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))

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
            tk.Label(card, textvariable=self.metric_vars[key], bg=BG_APP, fg=PRIMARY, font=("Segoe UI", 11, "bold")).pack(anchor="w")

        ttk.Separator(parent, orient="horizontal").pack(fill="x", pady=6)
        tk.Label(parent, text="CA Convergence Curve (Conflicts vs. Gen)", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 4))

        self.plot_canvas = tk.Canvas(parent, width=285, height=210, bg="#FAFBFD", bd=1, relief="solid", highlightthickness=0)
        self.plot_canvas.pack(fill="x", pady=4)
        self._draw_empty_plot()

        leg = tk.Frame(parent, bg=BG_CARD)
        leg.pack(fill="x", pady=(4, 8))
        tk.Label(leg, text="■ Best Fitness", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 10))
        tk.Label(leg, text="■ Avg Population", bg=BG_CARD, fg=ACCENT, font=("Segoe UI", 8, "bold")).pack(side="left")

        tk.Label(parent, text="Activity Log", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(4, 2))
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
                            readonlybackground=CELL_GIVEN_BG,
                        )
                        entry.grid(row=dr, column=dc, padx=1, pady=1, ipady=4 if n == 9 else 8)
                        entry.bind("<KeyRelease>", self._on_cell_key_release)
                        self.cell_entries[r][c] = entry

    def _on_cell_key_release(self, _event=None):
        if self.play_mode.get() == "Human":
            self._update_human_live_feedback()
        else:
            self._invalidate_trace()

    def load_board_into_ui(self, puz: List[List[int]], label: str):
        self._invalidate_trace()
        n = len(puz)
        self.grid_size.set(n)
        self._rebuild_grid_widgets(n)
        self.initial_board = copy.deepcopy(puz)
        self.display_board = copy.deepcopy(puz)
        self.fixed_mask = [[puz[r][c] != 0 for c in range(n)] for r in range(n)]
        self.human_solution_cache = None
        self._render_board(puz)
        self.metric_vars["grid"].set(f"{n}x{n}")
        self.metric_vars["status"].set("Ready")
        self.metric_vars["iters"].set("—")
        self.metric_vars["secondary"].set("—")
        self.metric_vars["conflicts"].set("—")
        self.metric_vars["time"].set("—")
        self._log(f"Loaded {label}.")
        if self.play_mode.get() == "Human":
            self._start_human_session()
        else:
            self.step_label.config(text=f"Loaded {label} — Click SOLVE PUZZLE or Play")

    def load_preset(self):
        n = self.grid_size.get()
        diff = self.difficulty.get()
        puz = copy.deepcopy(PRESET_PUZZLES[n][diff])
        self.load_board_into_ui(puz, f"{n}x{n} {diff} preset")

    def clear_grid(self):
        n = self.grid_size.get()
        empty = [[0] * n for _ in range(n)]
        self.load_board_into_ui(empty, f"empty {n}x{n} grid")
        self.metric_vars["status"].set("Cleared")
        self.step_label.config(text="Empty grid — type digits 1..N to enter a custom puzzle")

    def _read_grid_from_ui(self, silent: bool = False) -> Optional[List[List[int]]]:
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
                        if not silent:
                            messagebox.showerror("Invalid Input", f"Cell ({r + 1}, {c + 1}) contains '{raw}'. Enter 1..{n}.")
                        return None
                    if val < 1 or val > n:
                        if not silent:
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
        conflict_cells: Optional[Set[Tuple[int, int]]] = None,
    ):
        n = len(board)
        is_human = self.play_mode.get() == "Human"
        for r in range(n):
            for c in range(n):
                entry = self.cell_entries[r][c]
                entry.config(state="normal")
                entry.delete(0, tk.END)
                v = board[r][c]
                if v != 0:
                    entry.insert(0, str(v))
                if self.fixed_mask[r][c]:
                    entry.config(bg=CELL_GIVEN_BG, fg=PRIMARY)
                    if is_human:
                        entry.config(state="readonly")
                elif conflict_cells and (r, c) in conflict_cells:
                    entry.config(bg=CELL_CONFLICT_BG, fg=CORAL)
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
    # Human Play Mode Logic
    # -----------------------------------------------------------------------

    def _start_human_session(self):
        if not self.initial_board:
            return
        self._stop_human_timer()
        self.human_start_time = time.perf_counter()
        self._render_board(self.initial_board)
        self._update_human_live_feedback()
        self._tick_human_timer()
        self.step_label.config(text="Human Mode — Solve the puzzle yourself!")

    def _stop_human_timer(self):
        if self.human_timer_job is not None:
            try:
                self.after_cancel(self.human_timer_job)
            except tk.TclError:
                pass
            self.human_timer_job = None

    def _tick_human_timer(self):
        if self.play_mode.get() != "Human" or self.human_start_time is None:
            return
        elapsed = int(time.perf_counter() - self.human_start_time)
        mins, secs = divmod(elapsed, 60)
        self.human_timer_var.set(f"{mins:02d}:{secs:02d}")
        self.human_timer_job = self.after(500, self._tick_human_timer)

    def _set_cells_editable_for_machine(self):
        if not self.cell_entries:
            return
        for row in self.cell_entries:
            for entry in row:
                entry.config(state="normal")

    def _update_human_live_feedback(self):
        board = self._read_grid_from_ui(silent=True)
        if board is None:
            return
        n = len(board)
        filled = sum(1 for r in range(n) for c in range(n) if board[r][c] != 0)
        bad = find_conflict_cells(board)
        self.human_progress_var.set(f"{filled} / {n * n} cells")
        self.human_conflicts_var.set(str(len(bad)))

        for r in range(n):
            for c in range(n):
                if self.fixed_mask[r][c]:
                    continue
                entry = self.cell_entries[r][c]
                if (r, c) in bad:
                    entry.config(bg=CELL_CONFLICT_BG, fg=CORAL)
                elif board[r][c] != 0:
                    entry.config(bg=CELL_SOLVED_BG, fg=TEAL)
                else:
                    entry.config(bg=CELL_EMPTY_BG, fg=TEXT_DARK)

    def human_check_solution(self):
        board = self._read_grid_from_ui()
        if board is None:
            return
        if is_valid_solution(board):
            self._stop_human_timer()
            elapsed = self.human_timer_var.get()
            self.metric_vars["status"].set("Human Solved!")
            self.metric_vars["conflicts"].set("0")
            self.metric_vars["time"].set(elapsed)
            self._log(f"[Human] Solved puzzle in {elapsed}!")
            messagebox.showinfo("Congratulations!", f"You solved the Sudoku puzzle cleanly in {elapsed}!")
        else:
            confs = count_conflicts(board)
            self._update_human_live_feedback()
            messagebox.showwarning("Not Yet Solved", f"There are still {confs} conflicts or empty cells. Keep going!")

    def _get_ground_truth_solution(self) -> Optional[List[List[int]]]:
        if self.human_solution_cache is not None:
            return self.human_solution_cache
        res = BacktrackingSudokuSolver(use_mrv=True, record_trace=False).solve(self.initial_board)
        if res.solved:
            self.human_solution_cache = res.solution
            return res.solution
        return None

    def human_give_hint(self):
        sol = self._get_ground_truth_solution()
        if sol is None:
            messagebox.showerror("Unsolvable", "This puzzle has no valid solution.")
            return
        board = self._read_grid_from_ui(silent=True)
        if board is None:
            board = copy.deepcopy(self.initial_board)
        n = len(board)
        for r in range(n):
            for c in range(n):
                if not self.fixed_mask[r][c] and board[r][c] != sol[r][c]:
                    entry = self.cell_entries[r][c]
                    entry.delete(0, tk.END)
                    entry.insert(0, str(sol[r][c]))
                    entry.config(bg=CELL_ACTIVE_BG, fg=ACCENT)
                    self._update_human_live_feedback()
                    self._log(f"[Hint] Placed {sol[r][c]} at ({r + 1}, {c + 1}).")
                    return
        messagebox.showinfo("Hint", "All cells already match the solution!")

    def human_reset_moves(self):
        self._start_human_session()
        self._log("[Human] Reset user moves.")

    def human_reveal_solution(self):
        sol = self._get_ground_truth_solution()
        if sol is None:
            messagebox.showerror("Unsolvable", "This puzzle has no valid solution.")
            return
        self._stop_human_timer()
        self._render_board(sol)
        self._update_human_live_feedback()
        self._log("[Human] Revealed full solution.")

    # -----------------------------------------------------------------------
    # Machine Mode Solver Execution & Visualization
    # -----------------------------------------------------------------------

    def run_solver(self, auto_play: bool = True) -> bool:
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
                f"iters={res.iterations}, bt={res.backtracks}, {res.elapsed_ms:.2f} ms"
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
            self.ca_snapshots = [(-1, count_conflicts(board), copy.deepcopy(board))] + res.trace_snapshots
            self.has_solution_trace = True
            self.metric_vars["status"].set("Solved" if res.solved else f"Best ({res.final_conflicts} conf)")
            self.metric_vars["iters"].set(f"{res.generations} gen")
            self.metric_vars["secondary"].set(f"{res.evaluations} eval")
            self.metric_vars["conflicts"].set(str(res.final_conflicts))
            self.metric_vars["time"].set(f"{res.elapsed_ms:.1f} ms")
            self._draw_fitness_plot(res.best_fitness_history, res.avg_fitness_history)
            self._log(
                f"[CA belief={self.ca_belief_enabled.get()}] solved={res.solved}, "
                f"gens={res.generations}, conf={res.final_conflicts}, {res.elapsed_ms:.1f} ms"
            )
            self._apply_step_index(0)

        if auto_play and self._max_step_index() > 0:
            self.start_playback()
        return True

    def _ensure_solved(self) -> bool:
        if not self.has_solution_trace:
            return self.run_solver(auto_play=False)
        return True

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

    def _draw_empty_plot(self, msg: str = "Run Cultural Algorithm to plot convergence"):
        c = self.plot_canvas
        c.delete("all")
        c.create_text(142, 105, text=msg, fill=TEXT_MUTED, font=("Segoe UI", 9), width=230, justify="center")

    def _draw_fitness_plot(self, best_hist: List[int], avg_hist: List[float]):
        c = self.plot_canvas
        c.delete("all")
        if len(best_hist) < 2:
            self._draw_empty_plot("Solved at Generation 0 (0 Conflicts)")
            return

        w, h = 285, 210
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
            return pad_l + (g / max_x) * pw, h - pad_b - (val / max_y) * ph

        pts_avg = [coord for g, val in enumerate(avg_hist) for coord in to_xy(g, val)]
        if len(pts_avg) >= 4:
            c.create_line(*pts_avg, fill=ACCENT, width=1.5)
        pts_best = [coord for g, val in enumerate(best_hist) for coord in to_xy(g, val)]
        if len(pts_best) >= 4:
            c.create_line(*pts_best, fill=PRIMARY, width=2.2)

    def _log(self, msg: str):
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)

    # =======================================================================
    # TAB 2: DATASET & VERIFICATION TESTS
    # =======================================================================

    def _build_dataset_tab(self, parent: tk.Frame):
        card = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=16, pady=14)
        card.pack(fill="both", expand=True, padx=8, pady=8)

        tk.Label(card, text="Simple Sudoku Dataset Generator & Verification Test Suite", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(
            card,
            text="Generate reproducible 4x4, 6x6, and 9x9 puzzles with ground-truth solutions, run automated verification tests, and load any puzzle into the board.",
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 10))

        ctrl = tk.Frame(card, bg=BG_APP, bd=1, relief="solid", padx=10, pady=8)
        ctrl.pack(fill="x", pady=(0, 10))

        tk.Label(ctrl, text="Random Seed:", bg=BG_APP, fg=TEXT_DARK).pack(side="left", padx=(0, 4))
        tk.Spinbox(ctrl, from_=1, to=9999, textvariable=self.dataset_seed, width=7).pack(side="left", padx=(0, 14))

        tk.Label(ctrl, text="Puzzles / Difficulty:", bg=BG_APP, fg=TEXT_DARK).pack(side="left", padx=(0, 4))
        tk.Spinbox(ctrl, from_=1, to=5, textvariable=self.dataset_per_diff, width=5).pack(side="left", padx=(0, 14))

        tk.Button(ctrl, text="Generate Dataset", bg=PRIMARY, fg="#FFFFFF", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=5, cursor="hand2", command=self.generate_dataset_action).pack(side="left", padx=4)
        tk.Button(ctrl, text="Run Verification Tests", bg=TEAL, fg="#FFFFFF", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=5, cursor="hand2", command=self.run_dataset_tests_action).pack(side="left", padx=4)
        ttk.Button(ctrl, text="Load Selected into Board", command=self.load_selected_dataset_item).pack(side="left", padx=4)
        ttk.Button(ctrl, text="Export JSON", command=self.export_dataset_action).pack(side="right", padx=4)

        self.dataset_summary_var = tk.StringVar(value="No dataset tested yet.")
        tk.Label(card, textvariable=self.dataset_summary_var, bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 6))

        cols = ("id", "size", "difficulty", "givens", "valid_in", "clues_ok", "sol_ok", "solver_ok", "status")
        self.ds_tree = ttk.Treeview(card, columns=cols, show="headings", height=18)
        headers = [
            ("id", "ID", 70),
            ("size", "Grid", 65),
            ("difficulty", "Difficulty", 90),
            ("givens", "Givens", 70),
            ("valid_in", "Valid Input", 90),
            ("clues_ok", "Clues Match", 95),
            ("sol_ok", "Valid Sol.", 90),
            ("solver_ok", "Solver Verified", 110),
            ("status", "Test Result", 280),
        ]
        for col, title, width in headers:
            self.ds_tree.heading(col, text=title)
            self.ds_tree.column(col, width=width, anchor="center" if col != "status" else "w")

        scroll = ttk.Scrollbar(card, orient="vertical", command=self.ds_tree.yview)
        self.ds_tree.configure(yscrollcommand=scroll.set)
        self.ds_tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def generate_dataset_action(self, silent: bool = False):
        seed = self.dataset_seed.get()
        per_diff = self.dataset_per_diff.get()
        self.dataset_items = generate_simple_dataset(seed=seed, per_difficulty=per_diff)
        for row in self.ds_tree.get_children():
            self.ds_tree.delete(row)
        for item in self.dataset_items:
            self.ds_tree.insert(
                "",
                "end",
                iid=item.id,
                values=(item.id, f"{item.size}x{item.size}", item.difficulty, item.givens, "—", "—", "—", "—", "Pending test"),
            )
        self.dataset_summary_var.set(f"Generated {len(self.dataset_items)} puzzles (seed={seed}). Click 'Run Verification Tests' to verify.")
        if not silent:
            self._log(f"[Dataset] Generated {len(self.dataset_items)} puzzles (seed={seed}).")

    def run_dataset_tests_action(self):
        if not self.dataset_items:
            self.generate_dataset_action(silent=True)
        t0 = time.perf_counter()
        results = verify_dataset(self.dataset_items, solver_cls=BacktrackingSudokuSolver)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        passed_cnt = sum(1 for r in results if r.passed)
        for row in self.ds_tree.get_children():
            self.ds_tree.delete(row)
        for r in results:
            self.ds_tree.insert(
                "",
                "end",
                iid=r.id,
                values=(
                    r.id,
                    f"{r.size}x{r.size}",
                    r.difficulty,
                    r.givens,
                    "PASS" if r.valid_input else "FAIL",
                    "PASS" if r.clues_preserved else "FAIL",
                    "PASS" if r.valid_solution else "FAIL",
                    "PASS" if r.solver_verified else "FAIL",
                    r.message,
                ),
            )
        self.dataset_summary_var.set(
            f"Verification Complete: {passed_cnt} / {len(results)} PASSED ({elapsed_ms:.1f} ms)"
        )
        self._log(f"[Dataset Test] {passed_cnt}/{len(results)} passed in {elapsed_ms:.1f} ms.")

    def load_selected_dataset_item(self):
        sel = self.ds_tree.selection()
        if not sel:
            messagebox.showinfo("Select a Puzzle", "Please select a puzzle row from the dataset table first.")
            return
        item_id = sel[0]
        for item in self.dataset_items:
            if item.id == item_id:
                self.load_board_into_ui(item.puzzle, f"Dataset {item.id} ({item.size}x{item.size} {item.difficulty})")
                self.notebook.select(self.tab_play)
                return

    def export_dataset_action(self):
        if not self.dataset_items:
            messagebox.showinfo("No Dataset", "Generate a dataset first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")], initialfile="sudoku_dataset.json")
        if path:
            save_dataset_json(self.dataset_items, path)
            messagebox.showinfo("Exported", f"Saved {len(self.dataset_items)} puzzles to {path}")

    # =======================================================================
    # TAB 3: ALGORITHM COMPARISON (Time & Performance)
    # =======================================================================

    def _build_compare_tab(self, parent: tk.Frame):
        card = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=16, pady=14)
        card.pack(fill="both", expand=True, padx=8, pady=8)

        tk.Label(card, text="Algorithm Comparison — Execution Time & Performance", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(
            card,
            text="Benchmark Backtracking (Standard DFS), Backtracking (MRV), and Cultural Algorithm (CA) side by side.",
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 10))

        ctrl = tk.Frame(card, bg=BG_APP, bd=1, relief="solid", padx=10, pady=8)
        ctrl.pack(fill="x", pady=(0, 10))

        tk.Label(ctrl, text="Benchmark Scope:", bg=BG_APP, fg=TEXT_DARK, font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        for scope in ("Current Puzzle", "Generated Dataset"):
            tk.Radiobutton(ctrl, text=scope, variable=self.comp_scope, value=scope, bg=BG_APP).pack(side="left", padx=6)

        tk.Button(
            ctrl,
            text="RUN COMPARISON",
            bg=PRIMARY,
            fg="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=16,
            pady=5,
            cursor="hand2",
            command=self.run_comparison_action,
        ).pack(side="right")

        self.comp_summary_var = tk.StringVar(value="Click 'RUN COMPARISON' to benchmark all algorithms.")
        tk.Label(card, textvariable=self.comp_summary_var, bg=BG_CARD, fg=TEAL, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 6))

        # Comparison Table
        cols = ("algo", "solved", "time_ms", "iters", "secondary", "conflicts")
        self.comp_tree = ttk.Treeview(card, columns=cols, show="headings", height=5)
        for col, title, w in [
            ("algo", "Algorithm", 230),
            ("solved", "Solved / Solve Rate", 150),
            ("time_ms", "Mean Time (ms)", 140),
            ("iters", "Mean Iters / Gens", 150),
            ("secondary", "Mean Backtracks / Evals", 170),
            ("conflicts", "Mean Final Conflicts", 150),
        ]:
            self.comp_tree.heading(col, text=title)
            self.comp_tree.column(col, width=w, anchor="center" if col != "algo" else "w")
        self.comp_tree.pack(fill="x", pady=(0, 12))

        # Dual Visual Bar Charts (Time & Performance)
        charts_row = tk.Frame(card, bg=BG_CARD)
        charts_row.pack(fill="both", expand=True)
        charts_row.columnconfigure(0, weight=1)
        charts_row.columnconfigure(1, weight=1)

        left_chart = tk.Frame(charts_row, bg=BG_CARD)
        left_chart.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(left_chart, text="Execution Time Comparison (ms — Lower is Better)", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.time_canvas = tk.Canvas(left_chart, height=280, bg="#FAFBFD", bd=1, relief="solid", highlightthickness=0)
        self.time_canvas.pack(fill="both", expand=True, pady=(4, 0))

        right_chart = tk.Frame(charts_row, bg=BG_CARD)
        right_chart.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        tk.Label(right_chart, text="Performance: Solve Rate (% — Higher is Better)", bg=BG_CARD, fg=PRIMARY, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.perf_canvas = tk.Canvas(right_chart, height=280, bg="#FAFBFD", bd=1, relief="solid", highlightthickness=0)
        self.perf_canvas.pack(fill="both", expand=True, pady=(4, 0))

    def run_comparison_action(self):
        scope = self.comp_scope.get()
        if scope == "Current Puzzle":
            board = self._read_grid_from_ui()
            if board is None:
                return
            ok, msg = validate_puzzle(board)
            if not ok:
                messagebox.showerror("Invalid Puzzle", msg)
                return
            puzzles = [board]
        else:
            if not self.dataset_items:
                self.generate_dataset_action(silent=True)
            puzzles = [item.puzzle for item in self.dataset_items]

        self.comp_summary_var.set(f"Benchmarking 3 algorithms across {len(puzzles)} puzzle(s)...")
        self.update_idletasks()

        metrics: List[Dict] = []

        # 1. Backtracking (Standard DFS)
        bt_std_res = [BacktrackingSudokuSolver(use_mrv=False, record_trace=False).solve(p) for p in puzzles]
        metrics.append({
            "algo": "Backtracking (Standard DFS)",
            "short": "BT (DFS)",
            "solve_rate": 100.0 * sum(r.solved for r in bt_std_res) / len(puzzles),
            "time_ms": sum(r.elapsed_ms for r in bt_std_res) / len(puzzles),
            "iters": sum(r.iterations for r in bt_std_res) / len(puzzles),
            "secondary": f"{sum(r.backtracks for r in bt_std_res) / len(puzzles):.1f} bt",
            "conflicts": sum(count_conflicts(r.solution) for r in bt_std_res) / len(puzzles),
            "color": ACCENT,
        })

        # 2. Backtracking (MRV)
        bt_mrv_res = [BacktrackingSudokuSolver(use_mrv=True, record_trace=False).solve(p) for p in puzzles]
        metrics.append({
            "algo": "Backtracking (MRV Heuristic)",
            "short": "BT (MRV)",
            "solve_rate": 100.0 * sum(r.solved for r in bt_mrv_res) / len(puzzles),
            "time_ms": sum(r.elapsed_ms for r in bt_mrv_res) / len(puzzles),
            "iters": sum(r.iterations for r in bt_mrv_res) / len(puzzles),
            "secondary": f"{sum(r.backtracks for r in bt_mrv_res) / len(puzzles):.1f} bt",
            "conflicts": sum(count_conflicts(r.solution) for r in bt_mrv_res) / len(puzzles),
            "color": PRIMARY,
        })

        # 3. Cultural Algorithm
        ca_res = [
            CulturalSudokuSolver(
                pop_size=self.ca_pop_size.get(),
                max_generations=min(self.ca_max_gen.get(), 300),
                parent_selection=self.ca_selection.get(),
                crossover_method=self.ca_crossover.get(),
                mutation_method=self.ca_mutation.get(),
                survivor_selection=self.ca_survivor.get(),
                elitism_rate=self.ca_elitism.get(),
                influence_rate=self.ca_influence.get(),
                belief_enabled=self.ca_belief_enabled.get(),
                seed=42,
                record_trace=False,
            ).solve(p)
            for p in puzzles
        ]
        metrics.append({
            "algo": "Cultural Algorithm (CA)",
            "short": "Cultural Alg.",
            "solve_rate": 100.0 * sum(r.solved for r in ca_res) / len(puzzles),
            "time_ms": sum(r.elapsed_ms for r in ca_res) / len(puzzles),
            "iters": sum(r.generations for r in ca_res) / len(puzzles),
            "secondary": f"{sum(r.evaluations for r in ca_res) / len(puzzles):.0f} eval",
            "conflicts": sum(r.final_conflicts for r in ca_res) / len(puzzles),
            "color": TEAL,
        })

        for row in self.comp_tree.get_children():
            self.comp_tree.delete(row)
        for m in metrics:
            self.comp_tree.insert(
                "",
                "end",
                values=(
                    m["algo"],
                    f"{m['solve_rate']:.1f}%",
                    f"{m['time_ms']:.2f} ms",
                    f"{m['iters']:.1f}",
                    m["secondary"],
                    f"{m['conflicts']:.2f}",
                ),
            )

        fastest = min(metrics, key=lambda x: x["time_ms"])
        best_acc = max(metrics, key=lambda x: (x["solve_rate"], -x["conflicts"], -x["time_ms"]))
        self.comp_summary_var.set(
            f"Fastest: {fastest['algo']} ({fastest['time_ms']:.2f} ms)  |  "
            f"Best Performance: {best_acc['algo']} ({best_acc['solve_rate']:.1f}% solved, {best_acc['conflicts']:.2f} avg conflicts)"
        )

        self._draw_bar_chart(
            self.time_canvas,
            [(m["short"], m["time_ms"], m["color"], f"{m['time_ms']:.2f} ms") for m in metrics],
            y_max=max(max(m["time_ms"] for m in metrics) * 1.2, 1.0),
        )
        self._draw_bar_chart(
            self.perf_canvas,
            [(m["short"], m["solve_rate"], m["color"], f"{m['solve_rate']:.0f}%") for m in metrics],
            y_max=115.0,
        )
        self._log(f"[Comparison] Benchmarked 3 algorithms on {scope} ({len(puzzles)} puzzle(s)).")

    def _draw_bar_chart(self, canvas: tk.Canvas, items: List[Tuple[str, float, str, str]], y_max: float):
        canvas.update_idletasks()
        canvas.delete("all")
        w = max(canvas.winfo_width(), 420)
        h = max(canvas.winfo_height(), 260)
        pad_l, pad_r, pad_t, pad_b = 46, 20, 26, 38
        pw, ph = w - pad_l - pad_r, h - pad_t - pad_b

        canvas.create_line(pad_l, pad_t, pad_l, h - pad_b, fill="#94A3B8")
        canvas.create_line(pad_l, h - pad_b, w - pad_r, h - pad_b, fill="#94A3B8")

        for frac in (0.0, 0.5, 1.0):
            yy = h - pad_b - frac * ph
            canvas.create_line(pad_l, yy, w - pad_r, yy, fill="#E2E8F0", dash=(2, 2))
            canvas.create_text(pad_l - 6, yy, text=f"{frac * y_max:.1f}", anchor="e", fill=TEXT_MUTED, font=("Segoe UI", 8))

        n = len(items)
        slot_w = pw / max(1, n)
        bar_w = min(72, slot_w * 0.52)

        for i, (label, val, color, val_txt) in enumerate(items):
            cx = pad_l + (i + 0.5) * slot_w
            bar_h = (val / y_max) * ph if y_max > 0 else 0
            x0, x1 = cx - bar_w / 2, cx + bar_w / 2
            y1 = h - pad_b
            y0 = max(pad_t, y1 - bar_h)
            canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
            canvas.create_text(cx, y0 - 8, text=val_txt, fill=TEXT_DARK, font=("Segoe UI", 9, "bold"))
            canvas.create_text(cx, y1 + 16, text=label, fill=TEXT_DARK, font=("Segoe UI", 9))


if __name__ == "__main__":
    app = SudokuGUI()
    app.mainloop()
