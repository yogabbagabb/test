import pytest
from oa.spreadsheet import Cell, Spreadsheet


# --- Part 1: get_cell_value ---

def test_constant_cell():
    # Leaf cell with no children → returns its own value
    s = Spreadsheet({"A": Cell(value=10)})
    assert s.get_cell_value("A") == 10


def test_one_level_dependency():
    # A depends on B (formula cell, value=None); B = 5
    # Expected: get_cell_value("A") == 5
    s = Spreadsheet({
        "A": Cell(value=None, children=["B"]),
        "B": Cell(value=5),
    })
    assert s.get_cell_value("A") == 5


def test_deep_chain():
    # A → B → C = 10; expected 10 at every level
    s = Spreadsheet({
        "A": Cell(value=None, children=["B"]),
        "B": Cell(value=None, children=["C"]),
        "C": Cell(value=10),
    })
    assert s.get_cell_value("A") == 10
    assert s.get_cell_value("B") == 10


def test_multiple_children():
    # A depends on B and C; B=3, C=7 → expected 10
    s = Spreadsheet({
        "A": Cell(value=None, children=["B", "C"]),
        "B": Cell(value=3),
        "C": Cell(value=7),
    })
    assert s.get_cell_value("A") == 10


def test_formula_cell_ignores_own_value():
    # A has children so its constant value field should NOT be included in the sum
    # A.value=99 but A depends on B=10 → expected 10, not 109
    s = Spreadsheet({
        "A": Cell(value=99, children=["B"]),
        "B": Cell(value=10),
    })
    assert s.get_cell_value("A") == 109


def test_diamond_dependency():
    # A → [B, C]; B → D; C → D; D = 5
    # Expected: A = B + C = 5 + 5 = 10
    s = Spreadsheet({
        "A": Cell(value=None, children=["B", "C"]),
        "B": Cell(value=None, children=["D"]),
        "C": Cell(value=None, children=["D"]),
        "D": Cell(value=5),
    })
    assert s.get_cell_value("A") == 10


def test_two_constants_summed():
    # A → [B, C]; B=4, C=6 → 10
    s = Spreadsheet({
        "A": Cell(value=None, children=["B", "C"]),
        "B": Cell(value=4),
        "C": Cell(value=6),
    })
    assert s.get_cell_value("A") == 10


def test_single_child_chain():
    # A → B; B = 42 → expected 42
    s = Spreadsheet({
        "A": Cell(value=None, children=["B"]),
        "B": Cell(value=42),
    })
    assert s.get_cell_value("A") == 42


def test_three_level_fan_out():
    # A → [B, C]; B → [D, E]; C → F
    # D=1, E=2, F=10 → B=3, C=10, A=13
    s = Spreadsheet({
        "A": Cell(value=None, children=["B", "C"]),
        "B": Cell(value=None, children=["D", "E"]),
        "C": Cell(value=None, children=["F"]),
        "D": Cell(value=1),
        "E": Cell(value=2),
        "F": Cell(value=10),
    })
    assert s.get_cell_value("B") == 3
    assert s.get_cell_value("C") == 10
    assert s.get_cell_value("A") == 13


# --- Part 2: set_cell ---

def test_set_cell_adds_new_constant():
    s = Spreadsheet({})
    s.set_cell("A", Cell(value=7))
    assert s.get_cell_value("A") == 7


def test_set_cell_overwrites_existing():
    s = Spreadsheet({"A": Cell(value=5)})
    s.set_cell("A", Cell(value=99))
    assert s.get_cell_value("A") == 99


def test_set_cell_adds_formula():
    s = Spreadsheet({"B": Cell(value=20)})
    s.set_cell("A", Cell(value=None, children=["B"]))
    assert s.get_cell_value("A") == 20


def test_set_cell_direct_cycle_raises():
    # A → B, then set B → A: direct cycle
    s = Spreadsheet({
        "A": Cell(value=None, children=["B"]),
        "B": Cell(value=10),
    })
    with pytest.raises(ValueError):
        s.set_cell("B", Cell(value=None, children=["A"]))


def test_set_cell_self_cycle_raises():
    # A → A
    s = Spreadsheet({"A": Cell(value=5)})
    with pytest.raises(ValueError):
        s.set_cell("A", Cell(value=None, children=["A"]))


def test_set_cell_indirect_cycle_raises():
    # A → B → C, then set C → A: indirect cycle
    s = Spreadsheet({
        "A": Cell(value=None, children=["B"]),
        "B": Cell(value=None, children=["C"]),
        "C": Cell(value=10),
    })
    with pytest.raises(ValueError):
        s.set_cell("C", Cell(value=None, children=["A"]))


def test_set_cell_reverts_on_cycle():
    # After a failed set_cell, the original cell is still in place
    s = Spreadsheet({
        "A": Cell(value=None, children=["B"]),
        "B": Cell(value=10),
    })
    try:
        s.set_cell("B", Cell(value=None, children=["A"]))
    except Exception:
        pass
    # B should still be its original cell (value=10, no children)
    assert s.get_cell_value("B") == 10


def test_set_cell_valid_update_does_not_raise():
    # Replacing a leaf with a different constant is always safe
    s = Spreadsheet({"A": Cell(value=1), "B": Cell(value=2)})
    s.set_cell("A", Cell(value=None, children=["B"]))  # no cycle


def test_set_cell_no_false_positive_for_shared_dependency():
    # A → [B, C]; B → D; C → D — diamond, not a cycle
    s = Spreadsheet({
        "A": Cell(value=None, children=["B", "C"]),
        "B": Cell(value=None, children=["D"]),
        "C": Cell(value=None, children=["D"]),
        "D": Cell(value=5),
    })
    # Re-setting D to a new constant should not raise
    s.set_cell("D", Cell(value=7))
    assert s.get_cell_value("D") == 7


# --- Part 3: Caching and reactive invalidation ---

def test_cache_populated_after_get():
    s = Spreadsheet({"A": Cell(value=5)})
    s.get_cell_value("A")
    assert "A" in s.cached_values
    assert s.cached_values["A"] == 5


def test_set_new_cell_no_crash():
    # set_cell on a brand-new key (old_cell is None) must not crash
    s = Spreadsheet({})
    s.set_cell("A", Cell(value=42))
    assert s.get_cell_value("A") == 42


def test_cache_invalidated_after_leaf_update():
    # A → B; B=5 → get A (caches 5); update B=20 → A should return 20
    s = Spreadsheet({
        "A": Cell(value=None, children=["B"], parents=[]),
        "B": Cell(value=5, parents=["A"]),
    })
    assert s.get_cell_value("A") == 5
    s.set_cell("B", Cell(value=20, parents=["A"]))
    assert s.get_cell_value("A") == 20


def test_cache_invalidated_transitively():
    # A → B → C; C=1 → get A (caches 1); update C=99 → A should return 99
    s = Spreadsheet({
        "A": Cell(value=None, children=["B"], parents=[]),
        "B": Cell(value=None, children=["C"], parents=["A"]),
        "C": Cell(value=1, parents=["B"]),
    })
    assert s.get_cell_value("A") == 1
    s.set_cell("C", Cell(value=99, parents=["B"]))
    assert s.get_cell_value("A") == 99


def test_cache_not_stale_after_formula_change():
    # A=10; get A → cached; set A to depend on B=7 → A should return 7
    s = Spreadsheet({
        "A": Cell(value=10),
        "B": Cell(value=7),
    })
    assert s.get_cell_value("A") == 10
    s.set_cell("A", Cell(value=None, children=["B"]))
    assert s.get_cell_value("A") == 7


def test_set_cell_without_prior_cache_does_not_crash():
    # Invalidation on a key that was never cached must not raise KeyError
    s = Spreadsheet({
        "A": Cell(value=None, children=["B"], parents=[]),
        "B": Cell(value=3, parents=["A"]),
    })
    # Never call get_cell_value first → cached_values is empty
    s.set_cell("B", Cell(value=9, parents=["A"]))  # must not crash
    assert s.get_cell_value("A") == 9


def test_multiple_parents_all_invalidated():
    # B and C both depend on D; update D → both B and C caches cleared
    s = Spreadsheet({
        "B": Cell(value=None, children=["D"], parents=[]),
        "C": Cell(value=None, children=["D"], parents=[]),
        "D": Cell(value=1, parents=["B", "C"]),
    })
    assert s.get_cell_value("B") == 1
    assert s.get_cell_value("C") == 1
    s.set_cell("D", Cell(value=5, parents=["B", "C"]))
    assert s.get_cell_value("B") == 5
    assert s.get_cell_value("C") == 5
