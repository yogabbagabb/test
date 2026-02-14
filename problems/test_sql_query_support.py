import pytest

from problems.sql_query_support import Column, Row, SQLSystem, Table


def col(row: Row, name: str) -> str | int:
    """Get value for a column by name from a row (uses first matching column)."""
    for c, v in row.entries.items():
        if c.name == name:
            return v
    raise KeyError(name)


class TestSQLSystem:
    """Tests for in-memory SQL-like database: create table, add row, query (single/multiple AND/OR, comparison, order by)."""

    @pytest.fixture
    def db(self) -> SQLSystem:
        return SQLSystem()

    @pytest.fixture
    def people_table(self) -> Table:
        return Table("people", column_names=["name", "age", "city"])

    def test_create_table_with_columns(self, db: SQLSystem, people_table: Table) -> None:
        db.create_table(people_table)
        assert "people" in db.table_map
        assert db.table_map["people"].column_names == ["name", "age", "city"]
        assert len(db.table_map["people"].columns) == 3

    def test_add_row(self, db: SQLSystem, people_table: Table) -> None:
        db.create_table(people_table)
        t = db.table_map["people"]
        row = Row(entries={t.columns[0]: "Alice", t.columns[1]: 30, t.columns[2]: "NYC"})
        db.add_row("people", row)
        assert len(t.rows) == 1
        assert col(t.rows[0], "name") == "Alice"
        assert col(t.rows[0], "age") == 30
        assert col(t.rows[0], "city") == "NYC"

    def test_query_by_single_column(self, db: SQLSystem, people_table: Table) -> None:
        db.create_table(people_table)
        t = db.table_map["people"]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row("people", Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row("people", Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))
        db.add_row("people", Row(entries={name_col: "Carol", age_col: 30, city_col: "NYC"}))

        results = db.query("people", where_clause=lambda r: col(r, "city") == "NYC")
        assert len(results) == 2
        assert {col(r, "name") for r in results} == {"Alice", "Carol"}

    def test_query_by_multiple_columns_and(self, db: SQLSystem, people_table: Table) -> None:
        db.create_table(people_table)
        t = db.table_map["people"]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row("people", Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row("people", Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))
        db.add_row("people", Row(entries={name_col: "Carol", age_col: 30, city_col: "Boston"}))

        where = lambda r: col(r, "age") == 30 and col(r, "city") == "NYC"
        results = db.query("people", where_clause=where)
        assert len(results) == 1
        assert col(results[0], "name") == "Alice"

    def test_query_by_multiple_columns_or(self, db: SQLSystem, people_table: Table) -> None:
        db.create_table(people_table)
        t = db.table_map["people"]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row("people", Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row("people", Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))
        db.add_row("people", Row(entries={name_col: "Carol", age_col: 35, city_col: "Boston"}))

        where = lambda r: col(r, "name") == "Alice" or col(r, "name") == "Carol"
        results = db.query("people", where_clause=where)
        assert len(results) == 2
        assert {col(r, "name") for r in results} == {"Alice", "Carol"}

    def test_query_greater_than(self, db: SQLSystem, people_table: Table) -> None:
        db.create_table(people_table)
        t = db.table_map["people"]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row("people", Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row("people", Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))
        db.add_row("people", Row(entries={name_col: "Carol", age_col: 35, city_col: "Boston"}))

        results = db.query("people", where_clause=lambda r: col(r, "age") > 28)
        assert len(results) == 2
        assert {col(r, "name") for r in results} == {"Alice", "Carol"}

    def test_query_less_than(self, db: SQLSystem, people_table: Table) -> None:
        db.create_table(people_table)
        t = db.table_map["people"]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row("people", Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row("people", Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))

        results = db.query("people", where_clause=lambda r: col(r, "age") < 28)
        assert len(results) == 1
        assert col(results[0], "name") == "Bob"

    def test_query_order_by(self, db: SQLSystem, people_table: Table) -> None:
        db.create_table(people_table)
        t = db.table_map["people"]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row("people", Row(entries={name_col: "Carol", age_col: 35, city_col: "Boston"}))
        db.add_row("people", Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row("people", Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))

        def compare_age(a: Row, b: Row) -> int:
            va, vb = col(a, "age"), col(b, "age")
            return (va > vb) - (va < vb)

        results = db.query("people", where_clause=lambda r: True, comparator=compare_age)
        assert [col(r, "name") for r in results] == ["Bob", "Alice", "Carol"]

    def test_query_filter_and_order_by(self, db: SQLSystem, people_table: Table) -> None:
        db.create_table(people_table)
        t = db.table_map["people"]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row("people", Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row("people", Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))
        db.add_row("people", Row(entries={name_col: "Carol", age_col: 35, city_col: "NYC"}))

        where = lambda r: col(r, "city") == "NYC"
        def compare_name(a: Row, b: Row) -> int:
            return -1 if col(a, "name") < col(b, "name") else (1 if col(a, "name") > col(b, "name") else 0)

        results = db.query("people", where_clause=where, comparator=compare_name)
        assert [col(r, "name") for r in results] == ["Alice", "Carol"]

    def test_query_no_comparator_returns_unsorted(self, db: SQLSystem, people_table: Table) -> None:
        db.create_table(people_table)
        t = db.table_map["people"]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row("people", Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row("people", Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))

        results = db.query("people", where_clause=lambda r: True)
        assert len(results) == 2
