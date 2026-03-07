from collections.abc import Callable
from dataclasses import dataclass
from functools import cmp_to_key


@dataclass
class Table:
    columns: list[str]
    rows: list[dict]

    def add_row(self, row: dict) -> None:
        self.rows.append(row)

    def query_row(self, column_name, value) -> list[dict]:
        return [r for r in self.rows if r[column_name] == value]

    def query_row_by_predicate(self, predicate: Callable[dict, bool]) -> list[dict]:
        return [r for r in self.rows if predicate(r)]

    def order_by(self, column_name, increasing=True) -> list[dict]:
        def comparator(r1, r2):
            if r1[column_name] < r2[column_name]:
                return -1
            elif r1[column_name] > r2[column_name]:
                return 1
            else:
                return 0

        return sorted(self.rows, key=cmp_to_key(comparator), reverse=(not increasing))
