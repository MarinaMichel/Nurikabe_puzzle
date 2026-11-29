"""Memetic Algorithm: Genetic Algorithm + Local Search."""
import copy
import random
from genetic import clues_touch
from local_search import fitness, local_search
from backtracking import validate_solution
from grid import unknown, water, land


def random_individual(rows, cols, clues, rng):
    grid = [[rng.choice((water, land)) for _ in range(cols)] for _ in range(rows)]
    for (r, c), value in clues.items():
        grid[r][c] = value
    return grid


def seed_individual(initial_grid):
    """Copy of the starting grid with unknown cells set to water."""
    return [[water if v == unknown else v for v in row] for row in initial_grid]


def next_generation(population, scores, clues, rng, crossover_rate, mutation_rate):
    """Elitism + tournament selection + uniform crossover + bit-flip mutation."""
    size = len(population)
    rows, cols = len(population[0]), len(population[0][0])

    def pick():
        group = rng.sample(range(size), min(3, size))
        return population[min(group, key=scores.__getitem__)]

    elite = population[min(range(size), key=scores.__getitem__)]
    new_population = [copy.deepcopy(elite)]
    while len(new_population) < size:
        child1, child2 = copy.deepcopy(pick()), copy.deepcopy(pick())
        if rng.random() < crossover_rate:
            for r in range(rows):
                for c in range(cols):
                    if (r, c) not in clues and rng.random() < 0.5:
                        child1[r][c], child2[r][c] = child2[r][c], child1[r][c]
        for child in (child1, child2):
            for r in range(rows):
                for c in range(cols):
                    if (r, c) not in clues and rng.random() < mutation_rate:
                        child[r][c] = water if child[r][c] == land else land
            new_population.append(child)
            if len(new_population) >= size:
                break
    return new_population


def memetic_algorithm(initial_grid, clues, population_size=60, generations=250,
                      crossover_rate=0.85, mutation_rate=0.04,
                      local_search_fraction=0.20, local_search_steps=60, seed=None):
    """Return (solution_found, best_grid, stats)."""
    rng = random.Random(seed)
    rows, cols = len(initial_grid), len(initial_grid[0])

    if clues_touch(clues):  # unsolvable: bail out immediately
        board = seed_individual(initial_grid)
        return False, board, {"fitness": fitness(board, clues), "iterations": 0,
                              "local_search_iterations": 0, "population_size": population_size}

    population = [random_individual(rows, cols, clues, rng) for _ in range(population_size)]
    population[0] = seed_individual(initial_grid)
    scores = [fitness(g, clues) for g in population]
    b = min(range(len(scores)), key=scores.__getitem__)
    best, best_score = copy.deepcopy(population[b]), scores[b]
    local_iterations = 0
    completed = 0
    count = max(1, int(population_size * local_search_fraction))

    for generation in range(1, generations + 1):
        completed = generation
        population = next_generation(population, scores, clues, rng,
                                     crossover_rate, mutation_rate)
        scores = [fitness(g, clues) for g in population]

        # Local search on the best fraction of the new population (Lamarckian).
        for index in sorted(range(len(population)), key=scores.__getitem__)[:count]:
            improved, new_score, used = local_search(
                population[index], clues, max_iterations=local_search_steps,
                seed=rng.randrange(1_000_000_000))
            population[index], scores[index] = improved, new_score
            local_iterations += used

        b = min(range(len(scores)), key=scores.__getitem__)
        if scores[b] < best_score:
            best, best_score = copy.deepcopy(population[b]), scores[b]
        if best_score == 0 and validate_solution(best, clues):
            break

    return validate_solution(best, clues), best, {
        "fitness": best_score, "iterations": completed,
        "local_search_iterations": local_iterations, "population_size": population_size}

