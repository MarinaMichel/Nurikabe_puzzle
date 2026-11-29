"""Quick tests. Run:  python test_genetic.py"""
import copy
from grid import create_grid, place_clues
from backtracking import solve_puzzle, validate_solution
from genetic import (is_strictly_valid, clues_touch, solve_puzzle_ga, build_grid, get_free_cells,
                     count_2x2_water, fitness)

def make(rows, cols, clues):
    return place_clues(create_grid(rows, cols), clues), clues

def test_fitness_on_valid_and_invalid():
    grid, clues = make(3, 3, {(0, 0): 1, (2, 2): 1})
    good = [[1, 0, 0], [0, 0, 0], [0, 0, 1]]  # clues stay numbers below
    good = [[1, 0, 0], [0, 0, 0], [0, 0, 1]]
    # use real clue values (1), land == 1 so identical here; has 2x2 water:
    assert count_2x2_water(good) >= 1
    assert fitness(good, clues) > 0

def test_build_grid_keeps_clues_and_original():
    grid, clues = make(3, 3, {(0, 0): 3})
    free = get_free_cells(grid, clues)
    assert (0, 0) not in free and len(free) == 8
    before = copy.deepcopy(grid)
    b = build_grid([0] * 8, grid, clues, free)
    assert b[0][0] == 3 and grid == before

def check_puzzle(rows, cols, clues, runs=3):
    solved = 0
    for seed in range(runs):
        grid, c = make(rows, cols, clues)
        ok, _ = solve_puzzle_ga(grid, c, seed=seed)
        if ok:
            assert validate_solution(grid, c)
            solved += 1
    return solved


# ---------- deterministic structural tests (no randomness) ----------
def test_adjacent_clues_rejected():
    for clues in ({(0, 0): 1, (0, 1): 1}, {(1, 1): 2, (2, 1): 1}):
        assert clues_touch(clues)
        grid, c = make(4, 4, clues)
        free = get_free_cells(grid, c)
        board = build_grid([0] * len(free), grid, c, free)
        assert fitness(board, c) > 0
        assert not is_strictly_valid(board, c)
        ok, _ = solve_puzzle_ga(grid, c, seed=0)   # returns at once
        assert ok is False

def test_strict_validator_known_boards():
    clues = {(0, 0): 1, (2, 2): 1}
    good = [[1, 0, 0], [0, 0, 0], [0, 0, 1]]
    assert not is_strictly_valid(good, clues)        # 2x2 water
    clues = {(0, 0): 2, (2, 2): 1}
    ok = [[2, 1, 0], [0, 0, 0], [0, 0, 1]]
    assert not is_strictly_valid(ok, clues)          # 2x2 water at bottom-left
    clues = {(0, 0): 3, (2, 0): 1}
    # land touching two clues -> merged area with 2 clues
    bad = [[3, 1, 0], [1, 0, 0], [1, 0, 0]]
    assert not is_strictly_valid(bad, clues)
    # unknown cell is rejected
    assert not is_strictly_valid([[3, 1, -1], [0, 0, 0], [0, 0, 0]], {(0, 0): 3})

def test_valid_solution_accepted():
    clues = {(0, 0): 4, (3, 3): 4, (3, 1): 1}
    g, c = make(4, 4, clues)
    solve_puzzle(g, c)                               # teammate's solver
    assert is_strictly_valid(g, c)

def test_land_cell_between_two_clues_penalized():
    clues = {(0, 0): 2, (0, 2): 2}
    board = [[2, 1, 2], [0, 0, 0], [0, 0, 0]]
    assert fitness(board, clues) > 0 and not is_strictly_valid(board, clues)

# ---------- stochastic smoke tests (GA may fail on some seeds) ----------
PUZZLES = [
    (4, {(3, 3): 4, (0, 0): 4, (3, 1): 1}),
    (5, {(1, 4): 4, (3, 3): 1, (3, 0): 4}),
    (4, {(1, 3): 2, (0, 0): 2, (3, 0): 4}),
    (5, {(3, 0): 2, (2, 1): 4, (3, 3): 4}),
]

def test_solves_small_puzzles():
    for n, clues in PUZZLES:
        g, c = make(n, n, clues)
        assert solve_puzzle(g, c)[0]          # backtracking says solvable
        assert check_puzzle(n, n, clues, runs=3) >= 1, (n, clues)

def test_wrapper_solves_and_returns_valid_board():
    grid, clues = make(4, 4, {(3, 3): 4, (0, 0): 4, (3, 1): 1})
    ok, best, stats = genetic_algorithm(grid, clues, seed=0)
    assert ok and validate_solution(best, clues) and stats["fitness"] == 0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("All tests passed")
