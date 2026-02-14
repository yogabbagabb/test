import pytest

from problems.sql_query_support import Column, Row, SQLSystem, Table


def col(row: Row, name: str):
    """Get value for a column by name from a row."""
    for c, v in row.entries.items():
        if c.name == name:
            return v
    raise KeyError(name)


class TestSQLQuerySupport2:
    """Tests that exercise sql_query_support and expose implementation bugs."""

    @pytest.fixture
    def sample_table(self) -> Table:
        columns = [Column("name"), Column("age"), Column("city")]
        return Table("people", columns, [])

    @pytest.fixture
    def db(self, sample_table: Table):
        db = SQLSystem()
        db.create_table(sample_table.name, sample_table.columns)
        return db

    def test_create_table(self, db, sample_table: Table) -> None:
        """create_table registers the table in table_map."""
        assert sample_table.name in db.table_map
        t = db.table_map[sample_table.name]
        assert t.name == sample_table.name
        assert len(t.columns) == 3
        assert t.rows == []

    def test_add_row(self, db, sample_table: Table) -> None:
        """add_row appends to the table and get via table_map reflects it."""
        t = db.table_map[sample_table.name]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        row = Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"})
        db.add_row(sample_table.name, row)
        assert len(t.rows) == 1
        assert col(t.rows[0], "name") == "Alice"
        assert col(t.rows[0], "age") == 30
        assert col(t.rows[0], "city") == "NYC"

    def test_query_row_no_filter(self, db, sample_table: Table) -> None:
        """query_row with no where_clause returns all rows."""
        t = db.table_map[sample_table.name]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row(sample_table.name, Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row(sample_table.name, Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))
        results = db.query_row(sample_table.name)
        assert len(results) == 2
        assert col(results[0], "name") in ("Alice", "Bob")
        assert col(results[1], "name") in ("Alice", "Bob")

    def test_query_row_with_where_clause(self, db, sample_table: Table) -> None:
        """query_row with where_clause filters rows."""
        t = db.table_map[sample_table.name]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row(sample_table.name, Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row(sample_table.name, Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))
        db.add_row(sample_table.name, Row(entries={name_col: "Carol", age_col: 30, city_col: "NYC"}))
        results = db.query_row(
            sample_table.name,
            where_clause=lambda r: col(r, "city") == "NYC",
        )
        assert len(results) == 2
        assert {col(r, "name") for r in results} == {"Alice", "Carol"}

    def test_query_row_with_order_by(self, db, sample_table: Table) -> None:
        """query_row with order_by_comparator returns rows in that order."""
        t = db.table_map[sample_table.name]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row(sample_table.name, Row(entries={name_col: "Carol", age_col: 35, city_col: "Boston"}))
        db.add_row(sample_table.name, Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row(sample_table.name, Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))

        def by_age(a: Row, b: Row) -> int:
            va, vb = col(a, "age"), col(b, "age")
            return (va > vb) - (va < vb)

        results = db.query_row(sample_table.name, order_by_comparator=by_age)
        assert [col(r, "name") for r in results] == ["Bob", "Alice", "Carol"]

    def test_query_row_filter_and_order(self, db, sample_table: Table) -> None:
        """query_row with both where_clause and order_by_comparator applies both."""
        t = db.table_map[sample_table.name]
        name_col, age_col, city_col = t.columns[0], t.columns[1], t.columns[2]
        db.add_row(sample_table.name, Row(entries={name_col: "Alice", age_col: 30, city_col: "NYC"}))
        db.add_row(sample_table.name, Row(entries={name_col: "Bob", age_col: 25, city_col: "LA"}))
        db.add_row(sample_table.name, Row(entries={name_col: "Carol", age_col: 35, city_col: "NYC"}))

        def by_name(a: Row, b: Row) -> int:
            return -1 if col(a, "name") < col(b, "name") else (1 if col(a, "name") > col(b, "name") else 0)

        results = db.query_row(
            sample_table.name,
            where_clause=lambda r: col(r, "city") == "NYC",
            order_by_comparator=by_name,
        )
        assert [col(r, "name") for r in results] == ["Alice", "Carol"]
