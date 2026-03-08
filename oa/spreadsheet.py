from collections import deque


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
        q = deque([])
        q.append((key, None))
        visited = set()
        value = 0
        while q:
            c_key, _ = q.popleft()
            if c_key in self.cached_values:
                value += self.cached_values[c_key]
            else:
                cell: Cell = self.cells[c_key]
                if not cell.children:
                    value += cell.value if cell.value else 0
                else:
                    value += cell.value if cell.value else 0
                    for c in cell.children:
                        if (c, c_key) not in visited:
                            visited.add((c, c_key))
                            q.append((c, c_key))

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

        def dfs(current):

            visited.add(current)
            path.add(current)

            for child in self.cells[current].children:
                if child in path:
                    return True

                if child not in visited:
                    if dfs(child):
                        return True

            path.remove(current)
            return False

        for c in self.cells:
            if dfs(c):
                self.cells[key] = old_cell
                raise ValueError("")

        if key in self.cached_values:
            del self.cached_values[key]
        if old_cell:
            q = deque([])
            for parent in old_cell.parents:
                q.append(parent)
            visited = set()

            while q:
                q_key = q.popleft()
                if q_key in self.cached_values:
                    del self.cached_values[q_key]

                q_cell = self.cells[q_key]
                for parent in q_cell.parents:
                    if parent not in visited:
                        visited.add(parent)
                        q.append(parent)
