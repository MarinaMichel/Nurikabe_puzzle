from grid import unknown, water, land
import time

# ==========================================
# step 1: find empty cell
# ==========================================

def find_empty_cell(grid):

    for row in range(len(grid)):
        for col in range(len(grid[0])):

            if grid[row][col] == unknown:
                return row, col

    return None


# ==========================================
# helper: get neighbors
# ==========================================

def get_neighbors(row, col, rows, cols):

    neighbors = [
        (row - 1, col),
        (row + 1, col),
        (row, col - 1),
        (row, col + 1)
    ]

    return [
        (r, c)
        for r, c in neighbors
        if 0 <= r < rows and 0 <= c < cols
    ]


# ==========================================
# helper: flood fill
# ==========================================

def get_connected_cells(grid, start, allowed):

    rows = len(grid)
    cols = len(grid[0])

    visited = {start}
    stack = [start]

    while stack:

        row, col = stack.pop()

        for nr, nc in get_neighbors(
            row, col, rows, cols
        ):

            if (nr, nc) in visited:
                continue

            if allowed(grid[nr][nc], (nr, nc)):

                visited.add((nr, nc))
                stack.append((nr, nc))

    return visited


# ==========================================
# step 2: check 2x2 water
# ==========================================

def check_2x2_water(grid):

    rows = len(grid)
    cols = len(grid[0])

    for row in range(rows - 1):
        for col in range(cols - 1):

            if (
                grid[row][col] == water and
                grid[row][col + 1] == water and
                grid[row + 1][col] == water and
                grid[row + 1][col + 1] == water
            ):

                return False

    return True


# ==========================================
# step 3: check island size
# ==========================================

def check_island_size(grid, clues):

    for position, clue_value in clues.items():

        # count only currently connected land cells
        island = get_connected_cells(
            grid,
            position,
            lambda value, cell:
                cell == position or value == land
        )

        if len(island) > clue_value:
            return False

    return True


# ==========================================
# step 4: check island connection
# ==========================================

def check_island_connection(grid, clues):

    for position, clue_value in clues.items():

        # find all cells that could still belong to this island
        possible_island = get_connected_cells(
            grid,
            position,
            lambda value, cell:
                value != water and
                (cell not in clues or cell == position)
        )

        if len(possible_island) < clue_value:
            return False

    return True


# ==========================================
# step 5: check water connection
# ==========================================

def check_water_connection(grid):

    rows = len(grid)
    cols = len(grid[0])

    water_cells = [
        (r, c)
        for r in range(rows)
        for c in range(cols)
        if grid[r][c] == water
    ]

    if not water_cells:
        return True

    connected_water = get_connected_cells(
        grid,
        water_cells[0],
        lambda value, cell: value == water
    )

    return len(connected_water) == len(water_cells)


# ==========================================
# step 6: check validity
# ==========================================

def is_valid(grid, clues):

    if not check_2x2_water(grid):
        return False

    if not check_island_size(grid, clues):
        return False

    if not check_island_connection(grid, clues):
        return False

    return True


# ==========================================
# step 7: backtracking algorithm
# ==========================================

def backtracking(grid, clues, stats=None):

    if stats is not None:
        stats['iterations'] = stats.get('iterations', 0) + 1

    empty_cell = find_empty_cell(grid)

    # all cells have been assigned
    if empty_cell is None:
        return validate_solution(grid, clues)

    row, col = empty_cell

    # try land
    grid[row][col] = land

    if is_valid(grid, clues):

        if backtracking(grid, clues, stats):
            return True

    # undo land
    grid[row][col] = unknown

    # try water
    grid[row][col] = water

    if is_valid(grid, clues):

        if backtracking(grid, clues, stats):
            return True

    # undo water
    grid[row][col] = unknown

    return False


# ==========================================
# step 8: final solution validation
# ==========================================

def validate_solution(grid, clues):

    rows = len(grid)
    cols = len(grid[0])

    # check for remaining unknown cells
    for row in grid:

        if unknown in row:
            return False

    # check 2x2 water
    if not check_2x2_water(grid):
        return False

    all_islands = set()

    # validate every island
    for position, clue_value in clues.items():

        island = get_connected_cells(
            grid,
            position,
            lambda value, cell:
                cell == position or value == land
        )

        # island must have exact required size
        if len(island) != clue_value:
            return False

        # islands must not overlap
        if all_islands.intersection(island):
            return False

        all_islands.update(island)

    # every land cell must belong to an island
    for row in range(rows):
        for col in range(cols):

            if grid[row][col] == land:

                if (row, col) not in all_islands:
                    return False

    # check water connection
    if not check_water_connection(grid):
        return False

    return True


# ==========================================
# solver
# ==========================================

def solve_puzzle(grid, clues):

    start_time = time.perf_counter()

    result = backtracking(grid, clues)

    execution_time = time.perf_counter() - start_time

    if result:
        print("\nSolution Found!")
    else:
        print("\nNo Solution Found!")

    print(
        f"Execution Time: {execution_time:.6f} seconds"
    )

    return result, execution_time
