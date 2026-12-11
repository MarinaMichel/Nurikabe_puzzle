from grid import water
from backtracking import validate_solution
from fitness import fitness, clues_touch
from evolution import evolve, get_free_cells, build_grid, MEMETIC_DEFAULTS, empty_history
from genetic import is_strictly_valid


def memetic_algorithm(initial_grid, clues, population_size=None, generations=None, seed=None,
                      crossover_rate=None, mutation_rate=None, local_search_fraction=None,
                      local_search_steps=None, **options):
    size = population_size or MEMETIC_DEFAULTS["population_size"]
    free_cells = get_free_cells(initial_grid, clues)

    if clues_touch(clues):
        board = build_grid([water] * len(free_cells), initial_grid, clues, free_cells)
        return False, board, {"fitness": fitness(board, clues), "iterations": 0,
                              "local_search_iterations": 0, "population_size": size,
                              "history": empty_history()}

    result = evolve(initial_grid, clues, memetic=True, seed=seed, population_size=population_size,
                    generations=generations, crossover_rate=crossover_rate,
                    mutation_rate=mutation_rate, local_search_fraction=local_search_fraction,
                    local_search_steps=local_search_steps, **options)
    board = build_grid(result["chromosome"], initial_grid, clues, free_cells)
    solved = (result["score"] == 0 and is_strictly_valid(board, clues)
              and validate_solution(board, clues))
    return solved, board, {"fitness": result["score"], "iterations": result["generations"],
                           "local_search_iterations": result["local_search_iterations"],
                           "population_size": size, "history": result["history"]}
