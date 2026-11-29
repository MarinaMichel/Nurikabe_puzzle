rom grid import create_grid, place_clues


def _read_int(prompt):
    try:
        return int(input(prompt))
    except ValueError:
        print("Please enter a whole number!")
        return None


def get_puzzle_input():
    rows = _read_int("Enter number of rows: ")
    cols = _read_int("Enter number of columns: ")
    if rows is None or cols is None or rows <= 0 or cols <= 0:
        print("Invalid grid dimensions!")
        return None, None

    grid = create_grid(rows, cols)

    num_clues = _read_int("\nEnter number of clues: ")
    if num_clues is None or num_clues <= 0:
        print("Invalid number of clues!")
        return None, None

    clues = {}
    for i in range(num_clues):
        print(f"\nClue {i + 1}:")
        row = _read_int("Enter row: ")
        col = _read_int("Enter column: ")
        value = _read_int("Enter clue value: ")
        if row is None or col is None or value is None:
            return None, None

        row -= 1
        col -= 1

        if not (0 <= row < rows and 0 <= col < cols):
            print("Invalid coordinates!")
            return None, None
        if value <= 0 or value > rows * cols:
            print("Invalid clue value!")
            return None, None
        if (row, col) in clues:
            print("This cell already contains a clue!")
            return None, None

        clues[(row, col)] = value

    place_clues(grid, clues)
    return grid, clues
