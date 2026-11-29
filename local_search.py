"""Hill-climbing Local Search for the Nurikabe solver."""
import copy
import random
from backtracking import validate_solution, get_connected_cells, check_water_connection
from grid import unknown, water, land


def fitness(grid, clues):
    """Return a non-negative violation score; 0 means a valid complete solution."""
    rows, cols = len(grid), len(grid[0])
    penalty = 0

    # Penalize every 2x2 all-water block.
    for r in range(rows - 1):
        for c in range(cols - 1):
            if (grid[r][c] == water and grid[r][c + 1] == water and
                    grid[r + 1][c] == water and grid[r + 1][c + 1] == water):
                penalty += 5

    assigned_land = set()
    for position, target_size in clues.items():
        island = get_connected_cells(
            grid, position, lambda value, cell: cell == position or value == land)
        penalty += abs(len(island) - target_size) * 4
        if len(island) > target_size:
            penalty += (len(island) - target_size) * 2
        penalty += len(assigned_land.intersection(island)) * 8
        assigned_land.update(island)

    # Land cells must belong to exactly one clue island.
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == land and (r, c) not in assigned_land:
                penalty += 6

    # Water must form one connected region.
    if not check_water_connection(grid):
        penalty += 5

    # A candidate should never leave unknown cells.
    penalty += sum(value == unknown for row in grid for value in row) * 10
    return penalty


def _flip(grid, r, c):
    grid[r][c] = water if grid[r][c] == land else land


def local_search(solution, clues, max_iterations=500, random_moves=8, seed=None):
    """Hill-climb by single-cell flips; clue cells are immutable.

    Returns (best_grid, best_fitness, iterations).
    """
    rng = random.Random(seed)
    best = copy.deepcopy(solution)
    best_score = fitness(best, clues)
    movable = [(r, c) for r in range(len(best)) for c in range(len(best[0]))
               if (r, c) not in clues]
    if not movable or best_score == 0:
        return best, best_score, 0

    iterations = 0
    for iterations in range(1, max_iterations + 1):
        chosen, chosen_score = None, best_score
        for r, c in rng.sample(movable, min(random_moves, len(movable))):
            trial = copy.deepcopy(best)
            _flip(trial, r, c)
            score = fitness(trial, clues)
            if score < chosen_score:
                chosen, chosen_score = trial, score
        if chosen is not None:
            best, best_score = chosen, chosen_score
        else:
            # Try one random flip to escape a local optimum; keep it only if better.
            r, c = rng.choice(movable)
            trial = copy.deepcopy(best)
            _flip(trial, r, c)
            score = fitness(trial, clues)
            if score < best_score:
                best, best_score = trial, score
        if best_score == 0 and validate_solution(best, clues):
            break
    return best, best_score, iterations

