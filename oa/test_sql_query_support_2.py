import pytest
from oa.sql_query_support_2 import Table


@pytest.fixture
def people():
    t = Table(columns=["name", "age", "city"], rows=[])
    t.add_row({"name": "Alice", "age": 30, "city": "NYC"})
    t.add_row({"name": "Bob",   "age": 25, "city": "LA"})
    t.add_row({"name": "Carol", "age": 30, "city": "LA"})
    t.add_row({"name": "Dave",  "age": 40, "city": "NYC"})
    return t


# --- add_row ---

def test_add_row_increases_count():
    t = Table(columns=["x"], rows=[])
    t.add_row({"x": 1})
    t.add_row({"x": 2})
    assert len(t.rows) == 2


# --- query_row (single column equality) ---

def test_query_row_single_match(people):
    result = people.query_row("name", "Alice")
    assert result == [{"name": "Alice", "age": 30, "city": "NYC"}]

def test_query_row_multiple_matches(people):
    result = people.query_row("age", 30)
    assert len(result) == 2
    assert all(r["age"] == 30 for r in result)

def test_query_row_no_match(people):
    assert people.query_row("name", "Zara") == []

def test_query_row_city(people):
    result = people.query_row("city", "LA")
    assert len(result) == 2
    assert all(r["city"] == "LA" for r in result)


# --- query_row_by_predicate: multi-column AND / OR ---

def test_predicate_and(people):
    result = people.query_row_by_predicate(
        lambda r: r["age"] == 30 and r["city"] == "LA"
    )
    assert len(result) == 1
    assert result[0]["name"] == "Carol"

def test_predicate_or(people):
    result = people.query_row_by_predicate(
        lambda r: r["name"] == "Alice" or r["name"] == "Dave"
    )
    assert {r["name"] for r in result} == {"Alice", "Dave"}

def test_predicate_and_no_match(people):
    result = people.query_row_by_predicate(
        lambda r: r["city"] == "NYC" and r["age"] == 25
    )
    assert result == []


# --- query_row_by_predicate: greater / less than ---

def test_predicate_greater_than(people):
    result = people.query_row_by_predicate(lambda r: r["age"] > 30)
    assert len(result) == 1
    assert result[0]["name"] == "Dave"

def test_predicate_less_than(people):
    result = people.query_row_by_predicate(lambda r: r["age"] < 30)
    assert len(result) == 1
    assert result[0]["name"] == "Bob"

def test_predicate_gte(people):
    result = people.query_row_by_predicate(lambda r: r["age"] >= 30)
    assert len(result) == 3

def test_predicate_no_match(people):
    assert people.query_row_by_predicate(lambda r: r["age"] > 100) == []

def test_predicate_all_match(people):
    assert len(people.query_row_by_predicate(lambda r: True)) == 4

def test_predicate_combined_and_or(people):
    # (age > 30) OR (city == "LA" AND age < 30)
    result = people.query_row_by_predicate(
        lambda r: r["age"] > 30 or (r["city"] == "LA" and r["age"] < 30)
    )
    assert {r["name"] for r in result} == {"Dave", "Bob"}


# --- order_by ---

def test_order_by_age_ascending(people):
    result = people.order_by("age", increasing=True)
    ages = [r["age"] for r in result]
    assert ages == sorted(ages)

def test_order_by_age_descending(people):
    result = people.order_by("age", increasing=False)
    ages = [r["age"] for r in result]
    assert ages == sorted(ages, reverse=True)

def test_order_by_name_ascending(people):
    result = people.order_by("name", increasing=True)
    names = [r["name"] for r in result]
    assert names == sorted(names)

def test_order_by_name_descending(people):
    result = people.order_by("name", increasing=False)
    names = [r["name"] for r in result]
    assert names == sorted(names, reverse=True)

def test_order_by_does_not_mutate(people):
    original = [r["name"] for r in people.rows]
    people.order_by("age")
    assert [r["name"] for r in people.rows] == original

def test_order_by_empty_table():
    t = Table(columns=["x"], rows=[])
    assert t.order_by("x") == []

def test_order_by_default_is_ascending(people):
    result_default = people.order_by("age")
    result_asc = people.order_by("age", increasing=True)
    assert result_default == result_asc
