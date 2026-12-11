"""Grid helpers and cell constants for the Nurikabe solver."""

unknown = -1
water = 0
land = 1


def create_grid(rows, cols):
    """Return a rows x cols grid filled with `unknown`."""
    return [[unknown for _ in range(cols)] for _ in range(rows)]


def place_clues(grid, clues):
    """Write each clue number into the grid (clue cells hold their number)."""
    for (row, col), value in clues.items():
        grid[row][col] = value
    return grid


def display_grid(grid):
    print("\nNurikabe Grid:")
    for row in grid:
        print(row)
