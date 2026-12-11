import copy
import random
from backtracking import validate_solution, get_neighbors
from fitness import fitness
from grid import water, land


def _flipped(value):
    return water if value == land else land


def _random_move(grid, movable, movable_set, rng):
    r, c = rng.choice(movable)
    if rng.random() < 0.5 and grid[r][c] in (land, water):
        options = [(nr, nc) for nr, nc in get_neighbors(r, c, len(grid), len(grid[0]))
                   if (nr, nc) in movable_set and grid[nr][nc] in (land, water)
                   and grid[nr][nc] != grid[r][c]]
        if options:
            nr, nc = rng.choice(options)
            return [(r, c, grid[nr][nc]), (nr, nc, grid[r][c])]
    return [(r, c, _flipped(grid[r][c]))]


def _score_move(grid, move, clues):
    old = [(r, c, grid[r][c]) for r, c, _ in move]
    for r, c, value in move:
        grid[r][c] = value
    score = fitness(grid, clues)
    for r, c, value in old:
        grid[r][c] = value
    return score


def local_search(solution, clues, max_iterations=500, random_moves=8, seed=None,
                 plateau_prob=0.05):
    rng = random.Random(seed)
    current = copy.deepcopy(solution)
    score = fitness(current, clues)
    movable = [(r, c) for r in range(len(current)) for c in range(len(current[0]))
               if (r, c) not in clues]
    movable_set = set(movable)
    if not movable or score == 0:
        return current, score, 0

    iterations = 0
    for iterations in range(1, max_iterations + 1):
        best_move, best_move_score = None, None
        for _ in range(random_moves):
            move = _random_move(current, movable, movable_set, rng)
            move_score = _score_move(current, move, clues)
            if best_move is None or move_score < best_move_score:
                best_move, best_move_score = move, move_score
        if best_move_score < score or (best_move_score == score and rng.random() < plateau_prob):
            for r, c, value in best_move:
                current[r][c] = value
            score = best_move_score
        if score == 0 and validate_solution(current, clues):
            break
    return current, score, iterations
