from grid import unknown, water, land
from backtracking import get_connected_cells

WEIGHTS = {"touching_clues": 5, "pool_2x2": 3, "island_size": 2, "shared_cell": 3,
           "orphan_land": 2, "split_water": 2, "unknown": 10}


def count_2x2_water(board):
    count = 0
    for r in range(len(board) - 1):
        for c in range(len(board[0]) - 1):
            if (board[r][c] == water and board[r][c + 1] == water and
                    board[r + 1][c] == water and board[r + 1][c + 1] == water):
                count += 1
    return count


def island_of(board, position, clues):
    return get_connected_cells(
        board, position,
        lambda value, cell: cell == position or (value == land and cell not in clues))


def count_water_outside_main_body(board):
    rows, cols = len(board), len(board[0])
    remaining = {(r, c) for r in range(rows) for c in range(cols) if board[r][c] == water}
    total = len(remaining)
    largest = 0
    while remaining:
        area = get_connected_cells(board, next(iter(remaining)), lambda v, cell: v == water)
        largest = max(largest, len(area))
        remaining -= area
    return total - largest


def count_touching_clues(clues):
    return sum(1 for (r, c) in clues for dr, dc in ((1, 0), (0, 1)) if (r + dr, c + dc) in clues)


def clues_touch(clues):
    return count_touching_clues(clues) > 0


def fitness(board, clues):
    w = WEIGHTS
    penalty = w["touching_clues"] * count_touching_clues(clues)
    penalty += w["pool_2x2"] * count_2x2_water(board)

    claimed = {}
    for position, size in clues.items():
        island = island_of(board, position, clues)
        penalty += w["island_size"] * abs(len(island) - size)
        for cell in island:
            claimed[cell] = claimed.get(cell, 0) + 1
    penalty += w["shared_cell"] * sum(1 for n in claimed.values() if n > 1)

    for r, row in enumerate(board):
        for c, value in enumerate(row):
            if value == land and (r, c) not in claimed:
                penalty += w["orphan_land"]
            elif value == unknown:
                penalty += w["unknown"]

    penalty += w["split_water"] * count_water_outside_main_body(board)
    return penalty
