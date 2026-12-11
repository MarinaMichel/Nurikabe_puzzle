import time

from grid import water
from backtracking import get_connected_cells, validate_solution
from fitness import (fitness, count_2x2_water, count_water_outside_main_body,
                     clues_touch, island_of)
from evolution import evolve, get_free_cells, build_grid, DEFAULTS, empty_history


def is_strictly_valid(board, clues):
    rows, cols = len(board), len(board[0])
    if clues_touch(clues):
        return False
    for r in range(rows):
        for c in range(cols):
            if (r, c) in clues:
                if board[r][c] != clues[(r, c)]:
                    return False
            elif board[r][c] not in (water, 1):
                return False
    if count_2x2_water(board) > 0 or count_water_outside_main_body(board) > 0:
        return False
    seen = set()
    for r in range(rows):
        for c in range(cols):
            if board[r][c] != water and (r, c) not in seen:
                area = get_connected_cells(board, (r, c), lambda v, cell: v != water)
                seen |= area
                inside = [cell for cell in area if cell in clues]
                if len(inside) != 1 or len(area) != clues[inside[0]]:
                    return False
    return True


def genetic_algorithm(initial_grid, clues, population_size=None, generations=None,
                      seed=None, max_restarts=None, **options):
    free_cells = get_free_cells(initial_grid, clues)
    size = population_size or DEFAULTS["population_size"]

    if clues_touch(clues):
        board = build_grid([water] * len(free_cells), initial_grid, clues, free_cells)
        return False, board, {"fitness": fitness(board, clues), "iterations": 0,
                              "population_size": size, "history": empty_history()}

    result = evolve(initial_grid, clues, memetic=False, seed=seed, population_size=population_size,
                    generations=generations, restarts=max_restarts, **options)
    board = build_grid(result["chromosome"], initial_grid, clues, free_cells)
    solved = (result["score"] == 0 and is_strictly_valid(board, clues)
              and validate_solution(board, clues))
    return solved, board, {"fitness": result["score"], "iterations": result["generations"],
                           "population_size": size, "history": result["history"]}


def solve_puzzle_ga(grid, clues, seed=None, **options):
    start_time = time.perf_counter()
    solved, board, stats = genetic_algorithm(grid, clues, seed=seed, **options)
    if solved:
        for r in range(len(grid)):
            grid[r][:] = board[r]
    execution_time = time.perf_counter() - start_time

    print("\nSolution Found!" if solved else "\nNo Solution Found!")
    if clues_touch(clues):
        print("Two clue cells touch, so this puzzle has no solution.")
    elif not solved:
        print(f"Best penalty reached: {stats['fitness']}")
    print(f"Execution Time: {execution_time:.6f} seconds")
    return solved, execution_time
