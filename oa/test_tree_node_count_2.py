import pytest
from oa.tree_node_count_2 import Node


def wire(nodes):
    """Route send_message to the target node's receive_message."""
    node_map = {n.id: n for n in nodes}
    for node in nodes:
        def make_send(n):
            def send_message(to_id, msg):
                node_map[to_id].receive_message(n.id, msg)
            n.send_message = send_message
        make_send(node)


def trigger(root):
    root.receive_message(None, "count")


# --- Tests ---

def test_single_node(capsys):
    root = Node(1, None, [])
    wire([root])
    trigger(root)
    assert capsys.readouterr().out.strip() == "1"


def test_root_two_leaves(capsys):
    l1 = Node(2, None, [])
    l2 = Node(3, None, [])
    root = Node(1, None, [l1, l2])
    l1.parent = root
    l2.parent = root
    wire([root, l1, l2])
    trigger(root)
    assert capsys.readouterr().out.strip() == "3"


def test_linear_chain(capsys):
    # root → A → leaf
    leaf = Node(3, None, [])
    a = Node(2, None, [leaf])
    root = Node(1, None, [a])
    a.parent = root
    leaf.parent = a
    wire([root, a, leaf])
    trigger(root)
    assert capsys.readouterr().out.strip() == "3"


def test_wide_tree(capsys):
    # root → [A, B, C] all leaves
    a = Node(2, None, [])
    b = Node(3, None, [])
    c = Node(4, None, [])
    root = Node(1, None, [a, b, c])
    a.parent = b.parent = c.parent = root
    wire([root, a, b, c])
    trigger(root)
    assert capsys.readouterr().out.strip() == "4"


def test_deep_tree(capsys):
    # root → A → B → [L1, L2]  (5 nodes)
    l1 = Node(4, None, [])
    l2 = Node(5, None, [])
    b = Node(3, None, [l1, l2])
    a = Node(2, None, [b])
    root = Node(1, None, [a])
    a.parent = root
    b.parent = a
    l1.parent = l2.parent = b
    wire([root, a, b, l1, l2])
    trigger(root)
    assert capsys.readouterr().out.strip() == "5"


def test_linear_chain_depth_6(capsys):
    # root → 1 → 2 → 3 → 4 → leaf  (6 nodes, purely linear)
    leaf = Node(6, None, [])
    n4 = Node(5, None, [leaf])
    n3 = Node(4, None, [n4])
    n2 = Node(3, None, [n3])
    n1 = Node(2, None, [n2])
    root = Node(1, None, [n1])
    n1.parent = root
    n2.parent = n1
    n3.parent = n2
    n4.parent = n3
    leaf.parent = n4
    all_nodes = [root, n1, n2, n3, n4, leaf]
    wire(all_nodes)
    trigger(root)
    assert capsys.readouterr().out.strip() == "6"


def test_bushy_deep_tree(capsys):
    # root → [A, B]
    # A → [A1, A2, A3]
    # B → [B1, B2]
    # A1 → [A1a, A1b]
    # Total: 1 + 2 + 3 + 2 + 2 = 10 nodes
    a1a = Node(8, None, [])
    a1b = Node(9, None, [])
    a1 = Node(3, None, [a1a, a1b])
    a2 = Node(4, None, [])
    a3 = Node(5, None, [])
    b1 = Node(6, None, [])
    b2 = Node(7, None, [])
    a = Node(2, None, [a1, a2, a3])
    b = Node(10, None, [b1, b2])
    root = Node(1, None, [a, b])

    a.parent = b.parent = root
    a1.parent = a2.parent = a3.parent = a
    b1.parent = b2.parent = b
    a1a.parent = a1b.parent = a1

    all_nodes = [root, a, b, a1, a2, a3, b1, b2, a1a, a1b]
    wire(all_nodes)
    trigger(root)
    assert capsys.readouterr().out.strip() == "10"


def test_retry_idempotency(capsys):
    # root → [L1, L2]: trigger twice (simulates duplicate external message)
    # should print exactly once (parent_seen guard)
    l1 = Node(2, None, [])
    l2 = Node(3, None, [])
    root = Node(1, None, [l1, l2])
    l1.parent = l2.parent = root
    wire([root, l1, l2])
    trigger(root)
    trigger(root)  # duplicate — should be ignored
    out = capsys.readouterr().out.strip().splitlines()
    assert out == ["3"]


def test_child_retry_idempotency(capsys):
    # root → [L1, L2]: manually retry L1's upward message
    # count should still be 3, not 4
    l1 = Node(2, None, [])
    l2 = Node(3, None, [])
    root = Node(1, None, [l1, l2])
    l1.parent = l2.parent = root

    reports = []
    def root_send(to_id, msg):
        pass
    root.send_message = root_send

    wire([root, l1, l2])
    trigger(root)
    # Simulate L1 retrying its upward message after both children already reported
    root.receive_message(l1.id, 1)
    out = capsys.readouterr().out.strip().splitlines()
    assert out == ["3"]  # printed exactly once, retry ignored
