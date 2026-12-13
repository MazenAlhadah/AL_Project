import csv
import json
import os
import statistics
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from utils.dataset_loader import load_or_create_dataset
from utils.board_utils import is_solution_valid
from algorithms.backtracking import BacktrackingSolver
from algorithms.genetic import GeneticSolver
from algorithms.memetic import MemeticSolver


BENCHMARK_CONFIG = {
    "puzzles_count": 27,
    "algorithms": ["Backtracking", "GA", "MA"],
    "repetitions": 3,
    "total_runs": 243,
    "population_size": 50,
    "max_generations": 300,
    "mutation_rate": 0.1,
    "crossover_rate": 0.9,
    "elitism": 2,
    "local_search_rate": 1.0,
    "local_search_steps": 5,
    "seed_base": 20261203,
    "timeout": 30.0,
}


def run_all_benchmarks(output_dir: str | None = None, config: dict | None = None) -> dict:
    cfg = dict(BENCHMARK_CONFIG)
    if config:
        cfg.update(config)

    if output_dir is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        output_dir = os.path.join(base_dir, "results")
    os.makedirs(output_dir, exist_ok=True)

    dataset = load_or_create_dataset(seed_base=cfg["seed_base"])
    puzzles = dataset["puzzles"]
    assert len(puzzles) == cfg["puzzles_count"], f"Expected {cfg['puzzles_count']} puzzles, got {len(puzzles)}"

    raw_rows = []
    convergence_traces = {
        "GA": {"best": {}, "avg": {}},
        "MA": {"best": {}, "avg": {}},
    }
    run_counter = 0

    for puzzle in puzzles:
        p_id = puzzle["id"]
        size = puzzle["size"]
        diff = puzzle["difficulty"]
        grid = puzzle["grid"]

        for algo in cfg["algorithms"]:
            for rep in range(1, cfg["repetitions"] + 1):
                run_counter += 1
                run_seed = cfg["seed_base"] + run_counter

                if algo == "Backtracking":
                    solver = BacktrackingSolver(timeout=cfg["timeout"], max_recorded_frames=50)
                elif algo == "GA":
                    solver = GeneticSolver(
                        population_size=cfg["population_size"],
                        max_generations=cfg["max_generations"],
                        mutation_rate=cfg["mutation_rate"],
                        crossover_rate=cfg["crossover_rate"],
                        elitism=cfg["elitism"],
                        timeout=cfg["timeout"],
                        seed=run_seed,
                    )
                elif algo == "MA":
                    solver = MemeticSolver(
                        population_size=cfg["population_size"],
                        max_generations=cfg["max_generations"],
                        mutation_rate=cfg["mutation_rate"],
                        crossover_rate=cfg["crossover_rate"],
                        elitism=cfg["elitism"],
                        local_search_rate=cfg["local_search_rate"],
                        local_search_steps=cfg["local_search_steps"],
                        timeout=cfg["timeout"],
                        seed=run_seed,
                    )
                else:
                    raise ValueError(f"Unknown algorithm: {algo}")

                final_board, _, metrics = solver.solve(grid)
                verified_solved = is_solution_valid(grid, final_board)

                raw_rows.append(
                    {
                        "run_id": run_counter,
                        "puzzle_id": p_id,
                        "size": size,
                        "difficulty": diff,
                        "algorithm": algo,
                        "repetition": rep,
                        "seed": run_seed,
                        "reported_solved": metrics["solved"],
                        "verified_solved": verified_solved,
                        "time_sec": round(metrics["time"], 6),
                        "iterations": metrics["iterations"],
                        "evaluations": metrics.get("evaluations", metrics["iterations"]),
                        "final_conflicts": metrics["conflicts"],
                        "status": metrics["status"],
                    }
                )

                if algo in ("GA", "MA") and metrics.get("history"):
                    convergence_traces[algo]["best"].setdefault(size, []).append(metrics["history"])
                    if metrics.get("avg_history"):
                        convergence_traces[algo]["avg"].setdefault(size, []).append(metrics["avg_history"])

    raw_csv_path = os.path.join(output_dir, "benchmark_raw_243.csv")
    with open(raw_csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(raw_rows[0].keys()))
        writer.writeheader()
        writer.writerows(raw_rows)

    summary_rows = []
    for algo in cfg["algorithms"]:
        for size in (4, 6, 9):
            for diff in ("Easy", "Medium", "Hard"):
                subset = [r for r in raw_rows if r["algorithm"] == algo and r["size"] == size and r["difficulty"] == diff]
                n = len(subset)
                solved_cnt = sum(1 for r in subset if r["verified_solved"])
                times = [r["time_sec"] for r in subset]
                iters = [r["iterations"] for r in subset]
                evals = [r["evaluations"] for r in subset]
                confs = [r["final_conflicts"] for r in subset]
                summary_rows.append(
                    {
                        "algorithm": algo,
                        "size": f"{size}x{size}",
                        "difficulty": diff,
                        "runs": n,
                        "solved_count": solved_cnt,
                        "success_rate_pct": round((solved_cnt / n) * 100.0, 2) if n else 0.0,
                        "avg_time_sec": round(statistics.mean(times), 6),
                        "std_time_sec": round(statistics.pstdev(times), 6),
                        "avg_iterations": round(statistics.mean(iters), 2),
                        "avg_evaluations": round(statistics.mean(evals), 2),
                        "avg_final_conflicts": round(statistics.mean(confs), 2),
                    }
                )

    overall_summary = {}
    for algo in cfg["algorithms"]:
        subset = [r for r in raw_rows if r["algorithm"] == algo]
        n = len(subset)
        solved_cnt = sum(1 for r in subset if r["verified_solved"])
        overall_summary[algo] = {
            "total_runs": n,
            "verified_solved": solved_cnt,
            "success_rate_pct": round((solved_cnt / n) * 100.0, 2),
            "avg_time_sec": round(statistics.mean(r["time_sec"] for r in subset), 6),
            "avg_iterations": round(statistics.mean(r["iterations"] for r in subset), 2),
            "avg_evaluations": round(statistics.mean(r["evaluations"] for r in subset), 2),
            "avg_final_conflicts": round(statistics.mean(r["final_conflicts"] for r in subset), 2),
        }

    summary_csv_path = os.path.join(output_dir, "benchmark_summary.csv")
    with open(summary_csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

    summary_json_path = os.path.join(output_dir, "benchmark_summary.json")
    full_json = {
        "config": cfg,
        "total_runs_executed": len(raw_rows),
        "overall_by_algorithm": overall_summary,
        "grouped_breakdown": summary_rows,
    }
    with open(summary_json_path, "w", encoding="utf-8") as f:
        json.dump(full_json, f, indent=2)

    _save_plots(output_dir, convergence_traces, summary_rows)
    return full_json


def _mean_curve(traces: list[list[float]]) -> list[float]:
    max_len = max(len(t) for t in traces)
    padded = [t + [t[-1]] * (max_len - len(t)) for t in traces]
    return [sum(step_vals) / len(step_vals) for step_vals in zip(*padded)]


def _save_single_algo_plot(output_dir: str, algo: str, algo_traces: dict, color: str, filename: str):
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    for idx, size in enumerate((4, 6, 9)):
        ax = axes[idx]
        best_traces = algo_traces["best"].get(size, [])
        avg_traces = algo_traces["avg"].get(size, [])
        if best_traces:
            best_curve = _mean_curve(best_traces)
            ax.plot(range(len(best_curve)), best_curve, label="Best Conflicts", color=color, linewidth=2)
        if avg_traces:
            avg_curve = _mean_curve(avg_traces)
            ax.plot(range(len(avg_curve)), avg_curve, label="Population Avg", color="#64748B", linestyle="--", linewidth=1.6)
        ax.set_title(f"{algo} — {size}x{size} Convergence")
        ax.set_xlabel("Generation")
        ax.set_ylabel("Mean Conflicts")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, filename), dpi=200)
    plt.close(fig)


def _save_plots(output_dir: str, convergence_traces: dict, summary_rows: list[dict]):
    # 1. Separate GA and MA convergence plots (Best + Population Average)
    _save_single_algo_plot(output_dir, "GA", convergence_traces["GA"], "#DC2626", "convergence_ga.png")
    _save_single_algo_plot(output_dir, "MA", convergence_traces["MA"], "#2563EB", "convergence_ma.png")

    # 2. Combined GA vs MA Convergence Curve
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    for idx, size in enumerate((4, 6, 9)):
        ax = axes[idx]
        for algo, color in (("GA", "#DC2626"), ("MA", "#2563EB")):
            traces = convergence_traces[algo]["best"].get(size, [])
            if traces:
                avg_curve = _mean_curve(traces)
                ax.plot(range(len(avg_curve)), avg_curve, label=f"{algo} (Best)", color=color, linewidth=2)
        ax.set_title(f"{size}x{size} GA vs MA Best Convergence")
        ax.set_xlabel("Generation")
        ax.set_ylabel("Mean Conflicts")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "convergence_ga_vs_ma.png"), dpi=200)
    plt.close(fig)

    # 3. Success Rate by Size Bar Chart
    fig2, ax2 = plt.subplots(figsize=(7.5, 4.5))
    sizes = ["4x4", "6x6", "9x9"]
    x = range(len(sizes))
    width = 0.25
    for i, (algo, color) in enumerate((("Backtracking", "#059669"), ("GA", "#DC2626"), ("MA", "#2563EB"))):
        rates = []
        for s in sizes:
            rows = [r for r in summary_rows if r["algorithm"] == algo and r["size"] == s]
            total_s = sum(r["solved_count"] for r in rows)
            total_r = sum(r["runs"] for r in rows)
            rates.append((total_s / total_r) * 100.0 if total_r else 0.0)
        ax2.bar([pos + (i - 1) * width for pos in x], rates, width=width, label=algo, color=color)

    ax2.set_xticks(list(x))
    ax2.set_xticklabels(sizes)
    ax2.set_ylim(0, 110)
    ax2.set_ylabel("Verified Success Rate (%)")
    ax2.set_title("Success Rate Across Grid Sizes (243 Benchmark Runs)")
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    ax2.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "success_rate_by_size.png"), dpi=200)
    plt.close(fig2)


if __name__ == "__main__":
    summary = run_all_benchmarks()
    print(f"Completed {summary['total_runs_executed']} benchmark runs successfully.")
    for algo, stats in summary["overall_by_algorithm"].items():
        print(
            f"  {algo:13s} -> Success: {stats['success_rate_pct']:6.2f}% | "
            f"Avg Time: {stats['avg_time_sec']:.5f}s | Avg Evals: {stats['avg_evaluations']:.1f} | "
            f"Avg Conflicts: {stats['avg_final_conflicts']:.2f}"
        )