import random
from grid import water, land
from fitness import fitness
from local_search import local_search
from operators import make_selector, crossover, mutate, SELECTIONS, CROSSOVERS, MUTATIONS, SURVIVORS

DEFAULTS = {"population_size": 150, "generations": 400, "restarts": 20,
            "selection": "tournament", "tournament_size": 4,
            "crossover": "uniform", "crossover_rate": 0.9,
            "mutation": "bit_flip", "mutation_rate": None,
            "survivors": "generational", "elite_count": 4, "stall_limit": 80}
MEMETIC_DEFAULTS = dict(DEFAULTS, population_size=60, generations=250, restarts=1,
                        crossover_rate=0.85, local_search_fraction=0.20, local_search_steps=60)


def get_free_cells(grid, clues):
    return [(r, c) for r in range(len(grid)) for c in range(len(grid[0])) if (r, c) not in clues]


def build_grid(chromosome, grid, clues, free_cells):
    new_grid = [row[:] for row in grid]
    for (r, c), gene in zip(free_cells, chromosome):
        new_grid[r][c] = gene
    for (r, c), value in clues.items():
        new_grid[r][c] = value
    return new_grid


def empty_history():
    return {"best": [], "mean": [], "best_so_far": [], "restarts": []}


def evolve(grid, clues, memetic=False, seed=None, **options):
    cfg = dict(MEMETIC_DEFAULTS if memetic else DEFAULTS)
    bad = set(options) - set(MEMETIC_DEFAULTS)
    if bad:
        raise TypeError(f"Unknown option(s): {sorted(bad)}")
    cfg.update({k: v for k, v in options.items() if v is not None})
    for key, allowed in (("selection", SELECTIONS), ("crossover", CROSSOVERS),
                         ("mutation", MUTATIONS), ("survivors", SURVIVORS)):
        if cfg[key] not in allowed:
            raise ValueError(f"{key} must be one of {allowed}")

    rng = random.Random(seed)
    free_cells = get_free_cells(grid, clues)
    n = len(free_cells)
    history = empty_history()
    if n == 0:
        board = build_grid([], grid, clues, free_cells)
        return {"chromosome": [], "score": fitness(board, clues), "generations": 0,
                "local_search_iterations": 0, "history": history, "config": cfg}

    pop_size = cfg["population_size"]
    elite = min(cfg["elite_count"], pop_size)
    needed_land = sum(clues.values()) - len(clues)
    land_probability = min(max(needed_land / n, 0.05), 0.95)
    rate = cfg["mutation_rate"] or max(1.0 / n, 0.01)
    ls_count = max(1, int(pop_size * cfg["local_search_fraction"])) if memetic else 0

    def evaluate(ch):
        return fitness(build_grid(ch, grid, clues, free_cells), clues)

    overall_best, overall_score = None, float("inf")
    generations_used = ls_iterations = 0

    for _ in range(cfg["restarts"]):
        history["restarts"].append(generations_used)
        population = [[land if rng.random() < land_probability else water for _ in range(n)]
                      for _ in range(pop_size)]
        scores = [evaluate(ch) for ch in population]
        run_best, stall = float("inf"), 0

        for _ in range(cfg["generations"]):
            generations_used += 1
            order = sorted(range(len(population)), key=scores.__getitem__)
            top = scores[order[0]]
            history["best"].append(top)
            history["mean"].append(sum(scores) / len(scores))
            if top < run_best:
                run_best, stall = top, 0
            else:
                stall += 1
            if top < overall_score:
                overall_score, overall_best = top, population[order[0]][:]
            history["best_so_far"].append(overall_score)
            if overall_score == 0 or stall >= cfg["stall_limit"]:
                break

            select = make_selector(cfg["selection"], scores, rng, cfg["tournament_size"])
            n_off = pop_size if cfg["survivors"] == "mu_plus_lambda" else pop_size - elite
            offspring = []
            while len(offspring) < n_off:
                c1, c2 = crossover(population[select()], population[select()],
                                   cfg["crossover"], cfg["crossover_rate"], rng)
                offspring.append(mutate(c1, cfg["mutation"], rate, rng, 1 + stall / 10))
                if len(offspring) < n_off:
                    offspring.append(mutate(c2, cfg["mutation"], rate, rng, 1 + stall / 10))
            off_scores = [evaluate(ch) for ch in offspring]

            if memetic and cfg["local_search_steps"] > 0:
                for i in sorted(range(len(offspring)), key=off_scores.__getitem__)[:ls_count]:
                    board = build_grid(offspring[i], grid, clues, free_cells)
                    improved, new_score, used = local_search(
                        board, clues, max_iterations=cfg["local_search_steps"],
                        seed=rng.randrange(1_000_000_000))
                    ls_iterations += used
                    offspring[i] = [improved[r][c] for r, c in free_cells]
                    off_scores[i] = new_score

            if cfg["survivors"] == "mu_plus_lambda":
                merged, merged_scores = population + offspring, scores + off_scores
                keep = sorted(range(len(merged)), key=merged_scores.__getitem__)[:pop_size]
                population = [merged[i] for i in keep]
                scores = [merged_scores[i] for i in keep]
            else:
                population = [population[i][:] for i in order[:elite]] + offspring
                scores = [scores[i] for i in order[:elite]] + off_scores

        best_i = min(range(len(scores)), key=scores.__getitem__)
        if scores[best_i] < overall_score:
            overall_score, overall_best = scores[best_i], population[best_i][:]
        if overall_score == 0:
            break

    if overall_best is None:
        overall_best = [water] * n
    return {"chromosome": overall_best, "score": overall_score, "generations": generations_used,
            "local_search_iterations": ls_iterations, "history": history, "config": cfg}
