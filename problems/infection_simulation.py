"""Parse and represent a grid for infection simulation (e.g. 'X' infected, '.' empty)."""

from pathlib import Path
from dataclasses import dataclass
from copy import deepcopy


@dataclass(frozen=False)
class Grid:
    entries: list[list[str]]


NEIGHBORS_8 = (
    (0, 1),
    (1, 1),
    (1, 0),
    (1, -1),
    (0, -1),
    (-1, -1),
    (-1, 0),
    (-1, 1),
)


class InfectionSimulation:
    """Holds a parsed grid and supports parsing from a string or a text file."""

    def __init__(self, grid: Grid, T: int = 1, D: int = 1):
        """
        T: For a given uninfected plant, if at least T of its neighbors are infected,
        then that plant will become infected.
        """
        self.grid = grid
        self.T = T
        self.D = D
        self.rows = len(grid.entries)
        self.cols = len(grid.entries[0]) if grid.entries else 0

    def get_days_until_steady_state(self) -> int:
        grid_time_0 = deepcopy(self.grid)
        entries = grid_time_0.entries
        infection_date: dict[tuple[int, int], int] = {}
        counter = 0
        for i in range(len(entries)):
            for j in range(len(entries[0])):
                if entries[i][j] == "X":
                    infection_date[(i, j)] = counter

        while True:
            counter += 1
            any_new = False

            for i in range(len(entries)):
                for j in range(len(entries[0])):
                    if (i, j) in infection_date and counter - infection_date[(i, j)] == self.D:
                        entries[i][j] = "I"
                        del infection_date[(i, j)]

            for i in range(len(entries)):
                for j in range(len(entries[0])):
                    if entries[i][j] == ".":
                        infected_neighbors = 0
                        for dx, dy in NEIGHBORS_8:
                            ni, nj = i + dx, j + dy
                            if (
                                0 <= ni < len(entries)
                                and 0 <= nj < len(entries[0])
                                and entries[ni][nj] == "X"
                            ):
                                infected_neighbors += 1
                        if infected_neighbors >= self.T:
                            entries[i][j] = "Y"
                            any_new = True

            # Apply phase: convert Y to X
            for i in range(len(entries)):
                for j in range(len(entries[0])):
                    if entries[i][j] == "Y":
                        entries[i][j] = "X"
                        infection_date[(i, j)] = counter

            if not any_new:
                break
        return counter

    @classmethod
    def parse(cls, grid_str: str) -> "InfectionSimulation":
        """
        Parse a grid string into an InfectionSimulation (e.g. for unit tests).

        Lines are split by newline; each line becomes a row of single-character cells.
        Example:
            "X..\\n...\\n..." -> grid [['X', '.', '.'], ['.', '.', '.'], ['.', '.', '.']]
        """
        grid = [list(line) for line in grid_str.strip().splitlines()]
        return cls(Grid(entries=grid))

    @classmethod
    def parse_file(cls, file_path: str | Path) -> "InfectionSimulation":
        """
        Read a grid from a text file and parse it into an InfectionSimulation.

        The file should contain one line per row, with one character per cell (e.g. 'X' and '.').
        """
        path = Path(file_path)
        content = path.read_text()
        return cls.parse(content)
