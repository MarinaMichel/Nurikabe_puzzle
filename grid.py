unknown = -1
water = 0
land = 1


def create_grid(rows, cols):

    grid = [
        [unknown for _ in range(cols)]
        for _ in range(rows)
    ]

    return grid


def place_clues(grid, clues):

    for (row, col), value in clues.items():
        grid[row][col] = value

    return grid


def display_grid(grid):

    print("\nNurikabe Grid:")

    for row in grid:
        print(row)
    for row in grid:
        print(row)
