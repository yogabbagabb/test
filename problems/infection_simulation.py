"""Parse and represent a grid for infection simulation (e.g. 'X' infected, '.' empty)."""

from copy import deepcopy
from dataclasses import dataclass
from itertools import product
from pathlib import Path


@dataclass(frozen=False)
class Grid:
    entries: list[list[str]]


EIGHT_DEGREES = ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, 1), (-1, -1), (1, -1))


class InfectionSimulation:
    """Holds a parsed grid and supports parsing from a string or a text file."""

    def __init__(self, grid: Grid, T, D):
        self.grid = grid
        self.T = T
        self.D = D
        self.rows = len(grid.entries)
        self.cols = len(grid.entries[0])
        self.infected_date: dict[tuple[int, int], int] = {
            (i, j): 0
            for i, j in product(range(self.rows), range(self.cols))
            if self.grid.entries[i][j] == "X"
        }

    def get_number_of_infected_neighbors(self, entries, coordinate: tuple[int, int]) -> int:
        x, y = coordinate
        return sum(
            [
                1
                for xd, yd in EIGHT_DEGREES
                if 0 <= x + xd < self.rows
                and 0 <= y + yd < self.cols
                and entries[x + xd][y + yd] == "X"
            ]
        )

    def set_immune_plants(self, entries, current_day):
        for i, j in product(range(self.rows), range(self.cols)):
            if entries[i][j] == "X":
                if current_day - self.infected_date.get((i, j), 0) >= self.D:
                    entries[i][j] = "I"

    def get_days_until_steady_state(self):
        entries = deepcopy(self.grid.entries)
        counter = 0
        while True:
            counter += 1
            self.set_immune_plants(entries, counter)
            infected_plants = [
                (i, j)
                for i, j in product(range(self.rows), range(self.cols))
                if entries[i][j] == "."
                and self.get_number_of_infected_neighbors(entries, (i, j)) >= self.T
            ]
            for i, j in infected_plants:
                entries[i][j] = "X"

            if len(infected_plants) == 0:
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
