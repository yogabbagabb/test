This specification follows the logic of the first snippet you provided (focusing on the `Cell` data structure) while incorporating the requirements of a typical coding interview.

### Problem Specification: Minimalist Spreadsheet Engine

Design a class `Spreadsheet` that manages a collection of cells. Each cell can either hold a static integer or a functional dependency on **exactly two** other cells.

---

### 1. Data Structures

You must define a `Cell` object or structure to store:

* **Value:** An integer (or `None` if not yet computed).
* **Dependencies:** References to exactly two other cells (e.g., `child1` and `child2`).
* **Dependents:** A collection of cells that rely on this cell (to facilitate updates).

### 2. Required Methods

#### `set_cell(key: str, value: int = None, child1: str = None, child2: str = None)`

Sets or updates the contents of a cell at a specific coordinate (e.g., "A1").

* If `value` is provided, the cell is a "leaf" (a raw number).
* If `child1` and `child2` are provided, the cell's value is the **sum** of those two cells.
* **Update Logic:** If an existing cell is updated, any previously cached values in its "parent" cells must be invalidated or updated.
* **Validation:** You must detect if this update creates a **circular dependency** (e.g., A1 depends on B1, and B1 is updated to depend on A1). If a cycle is detected, the update should be rejected (throw an exception).

#### `get_cell_value(key: str) -> int`

Returns the integer value of the cell at the given coordinate.

* **Memoization:** If a cell's value has already been calculated and its dependencies haven't changed, return the cached value.
* **Recursive Calculation:** If the value is not cached, calculate it by fetching the values of its children.
* **Missing Cells:** If a coordinate is referenced but hasn't been "set" yet, treat its value as `0`.

---

### 3. Constraints & Expectations

* **Efficiency:** Calling `get_cell_value` multiple times on a large tree of dependencies should be $O(1)$ after the first calculation (until a dependency changes).
* **Scalability:** When a "leaf" cell (a raw value) is changed, you should not recalculate the *entire* spreadsheet. Only the cells that directly or indirectly depend on that leaf should be affected.
* **Graph Traversal:** Use Depth First Search (DFS) for both value calculation and cycle detection.

---

### 4. Boilerplate Code

```python
class Cell:
    def __init__(self, value=None, child1=None, child2=None):
        self.value = value
        self.child1 = child1
        self.child2 = child2
        # You may need additional fields for caching or tracking parents

class Spreadsheet:
    def __init__(self):
        self.cells = {} # Map of string keys to Cell objects

    def set_cell(self, key: str, value: int = None, child1: str = None, child2: str = None):
        """
        Set a cell as a raw value OR as the sum of two other cells.
        Must check for circular dependencies.
        """
        pass

    def get_cell_value(self, key: str) -> int:
        """
        Return the value of the cell. 
        Use memoization to avoid redundant calculations.
        """
        pass

```

---

**Would you like me to provide a few test cases (Input/Output) to help you verify your implementation once you've started?**