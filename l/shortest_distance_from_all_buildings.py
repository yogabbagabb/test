from collections import deque
from dataclasses import astuple, dataclass
from itertools import product
from math import inf


@dataclass(frozen=True, order=True)
class Coordinate:
    row: int
    column: int

    def __repr__(self):
        return f"({self.row},{self.column})"


DIRECTIONS = (
    (0, 1),
    (0, -1),
    (1, 0),
    (-1, 0)
)

class Solution:


    def get_buildings(self, grid: List[List[int]]) -> list[Coordinate]:
        rows, cols = len(grid), len(grid[0])
        return [Coordinate(r, c) for r, c in product(range(rows), range(cols)) if grid[r][c] == 1]
    
    def get_empty_spots(self, grid: List[List[int]]) -> list[Coordinate]:
        rows, cols = len(grid), len(grid[0])
        return [Coordinate(r, c) for r, c in product(range(rows), range(cols)) if grid[r][c] == 0]


    def compute_distances_to_coordinates_from_building(self, grid: List[List[int]], c: coordinate) -> dict[Coordinate: int]:
        q: list[Coordinate] = deque([])
        distance_dict: dict[Coordinate: int] = {}
        q.append(c)
        distance_dict[c] = 0

        def in_grid(x: int, y: int) -> bool:
            return 0 <= x < len(grid) and 0 <= y < len(grid[0])
        
        while q:

            q_c: Coordinate = q.popleft()
            x, y = astuple(q_c)
            d_c: int = distance_dict[q_c]
            
            for x_d, y_d in DIRECTIONS:
                p_x, p_y = x + x_d, y + y_d
                p_coordinate = Coordinate(p_x, p_y)

                if in_grid(p_x, p_y) and p_coordinate not in distance_dict and grid[p_x][p_y] == 0:
                    distance_dict[p_coordinate] = d_c + 1
                    q.append(p_coordinate)
        
        return {k: v for k, v in distance_dict.items() if grid[k.row][k.column] == 0}


    def shortestDistance(self, grid: List[List[int]]) -> int:
        buildings: list[Coordinate] = self.get_buildings(grid)
        empty_spots: list[Coordinate] = self.get_empty_spots(grid)
        distance_dicts: list[dict[Coordinate: int]] = [self.compute_distances_to_coordinates_from_building(grid, c) for c in buildings]
        # print(buildings)
        # print(empty_spots)
        # print(distance_dicts)

        distances: list[int] = [
                sum(
                    distance_dict[empty_spot] 
                    for distance_dict in distance_dicts 
                )
                for empty_spot in empty_spots
                if all(empty_spot in dd for dd in distance_dicts)
        ]
            
        # print(distances)
        if not distances or all(d == inf for d in distances):
            return -1
        return min(
            distances
        )

