"""Memetic Algorithm: Genetic Algorithm + Local Search."""
import copy
import random
from genetic_algorithm import random_individual
from local_search import fitness, local_search
from backtracking import validate_solution
from grid import water, land


def memetic_algorithm(initial_grid, clues, population_size=60, generations=250,
                      crossover_rate=0.85, mutation_rate=0.04,
                      local_search_fraction=0.20, local_search_steps=60, seed=None):
    rng = random.Random(seed)
    rows, cols = len(initial_grid), len(initial_grid[0])
    fixed = set(clues)
    population = [random_individual(rows, cols, clues, rng) for _ in range(population_size)]
    population[0] = copy.deepcopy(initial_grid)
    best = min(population, key=lambda g: fitness(g, clues))
    best_score = fitness(best, clues)
    local_iterations = 0
    completed = 0

    def tournament():
        return min(rng.sample(population, min(3, len(population))),
                   key=lambda g: fitness(g, clues))

    for generation in range(1, generations + 1):
        completed = generation
        ranked = sorted(population, key=lambda g: fitness(g, clues))
        next_population = [copy.deepcopy(ranked[0])]
        while len(next_population) < population_size:
            children = [copy.deepcopy(tournament()), copy.deepcopy(tournament())]
            if rng.random() < crossover_rate:
                for r in range(rows):
                    for c in range(cols):
                        if (r, c) not in fixed and rng.random() < 0.5:
                            children[0][r][c], children[1][r][c] = children[1][r][c], children[0][r][c]
            for child in children:
                for r in range(rows):
                    for c in range(cols):
                        if (r, c) not in fixed and rng.random() < mutation_rate:
                            child[r][c] = water if child[r][c] == land else land
                next_population.append(child)
                if len(next_population) == population_size:
                    break
        population = next_population

        # Apply local search to the best fraction of the new population.
        count = max(1, int(population_size * local_search_fraction))
        best_indices = sorted(range(len(population)), key=lambda i: fitness(population[i], clues))[:count]
        for index in best_indices:
            improved, _, used = local_search(population[index], clues,
                                             max_iterations=local_search_steps,
                                             seed=rng.randrange(1_000_000_000))
            population[index] = improved
            local_iterations += used

        candidate = min(population, key=lambda g: fitness(g, clues))
        score = fitness(candidate, clues)
        if score < best_score:
            best, best_score = copy.deepcopy(candidate), score
        if best_score == 0 and validate_solution(best, clues):
            break

    return validate_solution(best, clues), best, {
        "fitness": best_score, "iterations": completed,
        "local_search_iterations": local_iterations,
        "population_size": population_size
    }

