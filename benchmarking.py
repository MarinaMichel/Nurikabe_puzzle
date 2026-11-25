"""Run comparable Backtracking, GA and MA experiments on identical puzzles."""
import copy
import csv
import time
import tracemalloc
from pathlib import Path
from grid import create_grid, place_clues
from backtracking import backtracking, validate_solution
from genetic_algorithm import genetic_algorithm
from memetic_algorithm import memetic_algorithm



def run_one(algorithm, rows, cols, clues, seed=7, ga_options=None, ma_options=None):
    ga_options, ma_options = ga_options or {}, ma_options or {}
    grid = create_grid(rows, cols)
    place_clues(grid, clues)
    stats = {"iterations": 0}
    tracemalloc.start()
    started = time.perf_counter()
    if algorithm == "Backtracking":
        solved = backtracking(grid, clues, stats)
        best_grid = copy.deepcopy(grid)
        score = 0 if solved and validate_solution(best_grid, clues) else None
        iterations = stats["iterations"]
    elif algorithm == "Genetic Algorithm":
        solved, best_grid, result = genetic_algorithm(grid, clues, seed=seed, **ga_options)
        score, iterations = result["fitness"], result["iterations"]
    elif algorithm == "Memetic Algorithm":
        solved, best_grid, result = memetic_algorithm(grid, clues, seed=seed, **ma_options)
        score, iterations = result["fitness"], result["iterations"]
    else:
        tracemalloc.stop()
        raise ValueError(f"Unknown algorithm: {algorithm}")
    elapsed = time.perf_counter() - started
    _, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {
        "algorithm": algorithm, "solved": bool(solved), "execution_time_sec": elapsed,
        "success_rate": 1.0 if solved else 0.0, "fitness": score,
        "iterations": iterations, "peak_memory_kb": peak_memory / 1024,
        "solution": best_grid
    }


def benchmark(puzzles, repeats=3, seed=7, ga_options=None, ma_options=None):
    """puzzles: iterable of {'name': str, 'rows': int, 'cols': int, 'clues': {(r,c): size}}."""
    records = []
    algorithms = ("Backtracking", "Genetic Algorithm", "Memetic Algorithm")
    for puzzle in puzzles:
        for repeat in range(repeats):
            for algorithm in algorithms:
                result = run_one(algorithm, puzzle["rows"], puzzle["cols"], puzzle["clues"],
                                 seed=seed + repeat, ga_options=ga_options, ma_options=ma_options)
                records.append({k: v for k, v in result.items() if k != "solution"} |
                               {"puzzle": puzzle["name"], "repeat": repeat + 1})
    return records


def save_results(records, output_dir="benchmark_results"):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    if not records:
        raise ValueError("No benchmark records to save.")
    csv_path = output / "benchmark_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    # Optional charts; CSV remains available if matplotlib is not installed.
    try:
        import matplotlib.pyplot as plt
        metrics = [("execution_time_sec", "Execution Time (seconds)"),
                   ("success_rate", "Success Rate"), ("fitness", "Fitness (lower is better)"),
                   ("iterations", "Iterations"), ("peak_memory_kb", "Peak Memory (KB)")]
        names = sorted({row["algorithm"] for row in records})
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
    except ImportError:
        pass
    return str(csv_path)


def summarize(records):
    summary = {}
    for algorithm in sorted({r["algorithm"] for r in records}):
        rows = [r for r in records if r["algorithm"] == algorithm]
        summary[algorithm] = {
            "success_rate": sum(r["solved"] for r in rows) / len(rows),
            "avg_execution_time_sec": sum(r["execution_time_sec"] for r in rows) / len(rows),
            "avg_fitness": sum((r["fitness"] or 0) for r in rows) / len(rows),
            "avg_iterations": sum(r["iterations"] for r in rows) / len(rows),
            "avg_peak_memory_kb": sum(r["peak_memory_kb"] for r in rows) / len(rows)
        }
    return summary


if __name__ == "__main__":
    # Tiny deterministic smoke-test puzzle: four 1-cell islands at the corners.
    sample_puzzles = [{"name": "3x3_corner_islands", "rows": 3, "cols": 3,
                       "clues": {(0, 0): 1, (0, 2): 1, (2, 0): 1, (2, 2): 1}}]
    results = benchmark(sample_puzzles, repeats=2,
                        ga_options={"population_size": 35, "generations": 100},
                        ma_options={"population_size": 35, "generations": 100,
                                    "local_search_steps": 35})
    print(summarize(results))
    print("Saved:", save_results(results))
