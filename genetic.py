"""Genetic Algorithm baseline for Nurikabe."""
import random
import time

from grid import water, land
from backtracking import get_neighbors, get_connected_cells, validate_solution


# Settings (change them while experimenting)
POPULATION_SIZE = 150
MAX_GENERATIONS = 400        
MAX_RESTARTS = 20          
TOURNAMENT_SIZE = 4
CROSSOVER_RATE = 0.9
ELITE_COUNT = 4             
STALL_LIMIT = 80             

# Step 1: representation
def get_free_cells(grid, clues):
    """Cells the GA is allowed to change (everything that is not a clue)."""
    return [
        (r, c)
        for r in range(len(grid))
        for c in range(len(grid[0]))
        if (r, c) not in clues
    ]


def build_grid(chromosome, grid, clues, free_cells):
    """Copy of the board with the chromosome's genes written into free cells."""
    new_grid = [row[:] for row in grid]
    for (r, c), gene in zip(free_cells, chromosome):
        new_grid[r][c] = gene
    for (r, c), value in clues.items():
        new_grid[r][c] = value
    return new_grid


# Step 2: fitness (lower is better, 0 = every rule satisfied) 

def count_2x2_water(board):
    count = 0
    for r in range(len(board) - 1):
        for c in range(len(board[0]) - 1):
            if (board[r][c] == water and board[r][c + 1] == water and
                    board[r + 1][c] == water and board[r + 1][c + 1] == water):
                count += 1
    return count


def island_of(board, position):
    """Clue cell + land cells connected to it (other clue cells are excluded)."""
    return get_connected_cells(
        board, position,
        lambda value, cell: cell == position or value == land
    )


def count_water_outside_main_body(board):
    """Water cells that are not in the biggest connected water area."""
    rows, cols = len(board), len(board[0])
    remaining = {(r, c) for r in range(rows) for c in range(cols)
                 if board[r][c] == water}
    total = len(remaining)
    if total == 0:
        return 0
    largest = 0
    while remaining:
        start = next(iter(remaining))
        area = get_connected_cells(board, start, lambda v, cell: v == water)
        largest = max(largest, len(area))
        remaining -= area
    return total - largest


def clues_touch(clues):
    """True if two clue cells are orthogonally adjacent. Their islands would
    be one connected land area with two clues, which Nurikabe forbids."""
    return any((r + dr, c + dc) in clues
               for (r, c) in clues
               for dr, dc in ((1, 0), (0, 1)))


def is_strictly_valid(board, clues):
    rows, cols = len(board), len(board[0])
    if clues_touch(clues):
        return False
    for r in range(rows):
        for c in range(cols):
            if (r, c) in clues:
                if board[r][c] != clues[(r, c)]:
                    return False
            elif board[r][c] not in (water, land):
                return False          # unknown or garbage value
    if count_2x2_water(board) > 0 or count_water_outside_main_body(board) > 0:
        return False
    # Every non-water area (land + clue cells) must hold exactly one clue
    # and have exactly that clue's size.
    seen = set()
    for r in range(rows):
        for c in range(cols):
            if board[r][c] != water and (r, c) not in seen:
                area = get_connected_cells(
                    board, (r, c), lambda v, cell: v != water)
                seen |= area
                inside = [cell for cell in area if cell in clues]
                if len(inside) != 1 or len(area) != clues[inside[0]]:
                    return False
    return True


def fitness(board, clues):
    penalty = 0

    # Clue cells that touch can never be part of a valid solution.
    penalty += 5 * sum(1 for (r, c) in clues for dr, dc in ((1, 0), (0, 1))
                       if (r + dr, c + dc) in clues)

    # Rule: no 2x2 water pool.
    penalty += 3 * count_2x2_water(board)

    # Rule: every island has exactly the size of its clue, islands don't merge.
    claimed = {}
    for position, clue_value in clues.items():
        island = island_of(board, position)
        penalty += 2 * abs(len(island) - clue_value)
        for cell in island:
            claimed[cell] = claimed.get(cell, 0) + 1
    penalty += 3 * sum(1 for n in claimed.values() if n > 1)   # shared cells

    # Rule: every land cell belongs to a clue island.
    for r in range(len(board)):
        for c in range(len(board[0])):
            if board[r][c] == land and (r, c) not in claimed:
                penalty += 2

    # Rule: all water is one connected area.
    penalty += 2 * count_water_outside_main_body(board)

    return penalty


def evaluate(chromosome, grid, clues, free_cells):
    return fitness(build_grid(chromosome, grid, clues, free_cells), clues)


# Step 3: genetic operators
def random_chromosome(length, land_probability):
    return [land if random.random() < land_probability else water
            for _ in range(length)]


def tournament_select(population, scores):
    contenders = random.sample(range(len(population)),
                               min(TOURNAMENT_SIZE, len(population)))
    best = min(contenders, key=lambda i: scores[i])
    return population[best]


def crossover(parent1, parent2):
    if random.random() > CROSSOVER_RATE:
        return parent1[:], parent2[:]
    child1, child2 = [], []
    for g1, g2 in zip(parent1, parent2):
        if random.random() < 0.5:
            child1.append(g1)
            child2.append(g2)
        else:
            child1.append(g2)
            child2.append(g1)
    return child1, child2


def mutate(chromosome, rate):
    return [1 - g if random.random() < rate else g for g in chromosome]

# Step 4: the main loop
def run_ga(grid, clues, free_cells, population_size=None, max_generations=None,
           max_restarts=None):
    """Returns (best_chromosome, best_penalty, generations_used).

    The three optional arguments default to the module settings above."""
    population_size = population_size or POPULATION_SIZE
    max_generations = max_generations or MAX_GENERATIONS
    max_restarts = max_restarts or MAX_RESTARTS
    n = len(free_cells)
    if n == 0:
        return [], fitness(build_grid([], grid, clues, free_cells), clues), 0

    # Land needed overall = sum(clue) - number of clues (clue cells count too).
    needed_land = sum(clues.values()) - len(clues)
    land_probability = min(max(needed_land / n, 0.05), 0.95)
    mutation_rate = max(1.0 / n, 0.01)

    overall_best, overall_score = None, float("inf")
    generations_used = 0

    for _ in range(max_restarts):
        population = [random_chromosome(n, land_probability)
                      for _ in range(population_size)]
        best_score, stall = float("inf"), 0

        for _ in range(max_generations):
            generations_used += 1
            scores = [evaluate(ch, grid, clues, free_cells) for ch in population]
            order = sorted(range(len(population)), key=lambda i: scores[i])

            if scores[order[0]] < best_score:
                best_score, stall = scores[order[0]], 0
            else:
                stall += 1
            if best_score < overall_score:
                overall_score = best_score
                overall_best = population[order[0]][:]
            if overall_score == 0 or stall >= STALL_LIMIT:
                break

            next_population = [population[i][:] for i in order[:ELITE_COUNT]]
            while len(next_population) < population_size:
                p1 = tournament_select(population, scores)
                p2 = tournament_select(population, scores)
                c1, c2 = crossover(p1, p2)
                next_population.append(mutate(c1, mutation_rate))
                if len(next_population) < population_size:
                    next_population.append(mutate(c2, mutation_rate))
            population = next_population

        if overall_score == 0:
            break

    return overall_best, overall_score, generations_used


def solve_puzzle_ga(grid, clues, seed=None):
    if seed is not None:
        random.seed(seed)
    start_time = time.perf_counter()

    free_cells = get_free_cells(grid, clues)
    if clues_touch(clues):
        best, penalty = None, float("inf")   # impossible puzzle, skip the GA
    else:
        best, penalty, _ = run_ga(grid, clues, free_cells)

    result = False
    if best is not None and penalty == 0:
        solution = build_grid(best, grid, clues, free_cells)
        # Final check with the team's full validator.
        if is_strictly_valid(solution, clues) and validate_solution(solution, clues):
            for r in range(len(grid)):
                for c in range(len(grid[0])):
                    grid[r][c] = solution[r][c]
            result = True

    execution_time = time.perf_counter() - start_time

    print("\nSolution Found!" if result else "\nNo Solution Found!")
    if clues_touch(clues):
        print("Two clue cells touch, so this puzzle has no solution.")
    elif not result and penalty is not None:
        print(f"Best penalty reached: {penalty}")
    print(f"Execution Time: {execution_time:.6f} seconds")
    return result, execution_time


# Step 5: uniform interface shared with the memetic algorithm
def genetic_algorithm(initial_grid, clues, population_size=None, generations=None,
                      seed=None, max_restarts=None):
    """Return (solution_found, best_grid, stats) without printing and without
    modifying `initial_grid`. Used by app.py and compare.py.

    stats: {"fitness", "iterations" (generations run), "population_size"}.
    Unsolved runs return the best board found (or the start board if the
    puzzle is impossible)."""
    if seed is not None:
        random.seed(seed)
    free_cells = get_free_cells(initial_grid, clues)
    size = population_size or POPULATION_SIZE

    if clues_touch(clues):
        board = build_grid([water] * len(free_cells), initial_grid, clues, free_cells)
        return False, board, {"fitness": fitness(board, clues), "iterations": 0,
                              "population_size": size}

    best, penalty, generations_used = run_ga(
        initial_grid, clues, free_cells, population_size=size,
        max_generations=generations, max_restarts=max_restarts)
    board = build_grid(best if best is not None else [water] * len(free_cells),
                       initial_grid, clues, free_cells)
    solved = (penalty == 0 and is_strictly_valid(board, clues)
              and validate_solution(board, clues))
    return solved, board, {"fitness": penalty, "iterations": generations_used,
                           "population_size": size}
