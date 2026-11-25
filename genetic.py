"""Genetic Algorithm baseline for Nurikabe."""
import copy
import random
from local_search import fitness
from backtracking import validate_solution
from grid import water, land


def random_individual(rows, cols, clues, rng):
    grid = [[rng.choice((water, land)) for _ in range(cols)] for _ in range(rows)]
    for position, value in clues.items():
        grid[position[0]][position[1]] = value
    return grid


def genetic_algorithm(initial_grid, clues, population_size=60, generations=250,
                      crossover_rate=0.85, mutation_rate=0.04, seed=None):
    """Return (solution_found, best_grid, stats). Fitness is minimised."""
    rng = random.Random(seed)
    rows, cols = len(initial_grid), len(initial_grid[0])
    fixed = set(clues)
    population = [random_individual(rows, cols, clues, rng)
                  for _ in range(population_size)]
    population[0] = copy.deepcopy(initial_grid)
    best = min(population, key=lambda g: fitness(g, clues))
    best_score = fitness(best, clues)
    completed_generations = 0

    def tournament():
        group = rng.sample(population, min(3, len(population)))
        return min(group, key=lambda g: fitness(g, clues))

    for generation in range(1, generations + 1):
        completed_generations = generation
        scored = sorted(population, key=lambda g: fitness(g, clues))
        next_population = [copy.deepcopy(scored[0])]  # elitism
        while len(next_population) < population_size:
            p1, p2 = tournament(), tournament()
            child1, child2 = copy.deepcopy(p1), copy.deepcopy(p2)
            if rng.random() < crossover_rate:
                for r in range(rows):
                    for c in range(cols):
                        if (r, c) not in fixed and rng.random() < 0.5:
                            child1[r][c], child2[r][c] = child2[r][c], child1[r][c]
            for child in (child1, child2):
                for r in range(rows):
                    for c in range(cols):
                        if (r, c) not in fixed and rng.random() < mutation_rate:
                            child[r][c] = water if child[r][c] == land else land
                next_population.append(child)
                if len(next_population) >= population_size:
                    break
        population = next_population
        candidate = min(population, key=lambda g: fitness(g, clues))
        score = fitness(candidate, clues)
        if score < best_score:
            best, best_score = copy.deepcopy(candidate), score
        if best_score == 0 and validate_solution(best, clues):
            break

    return validate_solution(best, clues), best, {
        "fitness": best_score, "iterations": completed_generations,
        "population_size": population_size
    }
