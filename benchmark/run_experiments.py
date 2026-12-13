"""
Operator / parameter experiments for the GA and the MA (one factor at a time).

Every group changes ONE setting and keeps the rest at the baseline, so the effect of
parents' selection, crossover, mutation, population size, elitism, survivors' selection
and local search can be compared fairly.

Usage (from the project root):
    python -m benchmark.run_experiments --group selection
    python -m benchmark.run_experiments --all
    python -m benchmark.run_experiments --plot        # rebuild plots/tables from saved CSVs
"""
import argparse
import csv
import os
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from utils.dataset_loader import load_or_create_dataset
from utils.board_utils import is_solution_valid
from algorithms.genetic import GeneticSolver
from algorithms.memetic import MemeticSolver

BASE = dict(
    population_size=50,
    max_generations=300,
    mutation_rate=0.1,
    crossover_rate=0.9,
    elitism=2,
    selection_method="tournament",
    crossover_method="uniform_row",
    mutation_method="swap",
    survivor_method="elitism",
)
MA_BASE = dict(
    BASE,
    local_search_steps=5,
    local_search_method="targeted",
    local_search_rate=1.0,
)

# group -> (algorithm class, [(label, overrides), ...])
GROUPS = {
    "selection": ("GA", [(s, {"selection_method": s}) for s in ("tournament", "roulette", "rank")]),
    "crossover": ("GA", [(c, {"crossover_method": c}) for c in ("uniform_row", "single_point_row", "two_point_row")]),
    "mutation": ("GA", [(m, {"mutation_method": m}) for m in ("swap", "inversion")]),
    "mutation_rate": ("GA", [(f"{r}", {"mutation_rate": r}) for r in (0.02, 0.1, 0.3)]),
    "population": ("GA", [(f"{n}", {"population_size": n}) for n in (20, 50, 100, 200)]),
    "elitism": ("GA", [(f"{e}", {"elitism": e}) for e in (0, 2, 10)]),
    "survivors": ("GA", [(s, {"survivor_method": s}) for s in ("elitism", "mu_plus_lambda")]),
    "ls_steps": ("MA", [(f"{k}", {"local_search_steps": k}) for k in (1, 5, 10, 20)]),
    "ls_type": ("MA", [(t, {"local_search_method": t}) for t in ("random", "targeted")]),
    "ls_rate": ("MA", [(f"{r}", {"local_search_rate": r}) for r in (0.25, 0.5, 1.0)]),
}


def pick_puzzles(dataset):
    """A small but hard-enough subset: 6x6 Hard + 9x9 Easy + 9x9 Medium (3 puzzles each)."""
    wanted = {(6, "Hard"), (9, "Easy"), (9, "Medium")}
    return [p for p in dataset["puzzles"] if (p["size"], p["difficulty"]) in wanted]


def run_group(group, out_dir, reps, timeout, seed_base=20261203):
    algo, variants = GROUPS[group]
    puzzles = pick_puzzles(load_or_create_dataset())
    rows = []
    for label, override in variants:
        cfg = dict(MA_BASE if algo == "MA" else BASE, **override)
        for p in puzzles:
            for rep in range(reps):
                seed = seed_base + 1000 * rep + int(p["id"].split("_")[0][1:])
                cls = MemeticSolver if algo == "MA" else GeneticSolver
                solver = cls(timeout=timeout, seed=seed, **cfg)
                board, _, m = solver.solve(p["grid"])
                rows.append(
                    dict(
                        group=group,
                        algorithm=algo,
                        setting=label,
                        puzzle=p["id"],
                        size=p["size"],
                        difficulty=p["difficulty"],
                        rep=rep,
                        solved=is_solution_valid(p["grid"], board),
                        generations=m["iterations"],
                        evaluations=m["evaluations"],
                        time_sec=round(m["time"], 4),
                        final_conflicts=m["conflicts"],
                    )
                )
        print(f"  [{group}] {label}: done")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, f"exp_{group}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def load_group(out_dir, group):
    path = os.path.join(out_dir, f"exp_{group}.csv")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summarise(rows):
    """setting -> stats, keeping the order of first appearance."""
    out = {}
    for r in rows:
        out.setdefault(r["setting"], []).append(r)
    res = {}
    for k, rs in out.items():
        n = len(rs)
        solved = [r for r in rs if r["solved"] == "True"]
        res[k] = dict(
            runs=n,
            success=100.0 * len(solved) / n,
            avg_gens=statistics.mean(int(r["generations"]) for r in rs),
            avg_evals=statistics.mean(int(r["evaluations"]) for r in rs),
            avg_time=statistics.mean(float(r["time_sec"]) for r in rs),
            avg_conf=statistics.mean(int(r["final_conflicts"]) for r in rs),
        )
    return res


def build_plots_and_tables(out_dir):
    md = [
        "# Operator & parameter experiments (one factor at a time)\n",
        "Puzzles: 6x6 Hard + 9x9 Easy + 9x9 Medium (3 each). Baseline GA: tournament(k=3), "
        "uniform_row crossover 0.9, swap mutation 0.1, pop 50, elitism 2, 300 generations. "
        "Baseline MA = GA + targeted local search (5 steps).\n",
    ]
    available = [g for g in GROUPS if load_group(out_dir, g)]
    if not available:
        return
    cols = 3
    nrows = (len(available) + cols - 1) // cols
    fig, axes = plt.subplots(nrows, cols, figsize=(14, 3.6 * nrows))
    axes = axes.flatten() if hasattr(axes, "flatten") else [axes]
    for ax in axes[len(available) :]:
        ax.axis("off")
    for ax, g in zip(axes, available):
        stats = summarise(load_group(out_dir, g))
        labels = list(stats.keys())
        ax.bar(
            labels,
            [stats[k]["success"] for k in labels],
            color="#2563EB" if GROUPS[g][0] == "MA" else "#DC2626",
        )
        ax.set_ylim(0, 105)
        ax.set_title(f"{GROUPS[g][0]}: {g}")
        ax.set_ylabel("Success rate (%)")
        ax.tick_params(axis="x", labelsize=8)
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        md.append(f"\n## {GROUPS[g][0]} - {g}\n")
        md.append("| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |")
        md.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")
        for k in labels:
            s = stats[k]
            md.append(
                f"| {k} | {s['runs']} | {s['success']:.1f} | {s['avg_gens']:.1f} | "
                f"{s['avg_evals']:.0f} | {s['avg_time']:.3f} | {s['avg_conf']:.2f} |"
            )
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "experiments_success.png"), dpi=170)
    plt.close(fig)
    with open(os.path.join(out_dir, "experiments_tables.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", choices=list(GROUPS))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--plot", action="store_true")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--timeout", type=float, default=30.0)
    args = ap.parse_args()

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(base_dir, "results", "experiments")

    groups = list(GROUPS) if args.all else ([args.group] if args.group else [])
    for g in groups:
        run_group(g, out_dir, args.reps, args.timeout)
    build_plots_and_tables(out_dir)


if __name__ == "__main__":
    main()