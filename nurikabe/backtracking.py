import time
from grid import unknown, water, land


def find_empty_cell(grid):
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            if grid[row][col] == unknown:
                return row, col
    return None


def get_neighbors(row, col, rows, cols):
    neighbors = [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]
    return [(r, c) for r, c in neighbors if 0 <= r < rows and 0 <= c < cols]


def get_connected_cells(grid, start, allowed):
    rows, cols = len(grid), len(grid[0])
    visited = {start}
    stack = [start]
    while stack:
        row, col = stack.pop()
        for nr, nc in get_neighbors(row, col, rows, cols):
            if (nr, nc) in visited:
                continue
            if allowed(grid[nr][nc], (nr, nc)):
                visited.add((nr, nc))
                stack.append((nr, nc))
    return visited


def island_cells(grid, position, clues):
    return get_connected_cells(
        grid, position,
        lambda value, cell: cell == position or (value == land and cell not in clues))


def check_2x2_water(grid):
    rows, cols = len(grid), len(grid[0])
    for row in range(rows - 1):
        for col in range(cols - 1):
            if (grid[row][col] == water and grid[row][col + 1] == water and
                    grid[row + 1][col] == water and grid[row + 1][col + 1] == water):
                return False
    return True


def check_island_size(grid, clues):
    return all(len(island_cells(grid, p, clues)) <= v for p, v in clues.items())


def check_island_connection(grid, clues):
    for position, clue_value in clues.items():
        possible = get_connected_cells(
            grid, position,
            lambda value, cell: value != water and (cell not in clues or cell == position))
        if len(possible) < clue_value:
            return False
    return True


def check_water_connection(grid):
    rows, cols = len(grid), len(grid[0])
    water_cells = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == water]
    if not water_cells:
        return True
    connected = get_connected_cells(grid, water_cells[0], lambda value, cell: value == water)
    return len(connected) == len(water_cells)


def check_water_can_connect(grid):
    rows, cols = len(grid), len(grid[0])
    water_cells = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == water]
    if len(water_cells) <= 1:
        return True
    reach = get_connected_cells(grid, water_cells[0],
                                lambda value, cell: value == water or value == unknown)
    return all(cell in reach for cell in water_cells)


def is_valid(grid, clues, heuristics=True):
    ok = check_2x2_water(grid) and check_island_size(grid, clues) \
        and check_island_connection(grid, clues)
    return ok and (not heuristics or check_water_can_connect(grid))


def validate_solution(grid, clues):
    rows, cols = len(grid), len(grid[0])
    if any(unknown in row for row in grid):
        return False
    if not check_2x2_water(grid):
        return False

    all_islands = set()
    for position, clue_value in clues.items():
        island = island_cells(grid, position, clues)
        if len(island) != clue_value:
            return False
        if all_islands.intersection(island):
            return False
        all_islands.update(island)

    for row in range(rows):
        for col in range(cols):
            if grid[row][col] == land and (row, col) not in all_islands:
                return False
    return check_water_connection(grid)


def propagate(grid, clues):
    rows, cols = len(grid), len(grid[0])
    for (r, c) in clues:
        if any((nr, nc) in clues for nr, nc in get_neighbors(r, c, rows, cols)):
            return False
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != unknown:
                continue
            reachable = any(abs(r - cr) + abs(c - cc) <= size - 1
                            for (cr, cc), size in clues.items())
            near = [clues[n] for n in get_neighbors(r, c, rows, cols) if n in clues]
            if not reachable or len(near) >= 2 or 1 in near:
                grid[r][c] = water
    return is_valid(grid, clues, heuristics=True)


def _search(grid, clues, state, heuristics, deadline):
    state["iterations"] = state.get("iterations", 0) + 1
    if deadline is not None and time.perf_counter() > deadline:
        state["timed_out"] = True
        return False

    empty_cell = find_empty_cell(grid)
    if empty_cell is None:
        return validate_solution(grid, clues)

    row, col = empty_cell
    for value in (land, water):
        grid[row][col] = value
        if is_valid(grid, clues, heuristics) and _search(grid, clues, state, heuristics, deadline):
            return True
        if state.get("timed_out"):
            break
    grid[row][col] = unknown
    return False


def backtracking(grid, clues, stats=None, heuristics=True, time_limit=None):
    state = stats if stats is not None else {}
    state.setdefault("iterations", 0)
    snapshot = [row[:] for row in grid]
    deadline = time.perf_counter() + time_limit if time_limit else None

    solved = (not heuristics or propagate(grid, clues)) and \
        _search(grid, clues, state, heuristics, deadline)
    if not solved:
        for r, row in enumerate(snapshot):
            grid[r][:] = row
    return solved


def solve_puzzle(grid, clues, time_limit=None, stats=None, verbose=True):
    start_time = time.perf_counter()
    result = backtracking(grid, clues, stats=stats, time_limit=time_limit)
    execution_time = time.perf_counter() - start_time
    if verbose:
        print("\nSolution Found!" if result else "\nNo Solution Found!")
        print(f"Execution Time: {execution_time:.6f} seconds")
    return result, execution_time
