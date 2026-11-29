"""
Run:  python compare.py        (writes benchmark_results/benchmark_results.csv + charts)
"""
import copy
import csv
import time
import tracemalloc
from pathlib import Path

from grid import create_grid, place_clues
from backtracking import backtracking, validate_solution
from genetic import genetic_algorithm, fitness as ga_fitness
from memetic import memetic_algorithm

ALGORITHMS = ("Backtracking", "Genetic Algorithm", "Memetic Algorithm")

DEFAULT_PUZZLES = [
    {"name": "3x3_corner_islands", "rows": 3, "cols": 3,
     "clues": {(0, 0): 1, (0, 2): 1, (2, 0): 1, (2, 2): 1}},
    {"name": "4x4_a", "rows": 4, "cols": 4, "clues": {(3, 3): 4, (0, 0): 4, (3, 1): 1}},
    {"name": "4x4_b", "rows": 4, "cols": 4, "clues": {(1, 3): 2, (0, 0): 2, (3, 0): 4}},
    {"name": "5x5_a", "rows": 5, "cols": 5, "clues": {(1, 4): 4, (3, 3): 1, (3, 0): 4}},
]


def run_one(algorithm, rows, cols, clues, seed=7, ga_options=None, ma_options=None):
    ga_options, ma_options = ga_options or {}, ma_options or {}
    grid = place_clues(create_grid(rows, cols), clues)
    stats = {"iterations": 0}
    tracemalloc.start()
    started = time.perf_counter()
    try:
        if algorithm == "Backtracking":
            solved = backtracking(grid, clues, stats)
            best_grid = copy.deepcopy(grid)
            fit = 0 if solved and validate_solution(best_grid, clues) else None
            iterations = stats["iterations"]
        elif algorithm == "Genetic Algorithm":
            solved, best_grid, info = genetic_algorithm(grid, clues, seed=seed, **ga_options)
            iterations = info["iterations"]
            fit = ga_fitness(best_grid, clues)   # one common penalty scale
        elif algorithm == "Memetic Algorithm":
            solved, best_grid, info = memetic_algorithm(grid, clues, seed=seed, **ma_options)
            iterations = info["iterations"]
            fit = ga_fitness(best_grid, clues)
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")
        elapsed = time.perf_counter() - started
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return {"algorithm": algorithm, "solved": bool(solved), "execution_time_sec": elapsed,
            "success_rate": 1.0 if solved else 0.0, "fitness": fit,
            "iterations": iterations, "peak_memory_kb": peak / 1024, "solution": best_grid}


def benchmark(puzzles, repeats=3, seed=7, ga_options=None, ma_options=None):
    """puzzles: iterable of {'name', 'rows', 'cols', 'clues': {(r, c): size}}."""
    records = []
    for puzzle in puzzles:
        for repeat in range(repeats):
            for algorithm in ALGORITHMS:
                result = run_one(algorithm, puzzle["rows"], puzzle["cols"], puzzle["clues"],
                                 seed=seed + repeat, ga_options=ga_options, ma_options=ma_options)
                record = {k: v for k, v in result.items() if k != "solution"}
                record.update(puzzle=puzzle["name"], repeat=repeat + 1)
                records.append(record)
    return records


def save_results(records, output_dir="benchmark_results"):
    if not records:
        raise ValueError("No benchmark records to save.")
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    csv_path = output / "benchmark_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    try:  # charts are optional; the CSV is always written
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return str(csv_path)

    metrics = [("execution_time_sec", "Execution Time (seconds)"),
               ("success_rate", "Success Rate"), ("fitness", "Fitness (lower is better)"),
               ("iterations", "Iterations"), ("peak_memory_kb", "Peak Memory (KB)")]
    names = sorted({r["algorithm"] for r in records})
    for key, label in metrics:
        values = []
        for name in names:
            nums = [float(r[key]) for r in records if r["algorithm"] == name and r[key] is not None]
            values.append(sum(nums) / len(nums) if nums else 0)
        plt.figure()
        plt.bar(names, values)
        plt.ylabel(label)
        plt.title(label + " Comparison")
        plt.xticks(rotation=15, ha="right")
        plt.tight_layout()
        plt.savefig(output / f"{key}.png", dpi=160)
        plt.close()
    return str(csv_path)


def summarize(records):
    summary = {}
    for algorithm in sorted({r["algorithm"] for r in records}):
        rows = [r for r in records if r["algorithm"] == algorithm]
        n = len(rows)
        summary[algorithm] = {
            "success_rate": sum(r["solved"] for r in rows) / n,
            "avg_execution_time_sec": sum(r["execution_time_sec"] for r in rows) / n,
            "avg_fitness": sum((r["fitness"] or 0) for r in rows) / n,
            "avg_iterations": sum(r["iterations"] for r in rows) / n,
            "avg_peak_memory_kb": sum(r["peak_memory_kb"] for r in rows) / n,
        }
    return summary


def main():
    records = benchmark(DEFAULT_PUZZLES, repeats=3,
                        ga_options={},   # GA uses the defaults in genetic.py
                        ma_options={"population_size": 60, "generations": 250,
                                    "local_search_steps": 60})
    print(f"{'Algorithm':<20}{'success':>9}{'time(s)':>10}{'fitness':>9}{'iters':>8}{'mem(KB)':>10}")
    for name, s in summarize(records).items():
        print(f"{name:<20}{s['success_rate']:>9.0%}{s['avg_execution_time_sec']:>10.3f}"
              f"{s['avg_fitness']:>9.2f}{s['avg_iterations']:>8.0f}{s['avg_peak_memory_kb']:>10.0f}")
    print("Saved:", save_results(records))


if __name__ == "__main__":
    main()

