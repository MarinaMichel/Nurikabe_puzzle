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
            if all(grid[rr][cc] == water for rr, cc in
                   ((r, c), (r, c + 1), (r + 1, c), (r + 1, c + 1))):
                penalty += 5

    islands = []
    assigned_land = set()
    for position, target_size in clues.items():
        island = get_connected_cells(
            grid, position,
            lambda value, cell: cell == position or value == land
        )
        islands.append(island)
        penalty += abs(len(island) - target_size) * 4
        if len(island) > target_size:
            penalty += (len(island) - target_size) * 2
        overlap = assigned_land.intersection(island)
        penalty += len(overlap) * 8
        assigned_land.update(island)

    # Land cells must belong to exactly one clue island.
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == land and (r, c) not in assigned_land:
                penalty += 6

    # Water must form one connected region.
    water_cells = [(r, c) for r in range(rows) for c in range(cols)
                   if grid[r][c] == water]
    if water_cells and not check_water_connection(grid):
        penalty += 5

    # A candidate should never leave unknown cells.
    penalty += sum(value == -1 for row in grid for value in row) * 10
    return penalty


def local_search(solution, clues, max_iterations=500, random_moves=8, seed=None):
    """Improve a complete/partial grid by accepting only non-worsening flips.

    Returns (best_grid, best_fitness, iterations). Clue cells are immutable.
    """
    rng = random.Random(seed)
    current = copy.deepcopy(solution)
    best = copy.deepcopy(current)
    best_score = fitness(best, clues)
    movable = [(r, c) for r in range(len(best)) for c in range(len(best[0]))
               if (r, c) not in clues]
    if not movable:
        return best, best_score, 0

    iterations = 0
    for iterations in range(1, max_iterations + 1):
        if best_score == 0:
            break
        candidates = rng.sample(movable, min(random_moves, len(movable)))
        chosen = None
        chosen_score = best_score
        for r, c in candidates:
            trial = copy.deepcopy(best)
            trial[r][c] = water if trial[r][c] == land else land
            score = fitness(trial, clues)
            if score < chosen_score:
                chosen, chosen_score = trial, score
        if chosen is not None:
            best, best_score = chosen, chosen_score
        else:
            # Escape a local optimum with one random flip, but keep the best seen.
            r, c = rng.choice(movable)
            current = copy.deepcopy(best)
            current[r][c] = water if current[r][c] == land else land
            if fitness(current, clues) < best_score:
                best, best_score = current, fitness(current, clues)
        if validate_solution(best, clues):
            best_score = 0
            break
    return best, best_score, iterations
