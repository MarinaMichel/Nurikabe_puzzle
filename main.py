from input_handler import get_puzzle_input
from grid import display_grid
from backtracking import solve_puzzle


def main():

    grid, clues = get_puzzle_input()

    if grid is None:
        return

    print("\nInitial Grid:")
    display_grid(grid)

    result, execution_time = solve_puzzle(grid, clues)

    if result:

        print("\nFinal Solution:")
        display_grid(grid)


if __name__ == "__main__":
    main()