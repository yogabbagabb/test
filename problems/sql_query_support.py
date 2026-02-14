from collections.abc import Callable
from dataclasses import dataclass
from functools import cmp_to_key


@dataclass(frozen=True)
class Column:
    name: str


@dataclass
class Row:
    entries: dict[Column, str | int]


class Table:
    def __init__(self, name: str, column_names: list[str] | None = None):
        self.name = name
        self.column_names = column_names or []
        self.columns = [Column(n) for n in self.column_names]
        self.rows: list[Row] = []

    def add_row(self, row: Row) -> None:
        self.rows.append(row)


"""
A and (B or C)

(A and B) or (A and C)
"""


class SQLSystem:
    def __init__(self):
        self.tables: list[Table] = []
        self.table_map: dict[str, Table] = {}

    def create_table(self, table: Table) -> None:
        self.tables.append(table)
        self.table_map[table.name] = table

    def add_row(self, table_name: str, row: Row) -> None:
        """
        TODO: Check to see that a row already doesn't exist
        """
        self.table_map[table_name].add_row(row)

    def query(
        self,
        table_name: str,
        where_clause: Callable[[Row], bool],
        comparator: Callable[[Row, Row], int] | None = None,
    ) -> list[Row]:
        table: Table = self.table_map[table_name]
        filtered_rows = list(filter(where_clause, table.rows))
        if comparator is not None:
            filtered_rows = sorted(filtered_rows, key=cmp_to_key(comparator))
        return filtered_rows
