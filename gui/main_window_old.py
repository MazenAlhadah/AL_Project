import random
import json
import os
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from utils.dataset_loader import load_or_create_dataset
from utils.puzzle_generator import generate_unique_puzzle
from algorithms.backtracking import BacktrackingSolver
from algorithms.genetic import GeneticSolver
from algorithms.memetic import MemeticSolver
from utils.board_utils import clone_board
from utils.board_utils import is_solution_valid
from utils.board_utils import get_box_dimensions

class SudokuApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("AI310/CS361 - Intelligent Sudoku Solver (Backtracking vs GA vs MA)")
        self.root.geometry("1200x760")
        self.root.configure(bg="#F4F6F9")

        self.dataset = load_or_create_dataset()

        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        library_path = os.path.join(base_dir, "data", "puzzle_library.json")

        if os.path.exists(library_path):
            with open(library_path, "r", encoding="utf-8") as f:
                library_data = json.load(f)
            self.library_puzzles = library_data.get("puzzles", [])
        else:
            self.library_puzzles = []

        self.grid_size = 9
        self.selected_cell = None
        self.initial_board = [[0] * 9 for _ in range(9)]
        self.current_board = [[0] * 9 for _ in range(9)]
        self.cell_colors = {}

        # Frame playback state
        self.frames = []
        self.current_frame_idx = 0
        self.is_playing = False
        self.is_running = False
        self.last_comparison_results = []

        self._build_ui()
        self._on_size_change()

    def _build_ui(self):
        left_frame = tk.Frame(self.root, bg="#F4F6F9", padx=18, pady=15)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)

        right_frame = tk.Frame(self.root, bg="#FFFFFF", padx=18, pady=12, relief=tk.RIDGE, bd=1)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 15), pady=15)

        # --- LEFT: Board Canvas + Frame Scrubber ---
        tk.Label(
            left_frame,
            text="Sudoku Board (Click cell & type 1-N, 0/Backspace to clear)",
            font=("Segoe UI", 11, "bold"),
            bg="#F4F6F9",
            fg="#1E293B",
        ).pack(pady=(0, 8))

        self.canvas_size = 468
        self.canvas = tk.Canvas(
            left_frame,
            width=self.canvas_size,
            height=self.canvas_size,
            bg="#FFFFFF",
            highlightthickness=2,
            highlightbackground="#1E293B",
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.root.bind("<Key>", self._on_key_press)

        # Frame Scrubber & Playback Controls
        player_frame = tk.LabelFrame(
            left_frame, text=" Visualization Playback & Frame Controls ", font=("Segoe UI", 9, "bold"), bg="#F4F6F9", padx=8, pady=6
        )
        player_frame.pack(fill=tk.X, pady=(10, 0))

        slider_row = tk.Frame(player_frame, bg="#F4F6F9")
        slider_row.pack(fill=tk.X)

        self.frame_slider = tk.Scale(
            slider_row,
            from_=0,
            to=0,
            orient=tk.HORIZONTAL,
            showvalue=False,
            command=self._on_slider_move,
            bg="#F4F6F9",
            highlightthickness=0,
        )
        self.frame_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))

        self.frame_counter_var = tk.StringVar(value="Frame 0 / 0")
        tk.Label(
            slider_row, textvariable=self.frame_counter_var, font=("Segoe UI", 9, "bold"), bg="#F4F6F9", width=14
        ).pack(side=tk.RIGHT)

        btn_row = tk.Frame(player_frame, bg="#F4F6F9")
        btn_row.pack(fill=tk.X, pady=(4, 2))

        tk.Button(btn_row, text="|< First", command=self._first_frame, width=7, font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_row, text="< Prev", command=self._prev_frame, width=7, font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=2)

        self.play_btn_var = tk.StringVar(value="▶ Play")
        tk.Button(
            btn_row,
            textvariable=self.play_btn_var,
            command=self._toggle_play,
            width=9,
            bg="#2563EB",
            fg="#FFFFFF",
            font=("Segoe UI", 8, "bold"),
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(btn_row, text="Next >", command=self._next_frame, width=7, font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_row, text="Last >|", command=self._last_frame, width=7, font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=2)

        tk.Label(btn_row, text="Delay:", bg="#F4F6F9", font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=(6, 2))
        self.speed_var = tk.StringVar(value="20ms")
        ttk.Combobox(
            btn_row,
            textvariable=self.speed_var,
            values=["5ms", "20ms", "80ms", "250ms"],
            state="readonly",
            width=6,
        ).pack(side=tk.LEFT)

        self.status_var = tk.StringVar(value="Ready. Select a puzzle from the 27-puzzle dataset or generate one.")
        tk.Label(
            left_frame,
            textvariable=self.status_var,
            font=("Segoe UI", 9, "bold"),
            bg="#E2E8F0",
            fg="#0F172A",
            wraplength=465,
            pady=7,
            padx=8,
        ).pack(fill=tk.X, pady=(10, 0))

        # --- RIGHT: Controls, Metrics & Comparison ---
        # 1. Board & Dataset Setup
        cfg_frame = tk.LabelFrame(
            right_frame, text=" 1. Board Size, Dataset & Puzzle Generator ", font=("Segoe UI", 10, "bold"), bg="#FFFFFF", padx=10, pady=8
        )
        cfg_frame.pack(fill=tk.X, pady=(0, 8))

        r1 = tk.Frame(cfg_frame, bg="#FFFFFF")
        r1.pack(fill=tk.X, pady=3)
        tk.Label(r1, text="Grid Size:", bg="#FFFFFF", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.size_var = tk.StringVar(value="9x9")
        size_cb = ttk.Combobox(r1, textvariable=self.size_var, values=["4x4", "6x6", "9x9"], state="readonly", width=6)
        size_cb.pack(side=tk.LEFT, padx=(5, 12))
        size_cb.bind("<<ComboboxSelected>>", lambda e: self._on_size_change())

        tk.Label(r1, text="Difficulty:", bg="#FFFFFF", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.diff_var = tk.StringVar(value="Easy")
        ttk.Combobox(
            r1, textvariable=self.diff_var, values=["Easy", "Medium", "Hard"], state="readonly", width=8
        ).pack(side=tk.LEFT, padx=(5, 12))

        tk.Label(r1, text="Timeout (s):", bg="#FFFFFF", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.timeout_var = tk.StringVar(value="5.0")
        tk.Entry(r1, textvariable=self.timeout_var, width=5, justify="center").pack(side=tk.LEFT, padx=4)

        tk.Label(r1, text="Max Gens:", bg="#FFFFFF", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(6, 0))
        self.max_gens_var = tk.StringVar(value="300")
        tk.Entry(r1, textvariable=self.max_gens_var, width=5, justify="center").pack(side=tk.LEFT, padx=4)

        tk.Label(r1, text="Seed:", bg="#FFFFFF", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(6, 0))
        self.seed_var = tk.StringVar(value="20261203")
        tk.Entry(r1, textvariable=self.seed_var, width=9, justify="center").pack(side=tk.LEFT, padx=4)


        r2 = tk.Frame(cfg_frame, bg="#FFFFFF")
        r2.pack(fill=tk.X, pady=4)
        tk.Label(r2, text="Dataset (27+3):", bg="#FFFFFF", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.puzzle_var = tk.StringVar()
        self.puzzle_combo = ttk.Combobox(r2, textvariable=self.puzzle_var, state="readonly", width=36)
        self.puzzle_combo.pack(side=tk.LEFT, padx=5)
        self.puzzle_combo.bind("<<ComboboxSelected>>", lambda e: self._load_selected_puzzle())

        r3 = tk.Frame(cfg_frame, bg="#FFFFFF")
        r3.pack(fill=tk.X, pady=3)
        tk.Button(
            r3,
            text="🎲 Generate Random Puzzle",
            command=self._generate_random_puzzle,
            bg="#0EA5E9",
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(
            r3, text="Clear (Manual Entry)", command=self._clear_board, bg="#FEE2E2", fg="#991B1B", font=("Segoe UI", 9)
        ).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(
            r3, text="Reset Board", command=self._reset_to_initial, bg="#FEF3C7", fg="#92400E", font=("Segoe UI", 9)
        ).pack(side=tk.LEFT)

        # 2. Single Algorithm Execution
        run_frame = tk.LabelFrame(
            right_frame, text=" 2. Single Algorithm Execution ", font=("Segoe UI", 10, "bold"), bg="#FFFFFF", padx=10, pady=8
        )
        run_frame.pack(fill=tk.X, pady=(0, 8))

        r_algo = tk.Frame(run_frame, bg="#FFFFFF")
        r_algo.pack(fill=tk.X, pady=2)
        tk.Label(r_algo, text="Algorithm:", bg="#FFFFFF", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="Backtracking")
        ttk.Combobox(
            r_algo,
            textvariable=self.algo_var,
            values=["Backtracking", "GA", "MA"],
            state="readonly",
            width=18,
        ).pack(side=tk.LEFT, padx=8)

        self.auto_play_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            r_algo, text="Auto-Play Visualization", variable=self.auto_play_var, bg="#FFFFFF", font=("Segoe UI", 9)
        ).pack(side=tk.LEFT, padx=6)

        self.solve_btn = tk.Button(
            r_algo,
            text="▶ Solve Puzzle",
            command=self._run_single_algorithm,
            bg="#2563EB",
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=3,
        )
        self.solve_btn.pack(side=tk.RIGHT)

        # 3. Compare All 3 Algorithms & Metrics
        cmp_frame = tk.LabelFrame(
            right_frame, text=" 3. Benchmark & Compare All 3 Algorithms ", font=("Segoe UI", 10, "bold"), bg="#FFFFFF", padx=10, pady=8
        )
        cmp_frame.pack(fill=tk.BOTH, expand=True)

        btn_bar = tk.Frame(cmp_frame, bg="#FFFFFF")
        btn_bar.pack(fill=tk.X, pady=(0, 6))

        self.compare_btn = tk.Button(
            btn_bar,
            text="⚡ Compare All 3 (Backtracking vs GA vs MA)",
            command=self._run_comparison,
            bg="#059669",
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=5,
        )
        self.compare_btn.pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            btn_bar,
            text="📈 GA vs MA Convergence Plot",
            command=self._show_convergence_plot,
            bg="#7C3AED",
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=5,
        ).pack(side=tk.LEFT)

        columns = ("algorithm", "status", "time", "iterations", "conflicts")
        self.tree = ttk.Treeview(cmp_frame, columns=columns, show="headings", height=5)
        self.tree.heading("algorithm", text="Algorithm")
        self.tree.heading("status", text="Status")
        self.tree.heading("time", text="Time (s)")
        self.tree.heading("iterations", text="Steps / Gens")
        self.tree.heading("conflicts", text="Conflicts")

        self.tree.column("algorithm", width=115, anchor="center")
        self.tree.column("status", width=210)
        self.tree.column("time", width=85, anchor="center")
        self.tree.column("iterations", width=90, anchor="center")
        self.tree.column("conflicts", width=75, anchor="center")
        self.tree.pack(fill=tk.X, pady=4)

        self.winner_var = tk.StringVar(value="Best Algorithm Verdict: Click 'Compare All 3' to evaluate all algorithms.")
        self.winner_label = tk.Label(
            cmp_frame,
            textvariable=self.winner_var,
            font=("Segoe UI", 9, "bold"),
            bg="#ECFDF5",
            fg="#065F46",
            wraplength=560,
            justify=tk.LEFT,
            padx=10,
            pady=10,
            relief=tk.GROOVE,
        )
        self.winner_label.pack(fill=tk.X, pady=(8, 0))

    # --- Board & Dataset Management ---
    def _on_size_change(self):
        self._pause_playback()
        self.grid_size = int(self.size_var.get().split("x")[0])
        matching = [
            p for p in self.dataset["puzzles"] + self.library_puzzles
            if p["size"] == self.grid_size
        ]        
        unsolvable = [u for u in self.dataset.get("unsolvable_tests", []) if u["size"] == self.grid_size]
        self._active_puzzle_list = matching + unsolvable

        names = [p["name"] for p in self._active_puzzle_list]
        self.puzzle_combo["values"] = names
        if names:
            self.puzzle_var.set(names[0])
            self._load_selected_puzzle()
        else:
            self._clear_board()

    def _load_selected_puzzle(self):
        self._pause_playback()
        name = self.puzzle_var.get()
        for p in self._active_puzzle_list:
            if p["name"] == name:
                self.initial_board = clone_board(p["grid"])
                self.current_board = clone_board(p["grid"])
                self._set_frames(
                    [{"frame": 0, "board": clone_board(self.initial_board), "highlight": None, "label": name}]
                )
                self.status_var.set(f"Loaded '{name}'. Ready to solve.")
                return

    def _generate_random_puzzle(self):
        if self.is_running:
            return
        self._pause_playback()
        diff = self.diff_var.get()
        seed = random.randint(1, 9_999_999)
        puzzle, _ = generate_unique_puzzle(self.grid_size, diff, seed=seed)
        self.initial_board = clone_board(puzzle)
        self.current_board = clone_board(puzzle)
        self._set_frames(
            [{"frame": 0, "board": clone_board(puzzle), "highlight": None, "label": f"Random {self.grid_size}x{self.grid_size} ({diff})"}]
        )
        self.status_var.set(f"Generated new unique {self.grid_size}x{self.grid_size} ({diff}) puzzle [seed={seed}].")

    def _clear_board(self):
        if self.is_running:
            return
        self._pause_playback()
        self.initial_board = [[0] * self.grid_size for _ in range(self.grid_size)]
        self.current_board = [[0] * self.grid_size for _ in range(self.grid_size)]
        self._set_frames(
            [{"frame": 0, "board": clone_board(self.initial_board), "highlight": None, "label": "Manual Entry Board"}]
        )
        self.status_var.set("Board cleared. Click any cell and type digits 1..N.")

    def _reset_to_initial(self):
        if self.is_running:
            return
        self._pause_playback()
        self.current_board = clone_board(self.initial_board)
        self._set_frames(
            [{"frame": 0, "board": clone_board(self.initial_board), "highlight": None, "label": "Reset to Initial Board"}]
        )
        self.status_var.set("Board reset to initial clues.")

    # --- Canvas Interaction & Rendering ---
    def _on_canvas_click(self, event):
        if self.is_running or self.is_playing:
            return
        cell_px = self.canvas_size / self.grid_size
        col = int(event.x // cell_px)
        row = int(event.y // cell_px)
        if 0 <= row < self.grid_size and 0 <= col < self.grid_size:
            self.selected_cell = (row, col)
            self._draw_board()

    def _on_key_press(self, event):
        if self.is_running or self.is_playing or self.selected_cell is None:
            return
        r, c = self.selected_cell
        if event.keysym in ("BackSpace", "Delete", "0"):
            self.initial_board[r][c] = 0
            self.current_board[r][c] = 0
            self.cell_colors.pop((r, c), None)
            self._draw_board()
        elif event.char.isdigit():
            val = int(event.char)
            if 1 <= val <= self.grid_size:
                self.initial_board[r][c] = val
                self.current_board[r][c] = val
                self.cell_colors.pop((r, c), None)
                self._draw_board()

    def _draw_board(self):
        self.canvas.delete("all")
        n = self.grid_size
        cell_px = self.canvas_size / n
        box_r, box_c = get_box_dimensions(n)

        if self.selected_cell is not None:
            sr, sc = self.selected_cell
            self.canvas.create_rectangle(
                sc * cell_px, sr * cell_px, (sc + 1) * cell_px, (sr + 1) * cell_px, fill="#DBEAFE", outline=""
            )

        font_size = 24 if n == 4 else (19 if n == 6 else 16)
        for r in range(n):
            for c in range(n):
                if (r, c) in self.cell_colors:
                    bg_color, fg_color = self.cell_colors[(r, c)]
                    if bg_color:
                        self.canvas.create_rectangle(
                            c * cell_px, r * cell_px, (c + 1) * cell_px, (r + 1) * cell_px, fill=bg_color, outline=""
                        )
                else:
                    fg_color = "#0F172A" if self.initial_board[r][c] != 0 else "#2563EB"

                val = self.current_board[r][c]
                if val != 0:
                    weight = "bold" if self.initial_board[r][c] != 0 else "normal"
                    self.canvas.create_text(
                        (c + 0.5) * cell_px,
                        (r + 0.5) * cell_px,
                        text=str(val),
                        font=("Segoe UI", font_size, weight),
                        fill=fg_color,
                    )

        for i in range(n + 1):
            w_h = 3 if i % box_r == 0 else 1
            color_h = "#0F172A" if i % box_r == 0 else "#CBD5E1"
            self.canvas.create_line(0, i * cell_px, self.canvas_size, i * cell_px, width=w_h, fill=color_h)

            w_v = 3 if i % box_c == 0 else 1
            color_v = "#0F172A" if i % box_c == 0 else "#CBD5E1"
            self.canvas.create_line(i * cell_px, 0, i * cell_px, self.canvas_size, width=w_v, fill=color_v)

    # --- Frame Scrubber & Playback ---
    def _set_frames(self, frames: list[dict]):
        self.frames = frames if frames else [{"frame": 0, "board": clone_board(self.initial_board), "highlight": None, "label": ""}]
        max_idx = len(self.frames) - 1
        self.frame_slider.configure(to=max_idx)
        self._display_frame(0)

    def _display_frame(self, idx: int):
        if not self.frames:
            return
        idx = max(0, min(idx, len(self.frames) - 1))
        self.current_frame_idx = idx
        frame_data = self.frames[idx]

        self.current_board = clone_board(frame_data["board"])
        self.cell_colors.clear()

        hl = frame_data.get("highlight")
        if hl is not None:
            r, c, action = hl
            if action == "try":
                self.cell_colors[(r, c)] = ("#FEF3C7", "#D97706")
            else:
                self.cell_colors[(r, c)] = ("#FEE2E2", "#DC2626")
        elif idx == len(self.frames) - 1 and is_solution_valid(self.initial_board, self.current_board):
            for r in range(self.grid_size):
                for c in range(self.grid_size):
                    if self.initial_board[r][c] == 0 and self.current_board[r][c] != 0:
                        self.cell_colors[(r, c)] = ("#DCFCE7", "#15803D")

        self.frame_slider.set(idx)
        self.frame_counter_var.set(f"Frame {idx + 1} / {len(self.frames)}")
        if frame_data.get("label"):
            self.status_var.set(frame_data["label"])
        self._draw_board()

    def _on_slider_move(self, val_str: str):
        if self.is_playing:
            return
        idx = int(float(val_str))
        if idx != self.current_frame_idx:
            self._display_frame(idx)

    def _first_frame(self):
        self._pause_playback()
        self._display_frame(0)

    def _prev_frame(self):
        self._pause_playback()
        self._display_frame(self.current_frame_idx - 1)

    def _next_frame(self):
        self._pause_playback()
        self._display_frame(self.current_frame_idx + 1)

    def _last_frame(self):
        self._pause_playback()
        self._display_frame(len(self.frames) - 1)

    def _toggle_play(self):
        if self.is_running or len(self.frames) <= 1:
            return
        if self.is_playing:
            self._pause_playback()
        else:
            if self.current_frame_idx >= len(self.frames) - 1:
                self.current_frame_idx = 0
            self.is_playing = True
            self.play_btn_var.set("⏸ Pause")
            self._playback_tick()

    def _pause_playback(self):
        self.is_playing = False
        self.play_btn_var.set("▶ Play")

    def _playback_tick(self):
        if not self.is_playing:
            return
        if self.current_frame_idx < len(self.frames) - 1:
            self._display_frame(self.current_frame_idx + 1)
            delay = int(self.speed_var.get().replace("ms", ""))
            self.root.after(delay, self._playback_tick)
        else:
            self._pause_playback()

    # --- Helpers & Execution ---
    def _get_timeout(self) -> float:
        try:
            return max(0.5, float(self.timeout_var.get()))
        except ValueError:
            self.timeout_var.set("5.0")
            return 5.0

    def _get_max_gens(self) -> int:
        try:
            return max(1, int(self.max_gens_var.get()))
        except ValueError:
            self.max_gens_var.set("300")
            return 300

    def _get_seed(self) -> int | None:
        val = self.seed_var.get().strip()
        if not val:
            return None
        try:
            return int(val)
        except ValueError:
            self.seed_var.set("20261203")
            return 20261203

    def _set_controls_state(self, state: str):
        self.solve_btn.configure(state=state)
        self.compare_btn.configure(state=state)

    def _run_single_algorithm(self):
        if self.is_running:
            return

        self._pause_playback()
        self.selected_cell = None
        algo_name = self.algo_var.get()
        timeout = self._get_timeout()
        max_gens = self._get_max_gens()
        seed = self._get_seed()
        board_snapshot = clone_board(self.initial_board)

        self.is_running = True
        self._set_controls_state(tk.DISABLED)
        self.status_var.set(f"Running {algo_name} (Timeout: {timeout}s, Gens: {max_gens})...")

        def worker():
            if algo_name == "Backtracking":
                solver = BacktrackingSolver(timeout=timeout)
            elif algo_name == "GA":
                solver = GeneticSolver(max_generations=max_gens, timeout=timeout, seed=seed)
            else:
                solver = MemeticSolver(max_generations=max_gens, timeout=timeout, seed=seed)
            final_board, frames, metrics = solver.solve(board_snapshot)
            metrics["verified_solved"] = is_solution_valid(board_snapshot, final_board)
            self.root.after(0, lambda: self._on_single_done(frames, metrics))

        threading.Thread(target=worker, daemon=True).start()

    def _on_single_done(self, frames: list[dict], metrics: dict):
        self.is_running = False
        self._set_controls_state(tk.NORMAL)
        self._update_table([metrics])
        self._set_frames(frames)

        if self.auto_play_var.get() and len(frames) > 1:
            self._toggle_play()
        else:
            self._display_frame(len(frames) - 1)

        if metrics["verified_solved"]:
            self.status_var.set(
                f"✅ {metrics['algorithm']} SOLVED in {metrics['time']:.4f}s ({metrics['iterations']} steps/gens)."
            )
        else:
            self.status_var.set(
                f"❌ {metrics['algorithm']}: {metrics['status']} | Remaining Conflicts: {metrics['conflicts']}"
            )

    def _run_comparison(self):
        if self.is_running:
            return


        self._pause_playback()
        self.selected_cell = None
        timeout = self._get_timeout()
        max_gens = self._get_max_gens()
        seed = self._get_seed()
        board_snapshot = clone_board(self.initial_board)

        self.is_running = True
        self._set_controls_state(tk.DISABLED)
        self.status_var.set(f"⏳ Comparing all 3 algorithms (Timeout: {timeout}s, Gens: {max_gens})...")

        def worker():
            results = []
            frames_map = {}

            for algo_name, solver in (
                ("Backtracking", BacktrackingSolver(timeout=timeout)),
                ("GA", GeneticSolver(max_generations=max_gens, timeout=timeout, seed=seed)),
                ("MA", MemeticSolver(max_generations=max_gens, timeout=timeout, seed=seed)),
            ):
                self.root.after(0, lambda a=algo_name: self.status_var.set(f"⏳ Running {a}..."))
                final_b, frames, m = solver.solve(board_snapshot)
                m["verified_solved"] = is_solution_valid(board_snapshot, final_b)
                results.append(m)
                frames_map[algo_name] = frames

            self.root.after(0, lambda: self._on_comparison_done(results, frames_map))

        threading.Thread(target=worker, daemon=True).start()

    def _on_comparison_done(self, results: list[dict], frames_map: dict):
        self.is_running = False
        self._set_controls_state(tk.NORMAL)
        self.last_comparison_results = results
        self._update_table(results)

        best = min(results, key=lambda m: (0 if m["verified_solved"] else 1, m["conflicts"], m["time"]))
        self._set_frames(frames_map[best["algorithm"]])
        self._display_frame(len(frames_map[best["algorithm"]]) - 1)

        if best["verified_solved"]:
            verdict = (
                f"🏆 Best Algorithm: {best['algorithm']}\n"
                f"Verified 0-conflict solution in {best['time']:.4f}s ({best['iterations']} iterations/generations)."
            )
            self.winner_label.configure(bg="#ECFDF5", fg="#065F46")
            self.status_var.set(f"✅ Comparison complete. Winner: {best['algorithm']} ({best['time']:.4f}s).")
        else:
            verdict = (
                f"⚠️ No Algorithm Found a Complete Solution (Unsolvable or Timeout).\n"
                f"Closest Attempt: {best['algorithm']} reached {best['conflicts']} remaining conflicts in {best['time']:.2f}s."
            )
            self.winner_label.configure(bg="#FEF2F2", fg="#991B1B")
            self.status_var.set("❌ Comparison complete. No valid solution found within timeout.")

        self.winner_var.set(verdict)

    def _update_table(self, metrics_list: list[dict]):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for m in metrics_list:
            self.tree.insert(
                "",
                tk.END,
                values=(
                    m["algorithm"],
                    m["status"],
                    f"{m['time']:.4f}",
                    m["iterations"],
                    m["conflicts"],
                ),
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
        win.title(f"Convergence Plots — GA vs MA ({self.grid_size}x{self.grid_size})")
        win.geometry("1220x460")

        fig = Figure(figsize=(12.0, 4.0), dpi=100)
        ax1, ax2, ax3 = fig.subplots(1, 3)

        # 1. GA Alone
        if ga_hist:
            ax1.plot(range(len(ga_hist)), ga_hist, label="GA Best", color="#DC2626", linewidth=2, marker="o", markersize=3)
        if ga_avg:
            ax1.plot(range(len(ga_avg)), ga_avg, label="GA Pop Avg", color="#94A3B8", linestyle="--", linewidth=1.5)
        ax1.set_title(f"GA Convergence ({self.grid_size}x{self.grid_size})", fontweight="bold")
        ax1.set_xlabel("Generation")
        ax1.set_ylabel("Conflicts (0 = Solved)")
        ax1.grid(True, linestyle="--", alpha=0.5)
        ax1.legend()

        # 2. MA Alone
        if ma_hist:
            ax2.plot(range(len(ma_hist)), ma_hist, label="MA Best", color="#2563EB", linewidth=2, marker="o", markersize=3)
        if ma_avg:
            ax2.plot(range(len(ma_avg)), ma_avg, label="MA Pop Avg", color="#94A3B8", linestyle="--", linewidth=1.5)
        ax2.set_title(f"MA Convergence ({self.grid_size}x{self.grid_size})", fontweight="bold")
        ax2.set_xlabel("Generation")
        ax2.set_ylabel("Conflicts (0 = Solved)")
        ax2.grid(True, linestyle="--", alpha=0.5)
        ax2.legend()

        # 3. Both Together
        if ga_hist:
            ax3.plot(range(len(ga_hist)), ga_hist, label="GA Best", color="#DC2626", linewidth=2, linestyle="--", marker="o", markersize=3)
        if ma_hist:
            ax3.plot(range(len(ma_hist)), ma_hist, label="MA Best", color="#2563EB", linewidth=2, marker="o", markersize=3)
        ax3.set_title(f"GA vs MA Combined ({self.grid_size}x{self.grid_size})", fontweight="bold")
        ax3.set_xlabel("Generation")
        ax3.set_ylabel("Best Conflicts (0 = Solved)")
        ax3.grid(True, linestyle="--", alpha=0.5)
        ax3.legend()

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        def save_png():
            path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png")])
            if path:
                fig.savefig(path, dpi=200)
                messagebox.showinfo("Saved", f"Plot saved to {path}")

        tk.Button(win, text="Save Plot as PNG", command=save_png, bg="#2563EB", fg="#FFFFFF", font=("Segoe UI", 9, "bold")).pack(pady=6)