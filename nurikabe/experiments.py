import csv
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from grid import create_grid, place_clues
from genetic import genetic_algorithm
from memetic import memetic_algorithm

OUTPUT_DIR = Path("experiment_results")

PUZZLES = {
    "5x5_a": (5, {(1, 4): 4, (3, 3): 1, (3, 0): 4}),
    "5x5_b": (5, {(4, 2): 1, (2, 0): 2, (0, 2): 4, (1, 4): 3}),
    "6x6_a": (6, {(3, 3): 3, (3, 0): 2, (5, 3): 3, (0, 1): 1, (4, 5): 2, (1, 3): 3}),
}
PLOT_PUZZLE = "6x6_a"
BASE = {"population_size": 60, "generations": 150}

EXPERIMENTS = [
    ("Parent selection", "GA", "selection", ["tournament", "roulette", "rank"]),
    ("Crossover", "GA", "crossover", ["uniform", "one_point", "two_point", "none"]),
    ("Mutation operator", "GA", "mutation", ["bit_flip", "swap", "adaptive"]),
    ("Mutation rate", "GA", "mutation_rate", [0.005, 0.02, 0.05, 0.15]),
    ("Survivor selection", "GA", "survivors", ["generational", "mu_plus_lambda"]),
    ("Elitism", "GA", "elite_count", [0, 1, 4, 10]),
    ("Population size", "GA", "population_size", [20, 60, 150]),
    ("Local search steps (0 = plain GA)", "MA", "local_search_steps", [0, 20, 60]),
    ("Local search fraction", "MA", "local_search_fraction", [0.1, 0.2, 0.5]),
]


def run(algorithm, puzzle, seed, **options):
    size, clues = PUZZLES[puzzle]
    grid = place_clues(create_grid(size, size), clues)
    settings = dict(BASE)
    settings.update(options)
    started = time.perf_counter()
    if algorithm == "GA":
        solved, _, stats = genetic_algorithm(grid, clues, seed=seed, max_restarts=1, **settings)
    else:
        solved, _, stats = memetic_algorithm(grid, clues, seed=seed, **settings)
    return {"solved": solved, "generations": stats["iterations"], "fitness": stats["fitness"],
            "seconds": time.perf_counter() - started, "history": stats["history"]}


def run_experiments(seeds):
    records = []
    for title, algorithm, option, values in EXPERIMENTS:
        for value in values:
            for puzzle in PUZZLES:
                for seed in range(seeds):
                    result = run(algorithm, puzzle, seed, **{option: value})
                    records.append({"experiment": title, "algorithm": algorithm,
                                    "option": option, "value": value, "puzzle": puzzle,
                                    "seed": seed, "solved": int(result["solved"]),
                                    "generations": result["generations"],
                                    "final_fitness": result["fitness"],
                                    "seconds": round(result["seconds"], 3)})
        print("done:", title, flush=True)
    return records


def mean(values):
    return sum(values) / len(values)


def summarize(records):
    groups = {}
    for r in records:
        groups.setdefault((r["experiment"], r["value"]), []).append(r)
    rows = []
    for (title, value), items in groups.items():
        rows.append({"experiment": title, "value": value, "runs": len(items),
                     "success_rate": mean([i["solved"] for i in items]),
                     "avg_generations": mean([i["generations"] for i in items]),
                     "avg_final_fitness": mean([i["final_fitness"] for i in items]),
                     "avg_seconds": mean([i["seconds"] for i in items])})
    return rows


def save_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def plot_experiments(summary):
    for title, _, _, _ in EXPERIMENTS:
        rows = [r for r in summary if r["experiment"] == title]
        labels = [str(r["value"]) for r in rows]
        figure, axes = plt.subplots(1, 3, figsize=(12, 3.6))
        for axis, key, label in zip(axes, ("success_rate", "avg_generations", "avg_final_fitness"),
                                    ("Success rate", "Average generations", "Average final fitness")):
            axis.bar(labels, [r[key] for r in rows])
            axis.set_title(label)
            axis.tick_params(axis="x", rotation=20)
        figure.suptitle(title)
        figure.tight_layout()
        name = title.split(" (")[0].lower().replace(" ", "_")
        figure.savefig(OUTPUT_DIR / f"{name}.png", dpi=140)
        plt.close(figure)


def padded(curve, length):
    return curve + [curve[-1]] * (length - len(curve))


def plot_generations(seeds):
    for algorithm, name in (("GA", "Genetic Algorithm"), ("MA", "Memetic Algorithm")):
        histories = [run(algorithm, PLOT_PUZZLE, seed)["history"] for seed in range(seeds)]
        length = max(len(h["best"]) for h in histories)
        best = [padded(h["best"], length) for h in histories]
        average = [padded(h["mean"], length) for h in histories]
        plt.figure(figsize=(7, 4))
        for curve in best:
            plt.plot(curve, color="tab:blue", alpha=0.25)
        plt.plot([mean(col) for col in zip(*best)], color="tab:blue", linewidth=2.5,
                 label="best fitness (mean of runs)")
        plt.plot([mean(col) for col in zip(*average)], color="tab:orange", linestyle="--",
                 label="population mean (mean of runs)")
        plt.xlabel("Generation")
        plt.ylabel("Fitness (lower is better)")
        plt.title(f"{name}: fitness per generation on {PLOT_PUZZLE} ({seeds} runs)")
        plt.legend()
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / f"{algorithm.lower()}_generations.png", dpi=150)
        plt.close()


def main():
    quick = "--quick" in sys.argv
    seeds = 3 if quick else 8
    OUTPUT_DIR.mkdir(exist_ok=True)
    plot_generations(seeds)
    print("generation plots saved")
    records = run_experiments(seeds)
    summary = summarize(records)
    save_csv(OUTPUT_DIR / "experiment_runs.csv", records)
    save_csv(OUTPUT_DIR / "experiment_summary.csv", summary)
    plot_experiments(summary)
    for row in summary:
        print(f"{row['experiment']:<36}{str(row['value']):<14}{row['success_rate']:>6.0%}"
              f"{row['avg_generations']:>8.0f}{row['avg_final_fitness']:>8.2f}"
              f"{row['avg_seconds']:>8.2f}s")


if __name__ == "__main__":
    main()
