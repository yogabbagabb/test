from collections import deque
from operator import truediv


class Cell:
    def __init__(
        self,
        value: int | None = None,
        children: list[str] | None = None,
        parents: list[str] | None = None,
    ):
        self.value = value
        self.children = children if children else []
        self.parents = parents if parents else []


class Spreadsheet:
    def __init__(self, cells=None):
        self.cells = cells or {}  # Map of key -> Cell object
        self.cached_values = {}

    def get_cell_value(self, key: str) -> int:
        """Return the evaluated value. Must be O(1) if cached."""
        value = 0
        if key in self.cached_values:
            return self.cached_values[key]
        else:
            cell = self.cells[key]
            value += cell.value if cell.value else 0
            if cell.children:
                for c in cell.children:
                    value += self.get_cell_value(c)

            self.cached_values[key] = value
            return value

    def set_cell(self, key: str, cell: Cell) -> None:
        """
        1. Check for cycles.
        2. Update the cell and the dependency graph.
        3. Invalidate/Update affected caches.
        """
        old_cell = self.cells[key] if key in self.cells else None

        self.cells[key] = cell

        visited = set()
        path = set()

        def dfs(c: str) -> bool:
            path.add(c)

            c_cell: Cell = self.cells[c]

            for child in c_cell.children:
                if child in path:
                    return True
                if child not in visited and dfs(child):
                        return True
            
            visited.add(c)
            path.remove(c)
            return False

        if dfs(key):
            self.cells[key] = old_cell
            raise ValueError("")

        if key in self.cached_values:
            del self.cached_values[key]

        if old_cell:
            for c in old_cell.children:
                c_cell = self.cells[c]
                if key in c_cell.parents:
                    c_cell.parents.remove(key)

        for c in cell.children:
            c_cell = self.cells[c]
            if key not in c_cell.parents:
                c_cell.parents.append(key)

        def visit_parent(c_key) -> None:
            if c_key in self.cached_values:
                del self.cached_values[c_key]
            c_cell = self.cells[c_key]
            for p in c_cell.parents:
                visit_parent(p)

        visit_parent(key)
