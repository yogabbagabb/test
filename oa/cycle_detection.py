"""
Cycle Detection Exercises
=========================

Exercise 1 — Directed graph, DFS
---------------------------------
Use depth-first search with a "current path" set to detect back edges.
A back edge (to a node already on the current recursion stack) means a cycle.

Exercise 2 — Directed graph, Kahn's algorithm (BFS / topological sort)
-----------------------------------------------------------------------
Compute in-degrees, repeatedly remove nodes with in-degree 0.
If any nodes remain when the queue empties, a cycle exists.

Exercise 3 — Undirected graph, DFS
------------------------------------
DFS but track the parent of each node. A cycle exists if you visit a
neighbour that is already visited AND is not the immediate parent.

Exercise 4 — Undirected graph, Union-Find
------------------------------------------
Process each edge (u, v). If u and v are already in the same component,
adding this edge would create a cycle. Otherwise union the two sets.

Graph representation
--------------------
All functions receive an adjacency list:
    graph: dict[str, list[str]]   e.g. {"A": ["B", "C"], "B": [], "C": []}

Exercise 4 receives a plain edge list instead:
    edges: list[tuple[str, str]]  e.g. [("A","B"), ("B","C"), ("C","A")]
"""


def has_cycle_directed_dfs(graph: dict[str, list[str]]) -> bool:
    visited = set()
    path = set()

    def dfs(node) -> bool:

        path.add(node)

        for child in graph[node]:
            if child in path:
                return True
            if child not in visited and dfs(child):
                return True

        visited.add(node)
        path.remove(node)
        return False

    for node in graph:
        if node not in visited and dfs(node):
            return True

    return False


def has_cycle_directed_kahn(graph: dict[str, list[str]]) -> bool:
    """Return True if the directed graph contains at least one cycle."""
    return False


def has_cycle_undirected_dfs(graph: dict[str, list[str]]) -> bool:
    """Return True if the undirected graph contains at least one cycle."""
    visited = set()

    def dfs(entry) -> bool:
        print(entry, visited)
        node, parent = entry
        visited.add(node)

        for neighbor in graph[node]:
            if neighbor in visited and neighbor != parent:
                return True
            elif neighbor not in visited and dfs((neighbor, node)):
                return True

        return False

    for key in graph:
        if key not in visited and dfs((key, None)):
            return True

    return False


def has_cycle_undirected_union_find(edges: list[tuple[str, str]]) -> bool:
    """Return True if the undirected graph (given as an edge list) contains a cycle."""
    return False
