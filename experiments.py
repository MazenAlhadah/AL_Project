"""
experiments.py
Reproducible experimental benchmark suite for the Sudoku Solver project.

Generates:
  - results.json: all numerical metrics across grid sizes and CA operator ablations
  - fig1_ca_vs_ga.png: Cultural Algorithm vs Plain Genetic Algorithm convergence across generations
  - fig2_operators_ablation.png: Effects of Parent Selection, Crossover, and Mutation approaches
  - fig3_pop_belief_elitism.png: Effects of Population Size, Belief-Space parameters, and Survivor/Elitism
"""

from __future__ import annotations

import json
import os
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from sudoku_core import (
    PRESET_PUZZLES,
    BacktrackingSudokuSolver,
    CulturalSudokuSolver,
)

# Editorial palette matching the report
PRIMARY = "#1B365D"     # Deep Indigo Navy
ACCENT = "#D97706"      # Warm Amber
TEAL = "#0F766E"        # Forest Teal
CORAL = "#C2410C"       # Burnt Coral
SLATE = "#475569"       # Slate Gray
LIGHT_BG = "#F8FAFC"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "xtick.labelsize": 9.2,
    "ytick.labelsize": 9.2,
    "legend.fontsize": 9.0,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "grid.color": "#E2E8F0",
    "grid.linestyle": "--",
    "grid.linewidth": 0.7,
})


def run_ca_trials(puzzle, trials: int = 8, **kwargs) -> Dict:
    solved_cnt = 0
    gens_list = []
    solved_gens = []
    conf_list = []
    time_list = []
    evals_list = []
    best_curves = []
    avg_curves = []

    max_g = kwargs.get("max_generations", 300)
    for t in range(trials):
        solver = CulturalSudokuSolver(seed=100 + t * 17, record_trace=False, **kwargs)
        res = solver.solve(puzzle)
        if res.solved:
            solved_cnt += 1
            solved_gens.append(res.generations)
        gens_list.append(res.generations)
        conf_list.append(res.final_conflicts)
        time_list.append(res.elapsed_ms)
        evals_list.append(res.evaluations)

        # Pad curves to max_g + 1 with final value for clean averaging
        b_pad = res.best_fitness_history + [res.best_fitness_history[-1]] * (max_g + 1 - len(res.best_fitness_history))
        a_pad = res.avg_fitness_history + [res.avg_fitness_history[-1]] * (max_g + 1 - len(res.avg_fitness_history))
        best_curves.append(b_pad[: max_g + 1])
        avg_curves.append(a_pad[: max_g + 1])

    return {
        "solve_rate_pct": round(100.0 * solved_cnt / trials, 1),
        "solved_trials": solved_cnt,
        "total_trials": trials,
        "mean_final_conflicts": round(float(np.mean(conf_list)), 2),
        "mean_generations": round(float(np.mean(gens_list)), 1),
        "mean_solved_generations": round(float(np.mean(solved_gens)), 1) if solved_gens else None,
        "mean_evaluations": round(float(np.mean(evals_list)), 0),
        "mean_time_ms": round(float(np.mean(time_list)), 1),
        "mean_best_curve": [round(float(x), 3) for x in np.mean(best_curves, axis=0)],
        "mean_avg_curve": [round(float(x), 3) for x in np.mean(avg_curves, axis=0)],
    }


def main():
    out_dir = os.path.dirname(os.path.abspath(__file__))
    fig_dir = os.path.abspath(os.path.join(out_dir, ".."))  # intermediate/

    results = {}

    # 1. Backtracking (Standard DFS vs MRV) & CA across 4x4, 6x6, 9x9
    grid_bench = []
    for size in (4, 6, 9):
        for diff in ("Easy", "Medium", "Hard"):
            puz = PRESET_PUZZLES[size][diff]
            bt_std = BacktrackingSudokuSolver(use_mrv=False, record_trace=False).solve(puz)
            bt_mrv = BacktrackingSudokuSolver(use_mrv=True, record_trace=False).solve(puz)
            ca_stats = run_ca_trials(
                puz,
                trials=8,
                pop_size=120,
                max_generations=300 if size == 9 else 150,
                parent_selection="tournament",
                crossover_method="uniform",
                mutation_method="belief_guided",
                survivor_selection="elitism",
                elitism_rate=0.10,
                mutation_rate=0.45,
                acceptance_rate=0.20,
                influence_rate=0.70,
                belief_enabled=True,
            )
            grid_bench.append({
                "grid": f"{size}x{size}",
                "difficulty": diff,
                "givens": sum(1 for r in puz for v in r if v != 0),
                "bt_std_iters": bt_std.iterations,
                "bt_std_backtracks": bt_std.backtracks,
                "bt_std_ms": round(bt_std.elapsed_ms, 2),
                "bt_mrv_iters": bt_mrv.iterations,
                "bt_mrv_backtracks": bt_mrv.backtracks,
                "bt_mrv_ms": round(bt_mrv.elapsed_ms, 2),
                "ca_solve_rate_pct": ca_stats["solve_rate_pct"],
                "ca_mean_gens": ca_stats["mean_generations"],
                "ca_mean_conflicts": ca_stats["mean_final_conflicts"],
                "ca_mean_ms": ca_stats["mean_time_ms"],
            })
    results["grid_benchmarks"] = grid_bench

    # Benchmark puzzle for Section 5 & 6 ablation studies: 9x9 Medium (challenging yet solvable by CA)
    bench_puz = PRESET_PUZZLES[9]["Medium"]
    base_cfg = dict(
        pop_size=100,
        max_generations=220,
        parent_selection="tournament",
        crossover_method="uniform",
        mutation_method="belief_guided",
        survivor_selection="elitism",
        elitism_rate=0.10,
        crossover_rate=0.85,
        mutation_rate=0.45,
        acceptance_rate=0.20,
        influence_rate=0.70,
        belief_enabled=True,
    )

    # 2. CA vs Plain GA (no Belief Space) convergence curve on 9x9 Medium
    ca_curve = run_ca_trials(bench_puz, trials=10, **base_cfg)
    ga_cfg = dict(base_cfg, belief_enabled=False, mutation_method="swap")
    ga_curve = run_ca_trials(bench_puz, trials=10, **ga_cfg)
    results["ca_vs_ga"] = {"CA": ca_curve, "GA": ga_curve}

    # 3. Parent Selection Ablation
    sel_res = {}
    for sel in ("tournament", "rank", "truncation", "roulette"):
        sel_res[sel] = run_ca_trials(bench_puz, trials=8, **dict(base_cfg, parent_selection=sel))
    results["parent_selection"] = sel_res

    # 4. Crossover Ablation
    cx_res = {}
    for cx in ("single_point", "two_point", "uniform"):
        cx_res[cx] = run_ca_trials(bench_puz, trials=8, **dict(base_cfg, crossover_method=cx))
    results["crossover"] = cx_res

    # 5. Mutation Ablation
    mut_res = {}
    for mut in ("swap", "inversion", "belief_guided"):
        mut_res[mut] = run_ca_trials(bench_puz, trials=8, **dict(base_cfg, mutation_method=mut))
    results["mutation"] = mut_res

    # 6. Population Size Ablation
    pop_res = {}
    for ps in (30, 60, 100, 180):
        pop_res[str(ps)] = run_ca_trials(bench_puz, trials=8, **dict(base_cfg, pop_size=ps))
    results["population_size"] = pop_res

    # 7. Belief-Space Parameters Ablation (Influence Rate beta & Acceptance Rate alpha)
    belief_res = {}
    for label, acc, inf, enabled in [
        ("No Belief (GA)", 0.0, 0.0, False),
        ("Low (a=0.10, b=0.30)", 0.10, 0.30, True),
        ("Balanced (a=0.20, b=0.70)", 0.20, 0.70, True),
        ("High (a=0.40, b=0.95)", 0.40, 0.95, True),
    ]:
        belief_res[label] = run_ca_trials(
            bench_puz,
            trials=8,
            **dict(base_cfg, acceptance_rate=acc, influence_rate=inf, belief_enabled=enabled),
        )
    results["belief_space"] = belief_res

    # 8. Survivor Selection & Elitism Ablation
    surv_res = {}
    for label, s_mode, e_rate in [
        ("Generational (0% Elite)", "generational", 0.0),
        ("Elitism (5%)", "elitism", 0.05),
        ("Elitism (15%)", "elitism", 0.15),
        ("Mu+Lambda (Rank)", "mu_plus_lambda", 0.0),
    ]:
        surv_res[label] = run_ca_trials(
            bench_puz,
            trials=8,
            **dict(base_cfg, survivor_selection=s_mode, elitism_rate=e_rate),
        )
    results["survivor_elitism"] = surv_res

    # Save raw numerical results (compact summary without giant curves in console)
    with open(os.path.join(out_dir, "results.json"), "w") as f:
        json.dump(results, f, indent=2)

    # -----------------------------------------------------------------------
    # Generate High-DPI Matplotlib Figures (220 DPI)
    # -----------------------------------------------------------------------

    # Figure 1: CA vs GA Performance Across Generations (Best & Average Fitness)
    fig, ax = plt.subplots(figsize=(6.8, 3.8), dpi=220, constrained_layout=True)
    gens = np.arange(len(ca_curve["mean_best_curve"]))
    ax.plot(gens, ca_curve["mean_best_curve"], color=PRIMARY, lw=2.3, label="CA — Best Fitness (Conflicts)")
    ax.plot(gens, ca_curve["mean_avg_curve"], color=TEAL, lw=1.6, ls="--", label="CA — Population Average")
    ax.plot(gens, ga_curve["mean_best_curve"], color=CORAL, lw=2.1, label="Plain GA (No Belief) — Best Fitness")
    ax.plot(gens, ga_curve["mean_avg_curve"], color=ACCENT, lw=1.5, ls=":", label="Plain GA — Population Average")

    ax.set_title("Cultural Algorithm vs. Plain Genetic Algorithm Across Generations (9x9 Medium)")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Constraint Violations (Lower is Better; 0 = Solved)")
    ax.set_xlim(0, len(gens) - 1)
    ax.set_ylim(bottom=0)
    ax.grid(True, alpha=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CBD5E1")
    fig.savefig(os.path.join(fig_dir, "fig1_ca_vs_ga.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)

    # Figure 2: Parent Selection, Crossover, and Mutation Effects (3-panel bar chart)
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 3.2), dpi=220, constrained_layout=True)

    # Panel A: Parent Selection
    sel_keys = ["tournament", "rank", "truncation", "roulette"]
    sel_labels = ["Tourn.", "Rank", "Trunc.", "Roul."]
    sel_vals = [sel_res[k]["solve_rate_pct"] for k in sel_keys]
    bars = axes[0].bar(sel_labels, sel_vals, color=[PRIMARY, TEAL, ACCENT, SLATE], width=0.58)
    axes[0].set_title("Parent Selection")
    axes[0].set_ylabel("Solve Rate (%)")
    axes[0].set_ylim(0, 118)
    axes[0].grid(axis="y", alpha=0.5)
    for b, v in zip(bars, sel_vals):
        axes[0].text(b.get_x() + b.get_width() / 2, v + 3, f"{v:.0f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    # Panel B: Crossover
    cx_keys = ["single_point", "two_point", "uniform"]
    cx_labels = ["1-Point", "2-Point", "Uniform"]
    cx_vals = [cx_res[k]["mean_generations"] for k in cx_keys]
    bars = axes[1].bar(cx_labels, cx_vals, color=[SLATE, ACCENT, PRIMARY], width=0.55)
    axes[1].set_title("Crossover Method")
    axes[1].set_ylabel("Mean Generations")
    axes[1].set_ylim(0, max(cx_vals) * 1.25 + 5)
    axes[1].grid(axis="y", alpha=0.5)
    for b, v in zip(bars, cx_vals):
        axes[1].text(b.get_x() + b.get_width() / 2, v + max(cx_vals) * 0.03, f"{v:.1f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    # Panel C: Mutation
    mut_keys = ["swap", "inversion", "belief_guided"]
    mut_labels = ["Swap", "Inversion", "Belief-\nGuided"]
    mut_vals = [mut_res[k]["mean_final_conflicts"] for k in mut_keys]
    bars = axes[2].bar(mut_labels, mut_vals, color=[CORAL, ACCENT, TEAL], width=0.55)
    axes[2].set_title("Mutation Approach")
    axes[2].set_ylabel("Mean Final Conflicts")
    axes[2].set_ylim(0, max(mut_vals) * 1.28 + 1)
    axes[2].grid(axis="y", alpha=0.5)
    for b, v in zip(bars, mut_vals):
        axes[2].text(b.get_x() + b.get_width() / 2, v + max(mut_vals) * 0.03 + 0.1, f"{v:.2f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.savefig(os.path.join(fig_dir, "fig2_operators_ablation.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)

    # Figure 3: Population Size, Belief-Space Parameters, and Survivor Selection / Elitism
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 3.3), dpi=220, constrained_layout=True)

    # Panel A: Population Size (Mean Generations vs Runtime)
    p_keys = ["30", "60", "100", "180"]
    p_gens = [pop_res[k]["mean_generations"] for k in p_keys]
    p_rates = [pop_res[k]["solve_rate_pct"] for k in p_keys]
    bars = axes[0].bar(p_keys, p_gens, color=[SLATE, ACCENT, PRIMARY, TEAL], width=0.55)
    axes[0].set_title("Population Size")
    axes[0].set_xlabel("Population Size (N)")
    axes[0].set_ylabel("Mean Generations")
    axes[0].set_ylim(0, max(p_gens) * 1.28 + 5)
    axes[0].grid(axis="y", alpha=0.5)
    for b, g, r in zip(bars, p_gens, p_rates):
        axes[0].text(b.get_x() + b.get_width() / 2, g + max(p_gens) * 0.03, f"{g:.0f}g\n({r:.0f}%)", ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    # Panel B: Belief-Space Parameters
    b_keys = list(belief_res.keys())
    b_labels = ["No Belief", "Low\n(0.1/0.3)", "Balanced\n(0.2/0.7)", "High\n(0.4/0.95)"]
    b_vals = [belief_res[k]["mean_generations"] for k in b_keys]
    bars = axes[1].bar(b_labels, b_vals, color=[CORAL, ACCENT, PRIMARY, TEAL], width=0.58)
    axes[1].set_title("Belief-Space Settings")
    axes[1].set_ylabel("Mean Generations")
    axes[1].set_ylim(0, max(b_vals) * 1.25 + 5)
    axes[1].grid(axis="y", alpha=0.5)
    for b, v in zip(bars, b_vals):
        axes[1].text(b.get_x() + b.get_width() / 2, v + max(b_vals) * 0.03, f"{v:.1f}", ha="center", va="bottom", fontsize=8.3, fontweight="bold")

    # Panel C: Survivor Selection & Elitism
    s_keys = list(surv_res.keys())
    s_labels = ["Gen.\n(0%)", "Elite\n(5%)", "Elite\n(15%)", "Mu+Lam"]
    s_vals = [surv_res[k]["mean_generations"] for k in s_keys]
    bars = axes[2].bar(s_labels, s_vals, color=[CORAL, ACCENT, PRIMARY, TEAL], width=0.58)
    axes[2].set_title("Survivors & Elitism")
    axes[2].set_ylabel("Mean Generations")
    axes[2].set_ylim(0, max(s_vals) * 1.25 + 5)
    axes[2].grid(axis="y", alpha=0.5)
    for b, v in zip(bars, s_vals):
        axes[2].text(b.get_x() + b.get_width() / 2, v + max(s_vals) * 0.03, f"{v:.1f}", ha="center", va="bottom", fontsize=8.3, fontweight="bold")

    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.savefig(os.path.join(fig_dir, "fig3_pop_belief_elitism.png"), dpi=220, bbox_inches="tight")
    plt.close(fig)

    # Print clean summary table for report authoring
    print("=== GRID BENCHMARKS ===")
    for row in grid_bench:
        print(row)
    print("\n=== CA vs GA ===")
    print("CA:", {k: v for k, v in ca_curve.items() if not k.endswith("curve")})
    print("GA:", {k: v for k, v in ga_curve.items() if not k.endswith("curve")})
    for section in ("parent_selection", "crossover", "mutation", "population_size", "belief_space", "survivor_elitism"):
        print(f"\n=== {section.upper()} ===")
        for k, v in results[section].items():
            print(f"  {k:26s} -> solve={v['solve_rate_pct']:5.1f}%, gens={v['mean_generations']:5.1f}, conf={v['mean_final_conflicts']:4.2f}, time={v['mean_time_ms']:6.1f}ms")


if __name__ == "__main__":
    main()
