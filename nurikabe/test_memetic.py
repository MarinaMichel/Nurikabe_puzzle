"""Tests for the MA and local search. Run:  python test_memetic.py   (or: pytest)"""
from grid import create_grid, place_clues
from backtracking import validate_solution
from local_search import fitness, local_search
from memetic import memetic_algorithm


def make(rows, cols, clues):
    return place_clues(create_grid(rows, cols), clues), clues


def test_local_search_never_worsens_and_keeps_clues():
    clues = {(0, 0): 4, (3, 3): 4, (3, 1): 1}
    start = [[4, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 1], [0, 1, 0, 4]]
    best, score, _ = local_search(start, clues, max_iterations=200, seed=3)
    assert score <= fitness(start, clues)
    assert score == fitness(best, clues)
    assert all(best[r][c] == v for (r, c), v in clues.items())


def test_local_search_leaves_solved_grid_alone():
    clues = {(0, 0): 1, (0, 2): 1, (2, 0): 1, (2, 2): 1}
    solved = [[1, 0, 1], [0, 0, 0], [1, 0, 1]]
    # center plus edges is a plus-shaped water block with no 2x2 -> valid
    assert validate_solution(solved, clues)
    best, score, used = local_search(solved, clues, seed=0)
    assert best == solved and score == 0 and used == 0


def test_adjacent_clues_rejected_immediately():
    grid, clues = make(4, 4, {(0, 0): 1, (0, 1): 1})
    ok, _, stats = memetic_algorithm(grid, clues, seed=0)
    assert ok is False and stats["iterations"] == 0


def test_does_not_mutate_input_grid():
    grid, clues = make(4, 4, {(3, 3): 4, (0, 0): 4, (3, 1): 1})
    before = [row[:] for row in grid]
    memetic_algorithm(grid, clues, seed=1, generations=3)
    assert grid == before


def test_solves_small_puzzles():
    puzzles = [(4, {(3, 3): 4, (0, 0): 4, (3, 1): 1}),
               (4, {(1, 3): 2, (0, 0): 2, (3, 0): 4}),
               (5, {(1, 4): 4, (3, 3): 1, (3, 0): 4})]
    for n, clues in puzzles:
        solved = 0
        for seed in range(3):
            grid, c = make(n, n, clues)
            ok, best, stats = memetic_algorithm(grid, c, seed=seed)
            if ok:
                assert validate_solution(best, c) and stats["fitness"] == 0
                solved += 1
        assert solved >= 1, (n, clues)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("All MA tests passed")
