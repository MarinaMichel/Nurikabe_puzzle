import csv
import time
import tracemalloc
from pathlib import Path

from grid import create_grid, place_clues
from backtracking import backtracking
from genetic import genetic_algorithm
from memetic import memetic_algorithm
from fitness import fitness

ALGORITHMS = ("Backtracking", "Genetic Algorithm", "Memetic Algorithm")
BACKTRACKING_TIME_LIMIT = 60

DEFAULT_PUZZLES = [
    {"name": "3x3_corner_islands", "rows": 3, "cols": 3,
     "clues": {(0, 0): 1, (0, 2): 1, (2, 0): 1, (2, 2): 1}},
    {"name": "4x4_a", "rows": 4, "cols": 4, "clues": {(3, 3): 4, (0, 0): 4, (3, 1): 1}},
    {"name": "4x4_b", "rows": 4, "cols": 4, "clues": {(1, 3): 2, (0, 0): 2, (3, 0): 4}},
    {"name": "5x5_a", "rows": 5, "cols": 5, "clues": {(1, 4): 4, (3, 3): 1, (3, 0): 4}},
    {"name": "5x5_b", "rows": 5, "cols": 5,
     "clues": {(4, 2): 1, (2, 0): 2, (0, 2): 4, (1, 4): 3}},
    {"name": "6x6_a", "rows": 6, "cols": 6,
     "clues": {(3, 3): 3, (3, 0): 2, (5, 3): 3, (0, 1): 1, (4, 5): 2, (1, 5): 3}},
    {"name": "7x7_a", "rows": 7, "cols": 7,
     "clues": {(3, 2): 4, (5, 2): 1, (0, 1): 3, (6, 1): 2, (4, 5): 3, (1, 6): 2, (2, 4): 4}},
]

GA_OPTIONS = {"population_size": 60, "generations": 250, "max_restarts": 1}
MA_OPTIONS = {"population_size": 60, "generations": 250, "local_search_steps": 60}


def solve(algorithm, rows, cols, clues, seed, ga_options, ma_options):
    grid = place_clues(create_grid(rows, cols), clues)
    if algorithm == "Backtracking":
        stats = {}
        solved = backtracking(grid, clues, stats, time_limit=BACKTRACKING_TIME_LIMIT)
        return solved, grid, stats["iterations"]
    if algorithm == "Genetic Algorithm":
        solved, board, info = genetic_algorithm(grid, clues, seed=seed, **ga_options)
        return solved, board, info["iterations"]
    if algorithm == "Memetic Algorithm":
        solved, board, info = memetic_algorithm(grid, clues, seed=seed, **ma_options)
        return solved, board, info["iterations"]
    raise ValueError(f"Unknown algorithm: {algorithm}")


def run_one(algorithm, rows, cols, clues, seed=7, ga_options=None, ma_options=None):
    ga_options = GA_OPTIONS if ga_options is None else ga_options
    ma_options = MA_OPTIONS if ma_options is None else ma_options

    started = time.perf_counter()
    solved, board, iterations = solve(algorithm, rows, cols, clues, seed, ga_options, ma_options)
    elapsed = time.perf_counter() - started

    tracemalloc.start()
    try:
        solve(algorithm, rows, cols, clues, seed, ga_options, ma_options)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    final_fitness = fitness(board, clues) if solved or algorithm != "Backtracking" else None
    return {"algorithm": algorithm, "solved": bool(solved), "execution_time_sec": elapsed,
            "success_rate": 1.0 if solved else 0.0, "fitness": final_fitness,
            "iterations": iterations, "peak_memory_kb": peak / 1024}


def benchmark(puzzles, repeats=3, seed=7, ga_options=None, ma_options=None):
    records = []
    for puzzle in puzzles:
        for repeat in range(repeats):
            for algorithm in ALGORITHMS:
                record = run_one(algorithm, puzzle["rows"], puzzle["cols"], puzzle["clues"],
                                 seed=seed + repeat, ga_options=ga_options,
                                 ma_options=ma_options)
                record.update(puzzle=puzzle["name"], repeat=repeat + 1)
                records.append(record)
    return records


def average(values):
    values = [float(v) for v in values if v is not None]
    return sum(values) / len(values) if values else None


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

    try:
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
        values = [average([r[key] for r in records if r["algorithm"] == name]) or 0
                  for name in names]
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
        summary[algorithm] = {
            "success_rate": sum(r["solved"] for r in rows) / len(rows),
            "avg_execution_time_sec": average([r["execution_time_sec"] for r in rows]),
            "avg_fitness": average([r["fitness"] for r in rows]),
            "avg_iterations": average([r["iterations"] for r in rows]),
            "avg_peak_memory_kb": average([r["peak_memory_kb"] for r in rows]),
        }
    return summary


def per_puzzle_table(records):
    lines = [f"{'puzzle':<20}{'algorithm':<20}{'success':>9}{'time(s)':>10}{'iters':>8}"]
    for puzzle in dict.fromkeys(r["puzzle"] for r in records):
        for algorithm in ALGORITHMS:
            rows = [r for r in records if r["puzzle"] == puzzle and r["algorithm"] == algorithm]
            success = sum(r["solved"] for r in rows) / len(rows)
            lines.append(f"{puzzle:<20}{algorithm:<20}{success:>9.0%}"
                         f"{average([r['execution_time_sec'] for r in rows]):>10.3f}"
                         f"{average([r['iterations'] for r in rows]):>8.0f}")
    return "\n".join(lines)


def main():
    records = benchmark(DEFAULT_PUZZLES, repeats=3)
    print(per_puzzle_table(records))
    print()
    print(f"{'Algorithm':<20}{'success':>9}{'time(s)':>10}{'fitness':>9}{'iters':>8}{'mem(KB)':>10}")
    for name, s in summarize(records).items():
        fit = "-" if s["avg_fitness"] is None else f"{s['avg_fitness']:.2f}"
        print(f"{name:<20}{s['success_rate']:>9.0%}{s['avg_execution_time_sec']:>10.3f}"
              f"{fit:>9}{s['avg_iterations']:>8.0f}{s['avg_peak_memory_kb']:>10.0f}")
    print("Saved:", save_results(records))


if __name__ == "__main__":
    main()
