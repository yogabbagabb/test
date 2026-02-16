from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import cmp_to_key
from typing import Any


@dataclass(frozen=True)
class Column:
    name: str


@dataclass
class Row:
    entries: dict[Column, Any]


class Table:
    name: str
    columns: list[Column]
    rows: list[Row]

    def __init__(self, name, columns, rows):
        self.name = name
        self.columns = columns
        self.rows = rows

    def add_row(self, row: Row) -> None:
        self.rows.append(row)


class SQLSystem():

    def __init__(self):
        self.table_map: dict[str, Table] = {}

    def create_table(self, table_name: str, columns: list[Column]) -> None:
        self.table_map[table_name] = Table(table_name, columns, [])

    def add_row(self, table_name, row: Row) -> None:
        self.table_map[table_name].add_row(row)

    def query_row(
        self,
        table_name: str,
        where_clause: Callable[[Row], bool] = None,
        order_by_comparator: Callable[[Row, Row], int] = None,
    ) -> list[Row]:
        rows = self.table_map[table_name].rows
        if where_clause:
            rows = list(filter(where_clause, rows))
        if order_by_comparator:
            rows = sorted(rows, key=cmp_to_key(order_by_comparator))
        return rows

