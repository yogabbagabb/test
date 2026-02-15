"""
Tests for Node counting and idempotency (problems/treenodecount.py).

The implementation uses Message(count) and Node(id, children_ids, parent_id).
sendMessage is wired in tests so that messages are delivered to the target node's receiveMessage.
"""

import io
import sys

import pytest

from problems.treenodecount import Message, Node


def build_tree_and_wire(structure: dict[str, tuple[set[str], str | None]]) -> tuple[Node, dict[str, Node]]:
    """
    Build a tree from a structure spec and wire sendMessage to deliver to nodes.

    structure: id -> (children_ids, parent_id). Root has parent_id None or "".
    Returns (root_node, id_to_node). Root is the node whose id is not any other's child.
    """
    nodes = {nid: Node(nid, children, parent_id or "") for nid, (children, parent_id) in structure.items()}
    # Find root: node whose id is not in any other's children_ids
    all_children = set()
    for children, _ in structure.values():
        all_children |= children
    root_id = next(nid for nid in structure if nid not in all_children)
    id_to_node = nodes

    def make_send(node: Node) -> object:
        def sendMessage(to_node_id: str, message: Message) -> None:
            target = id_to_node.get(to_node_id)
            if target is not None:
                target.receiveMessage(node.id, message)

        return sendMessage

    for n in nodes.values():
        n.sendMessage = make_send(n)

    return nodes[root_id], id_to_node


class TestTreeNodeCount:
    """Tests that the root counts nodes and prints the correct total."""

    def test_single_node_tree_prints_one(self) -> None:
        """Root only (no children) must print 1."""
        root, _ = build_tree_and_wire({"root": (set(), None)})
        out = io.StringIO()
        with _redirect_stdout(out):
            root.receiveMessage(None, Message(None))
        assert out.getvalue().strip() == "1"

    def test_chain_of_three_prints_three(self) -> None:
        """Linear chain root -> c1 -> c2 has 3 nodes."""
        root, id_to_node = build_tree_and_wire({
            "root": ({"c1"}, None),
            "c1": ({"c2"}, "root"),
            "c2": (set(), "c1"),
        })
        assert len(id_to_node) == 3
        out = io.StringIO()
        with _redirect_stdout(out):
            root.receiveMessage(None, Message(None))
        assert out.getvalue().strip() == "3"

    def test_four_node_tree_prints_four(self) -> None:
        """Root with two children, one child has one grandchild: 4 nodes."""
        root, id_to_node = build_tree_and_wire({
            "root": ({"c1", "c2"}, None),
            "c1": ({"gc"}, "root"),
            "c2": (set(), "root"),
            "gc": (set(), "c1"),
        })
        assert len(id_to_node) == 4
        out = io.StringIO()
        with _redirect_stdout(out):
            root.receiveMessage(None, Message(None))
        assert out.getvalue().strip() == "4"

    def test_larger_tree_count(self) -> None:
        """Tree with 7 nodes: root, 3 children, 3 grandchildren under one child."""
        root, id_to_node = build_tree_and_wire({
            "root": ({"a", "b", "c"}, None),
            "a": ({"a1", "a2", "a3"}, "root"),
            "b": (set(), "root"),
            "c": (set(), "root"),
            "a1": (set(), "a"),
            "a2": (set(), "a"),
            "a3": (set(), "a"),
        })
        assert len(id_to_node) == 7
        out = io.StringIO()
        with _redirect_stdout(out):
            root.receiveMessage(None, Message(None))
        assert out.getvalue().strip() == "7"


class TestIdempotency:
    """Same Message instance delivered twice must not be processed twice."""

    def test_duplicate_request_same_message_instance_no_extra_sends(self) -> None:
        """Second receiveMessage with same Message instance should not trigger new sendMessage calls."""
        root, id_to_node = build_tree_and_wire({
            "root": ({"c1", "c2"}, None),
            "c1": (set(), "root"),
            "c2": (set(), "root"),
        })
        send_count = 0

        def counting_send(node: Node) -> object:
            nonlocal send_count
            def sendMessage(to_node_id: str, message: Message) -> None:
                nonlocal send_count
                send_count += 1
                target = id_to_node.get(to_node_id)
                if target is not None:
                    target.receiveMessage(node.id, message)
            return sendMessage

        for n in id_to_node.values():
            n.sendMessage = counting_send(n)

        request = Message(None)
        out = io.StringIO()
        with _redirect_stdout(out):
            root.receiveMessage(None, request)
        first_sends = send_count

        with _redirect_stdout(out):
            root.receiveMessage(None, request)  # same instance = retry
        second_sends = send_count - first_sends

        assert second_sends == 0, (
            f"Idempotency: second delivery of same message should not trigger sends, got {second_sends}"
        )
        # First run should have printed once
        lines = [l.strip() for l in out.getvalue().strip().splitlines()]
        assert lines == ["3"], f"Expected one line '3', got {lines!r}"

    def test_duplicate_request_only_prints_once(self) -> None:
        """Same request message twice: count should be printed only once (no double print)."""
        root, _ = build_tree_and_wire({"root": (set(), None)})
        request = Message(None)
        out = io.StringIO()
        with _redirect_stdout(out):
            root.receiveMessage(None, request)
            root.receiveMessage(None, request)
        lines = [l.strip() for l in out.getvalue().strip().splitlines()]
        assert lines == ["1"], f"Should print 1 once, got {lines!r}"


class TestMessage:
    """Message equality and hash for cache deduplication."""

    def test_same_instance_equal_to_self(self) -> None:
        """Message is equal to itself (for cache lookup)."""
        m = Message(5)
        assert m == m
        assert hash(m) == hash(m)

    def test_equal_same_id_and_count(self) -> None:
        """Two messages with same id and count are equal (same instance, received twice)."""
        m = Message(5)
        assert m == m

    def test_different_instances_different_ids_not_equal(self) -> None:
        """Two Message(5) instances have different ids, so not equal."""
        m1 = Message(5)
        m2 = Message(5)
        assert m1 != m2
        assert m1 not in {m2}


class _redirect_stdout:
    """Context manager to capture stdout."""

    def __init__(self, stream: io.StringIO) -> None:
        self._stream = stream
        self._old: io.TextIO | None = None

    def __enter__(self) -> io.StringIO:
        self._old = sys.stdout
        sys.stdout = self._stream
        return self._stream

    def __exit__(self, *args: object) -> None:
        if self._old is not None:
            sys.stdout = self._old
