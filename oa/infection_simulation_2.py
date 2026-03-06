"""
Plant disease epidemic simulation.
Grid: . = uninfected, X = infected.
"""

from copy import deepcopy


def read_grid(example_num: int) -> list[list[str]]:
    """
    Read the grid from data/example_<example_num>.txt and parse it into
    a 2D matrix. Each character is one of '.' (uninfected) or 'X' (infected).

    Returns:
        A 2D list of single-character strings (list of rows, each row a list of chars).
    """
    path = f"data/example_{example_num}.txt"
    with open(path) as f:
        return [list(line.rstrip("\n")) for line in f if line.strip()]


neighbor_relative_positions = {(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)}


def run_infection(
    grid: list[list[str]], T: int, D: int, infection_date: dict[tuple[int, int], int], num_days
) -> list[list[str]]:
    grid_copy = deepcopy(grid)

    assert T > 0
    assert D > 0

    n, m = len(grid_copy), len(grid_copy[0])
    for i in range(n):
        for j in range(m):
            space = grid_copy[i][j]
            if space == "X" and num_days - infection_date[(i, j)] >= D:
                grid_copy[i][j] = "I"

    newly_infected = set()
    for i in range(n):
        for j in range(m):
            space = grid_copy[i][j]
            if space == ".":
                num_neighbors_infected = 0
                for x_dis, y_dis in neighbor_relative_positions:
                    new_x, new_y = i + x_dis, j + y_dis
                    if (
                        0 <= new_x < n
                        and 0 <= new_y < m
                        and grid_copy[new_x][new_y] == "X"
                        and (new_x, new_y) not in newly_infected
                    ):
                        num_neighbors_infected += 1

                if num_neighbors_infected >= T:
                    newly_infected.add((i, j))
                    infection_date[(i, j)] = num_days
                    grid_copy[i][j] = "X"
    return grid_copy


def _initialise_infection_date(grid, infection_date) -> None:
    n, m = len(grid), len(grid[0])
    for i in range(n):
        for j in range(m):
            if grid[i][j] == "X":
                infection_date[(i, j)] = 0


def part_1(grid: list[list[str]], T: int, D: int) -> int:
    num_days = 0

    infection_date: dict[tuple[int, int], int] = {}
    _initialise_infection_date(grid, infection_date)

    current_grid = grid
    while True:
        new_grid = run_infection(current_grid, T, D, infection_date, num_days)
        if new_grid == current_grid:
            break
        num_days += 1
        current_grid = new_grid
    return num_days
