import pytest
from oa.cycle_detection import (
    has_cycle_directed_dfs,
    has_cycle_directed_kahn,
    has_cycle_undirected_dfs,
    has_cycle_undirected_union_find,
)

DIRECTED_IMPLS = [has_cycle_directed_dfs, has_cycle_directed_kahn]


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_empty_graph(fn):
    assert fn({}) is False


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_single_node_no_self_loop(fn):
    assert fn({"A": []}) is False


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_self_loop(fn):
    # A -> A
    assert fn({"A": ["A"]}) is True


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_simple_cycle(fn):
    # A -> B -> A
    assert fn({"A": ["B"], "B": ["A"]}) is True


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_triangle_cycle(fn):
    # A -> B -> C -> A
    assert fn({"A": ["B"], "B": ["C"], "C": ["A"]}) is True


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_linear_chain_no_cycle(fn):
    assert fn({"A": ["B"], "B": ["C"], "C": []}) is False


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_dag_no_cycle(fn):
    # Diamond: A -> [B, C]; B -> D; C -> D
    assert fn({"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}) is False


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_cycle_not_from_root(fn):
    # A -> B; C -> D -> C (cycle in disconnected component)
    assert fn({"A": ["B"], "B": [], "C": ["D"], "D": ["C"]}) is True


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_disconnected_no_cycle(fn):
    assert fn({"A": ["B"], "B": [], "C": ["D"], "D": []}) is False


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_longer_cycle(fn):
    # A -> B -> C -> D -> E -> B
    assert fn({"A": ["B"], "B": ["C"], "C": ["D"], "D": ["E"], "E": ["B"]}) is True


@pytest.mark.parametrize("fn", DIRECTED_IMPLS)
def test_directed_fork_no_cycle(fn):
    assert fn({"A": ["B", "C", "D"], "B": [], "C": [], "D": []}) is False


# ─────────────────────────────────────────────
# Undirected DFS
# ─────────────────────────────────────────────

def test_undirected_dfs_empty():
    assert has_cycle_undirected_dfs({}) is False


def test_undirected_dfs_single_node():
    assert has_cycle_undirected_dfs({"A": []}) is False


def test_undirected_dfs_two_nodes_edge_no_cycle():
    # A -- B
    assert has_cycle_undirected_dfs({"A": ["B"], "B": ["A"]}) is False


def test_undirected_dfs_triangle_cycle():
    # A -- B -- C -- A
    g = {"A": ["B", "C"], "B": ["A", "C"], "C": ["B", "A"]}
    assert has_cycle_undirected_dfs(g) is True


def test_undirected_dfs_tree_no_cycle():
    g = {"A": ["B", "C", "D"], "B": ["A"], "C": ["A"], "D": ["A"]}
    assert has_cycle_undirected_dfs(g) is False


def test_undirected_dfs_path_graph_no_cycle():
    # A -- B -- C -- D
    g = {"A": ["B"], "B": ["A", "C"], "C": ["B", "D"], "D": ["C"]}
    assert has_cycle_undirected_dfs(g) is False


def test_undirected_dfs_cycle_in_disconnected_component():
    g = {
        "A": ["B"], "B": ["A"],
        "C": ["D", "E"], "D": ["C", "E"], "E": ["D", "C"],
    }
    assert has_cycle_undirected_dfs(g) is True


def test_undirected_dfs_disconnected_no_cycle():
    g = {"A": ["B"], "B": ["A"], "C": ["D"], "D": ["C"]}
    assert has_cycle_undirected_dfs(g) is False


def test_undirected_dfs_four_cycle():
    # Square: A -- B -- C -- D -- A
    g = {
        "A": ["B", "D"], "B": ["A", "C"],
        "C": ["B", "D"], "D": ["C", "A"],
    }
    assert has_cycle_undirected_dfs(g) is True


# ─────────────────────────────────────────────
# Union-Find
# ─────────────────────────────────────────────

def test_union_find_empty():
    assert has_cycle_undirected_union_find([]) is False


def test_union_find_single_edge_no_cycle():
    assert has_cycle_undirected_union_find([("A", "B")]) is False


def test_union_find_triangle_cycle():
    assert has_cycle_undirected_union_find([("A", "B"), ("B", "C"), ("C", "A")]) is True


def test_union_find_tree_no_cycle():
    assert has_cycle_undirected_union_find([("A", "B"), ("A", "C"), ("A", "D")]) is False


def test_union_find_path_no_cycle():
    assert has_cycle_undirected_union_find([("A", "B"), ("B", "C"), ("C", "D")]) is False


def test_union_find_extra_edge_creates_cycle():
    assert has_cycle_undirected_union_find([("A", "B"), ("B", "C"), ("A", "C")]) is True


def test_union_find_disconnected_with_cycle():
    edges = [("X", "Y"), ("A", "B"), ("B", "C"), ("C", "A")]
    assert has_cycle_undirected_union_find(edges) is True


def test_union_find_disconnected_no_cycle():
    assert has_cycle_undirected_union_find([("A", "B"), ("C", "D"), ("E", "F")]) is False


def test_union_find_four_node_cycle():
    # Square A-B-C-D-A
    edges = [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")]
    assert has_cycle_undirected_union_find(edges) is True
