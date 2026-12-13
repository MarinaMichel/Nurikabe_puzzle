from grid import create_grid, place_clues
from backtracking import backtracking, validate_solution, propagate
from fitness import fitness


def make(rows, cols, clues):
    return place_clues(create_grid(rows, cols), clues), clues


def test_solves_and_validates():
    grid, clues = make(5, 5, {(4, 2): 1, (2, 0): 2, (0, 2): 4, (1, 4): 3})
    assert backtracking(grid, clues)
    assert validate_solution(grid, clues) and fitness(grid, clues) == 0


def test_plain_and_pruned_search_agree():
    clues = {(1, 3): 2, (0, 0): 2, (3, 0): 4}
    plain, pruned = make(4, 4, clues)[0], make(4, 4, clues)[0]
    assert backtracking(plain, clues, heuristics=False)
    assert backtracking(pruned, clues, heuristics=True)
    assert validate_solution(plain, clues) and validate_solution(pruned, clues)


def test_pruning_visits_fewer_nodes():
    clues = {(3, 3): 3, (3, 0): 2, (5, 3): 3, (0, 1): 1, (4, 5): 2, (1, 5): 3}
    plain_stats, pruned_stats = {}, {}
    backtracking(make(6, 6, clues)[0], clues, plain_stats, heuristics=False)
    backtracking(make(6, 6, clues)[0], clues, pruned_stats, heuristics=True)
    assert pruned_stats["iterations"] < plain_stats["iterations"]


def test_failed_search_restores_grid():
    grid, clues = make(3, 3, {(0, 0): 2, (0, 2): 2, (2, 1): 5})
    before = [row[:] for row in grid]
    assert not backtracking(grid, clues)
    assert grid == before


def test_time_limit_stops_search():
    clues = {(3, 2): 4, (5, 2): 1, (0, 1): 3, (6, 1): 2, (4, 5): 3, (1, 6): 2, (2, 4): 4}
    grid = make(7, 7, clues)[0]
    stats = {}
    backtracking(grid, clues, stats, heuristics=False, time_limit=0.05)
    assert stats.get("timed_out")


def test_propagation_forces_water():
    grid, clues = make(3, 3, {(0, 0): 1, (0, 2): 1, (2, 0): 1, (2, 2): 1})
    assert propagate(grid, clues)
    assert grid[0][1] == 0 and grid[1][0] == 0 and grid[2][1] == 0 and grid[1][2] == 0


def test_touching_clues_unsolvable():
    grid, clues = make(3, 3, {(0, 0): 1, (0, 1): 1})
    assert not backtracking(grid, clues)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("All backtracking tests passed")
