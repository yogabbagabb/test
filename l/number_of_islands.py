from itertools import product


def numIslands(self, grid: list[list[str]]) -> int:

    rows, cols = len(grid), len(grid[0])

    FOUR_DIRECTIONS = ((1, 0), (0, 1), (-1, 0), (0, -1))

    def dfs(i, j) -> None:
        grid[i][j] = "0"
        for xd, yd in FOUR_DIRECTIONS:
            if 0 <= i + xd < rows and 0 <= j + yd < cols and grid[i + xd][j + yd] == "1":
                dfs(i + xd, j + yd)

    counter = 0
    for i, j in product(rows, cols):
        if grid[i][j] == "1":
            dfs(i, j)
            counter += 1

    return counter
