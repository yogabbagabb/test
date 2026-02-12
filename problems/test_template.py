"""
Tests for the Toy Language type system: Node, Function, get_return_type.
Run from repo root: pytest problems/test_template.py -v -o addopts=

These tests follow the spec; template.py may need fixes (e.g. Node.to_str
should treat any string as a leaf via isinstance(node_type, str), not only "str").
"""

import pytest

from problems.template import Function, Node, get_return_type

# --- Part 1: Node.to_str -----------------------------------------------------


# class TestNodeToStr:
#     """Node.to_str: primitives/generics return the string; tuples return [t1,t2,...]."""

#     def test_primitive_int(self):
#         assert Node("int").to_str() == "int"

#     def test_primitive_str(self):
#         assert Node("str").to_str() == "str"

#     def test_primitive_float_bool(self):
#         assert Node("float").to_str() == "float"
#         assert Node("bool").to_str() == "bool"

#     def test_generic_t1_t2(self):
#         assert Node("T1").to_str() == "T1"
#         assert Node("T2").to_str() == "T2"

#     def test_tuple_flat(self):
#         n = Node([Node("int"), Node("T1")])
#         assert n.to_str() == "[int, T1]"

#     def test_tuple_nested(self):
#         inner = Node([Node("T1"), Node("str")])
#         outer = Node([Node("int"), inner])
#         assert outer.to_str() == "[int, [T1, str]]"


# # --- Part 1: Function.to_str --------------------------------------------------


# class TestFunctionToStr:
#     """Function.to_str: (param1,param2,...) -> returnType."""

#     def test_two_params_and_tuple_return(self):
#         f = Function(
#             [Node("int"), Node("T1")],
#             Node([Node("T1"), Node("str")]),
#         )
#         assert f.to_str() == "(int,T1) -> [T1, str]"

#     def test_single_param_primitive_return(self):
#         f = Function([Node("T1")], Node("T1"))
#         assert f.to_str() == "(T1) -> T1"


# --- Helper and its tests ------------------------------------------------------


def _node_from_spec(spec):
    """Build Node from spec: 'int', 'T1', or '[int, T1]' / '[[T1, float], T2]' etc."""
    s = spec.strip()
    if s.startswith("["):
        # tuple: parse top-level comma-separated parts (no nested bracket parsing)
        parts = []
        depth = 0
        start = 1
        for i, c in enumerate(s):
            if c == "[":
                depth += 1
            elif c == "]":
                depth -= 1
            elif c == "," and depth == 1:
                parts.append(s[start:i].strip())
                start = i + 1
        # last segment: from start to just before final ']'
        parts.append(s[start:-1].strip())
        return Node([_node_from_spec(p) for p in parts])
    return Node(s)


# class TestNodeFromSpec:
#     """Verify _node_from_spec builds the right Node structure (does not rely on Node.to_str())."""

#     def test_primitive_int(self):
#         n = _node_from_spec("int")
#         assert n.node_type == "int"

#     def test_primitive_str(self):
#         n = _node_from_spec("str")
#         assert n.node_type == "str"

#     def test_generic_t1_t2(self):
#         assert _node_from_spec("T1").node_type == "T1"
#         assert _node_from_spec("T2").node_type == "T2"

#     def test_strips_whitespace(self):
#         assert _node_from_spec("  int  ").node_type == "int"

#     def test_flat_tuple_two_elements(self):
#         n = _node_from_spec("[int, T1]")
#         assert isinstance(n.node_type, list)
#         assert len(n.node_type) == 2
#         assert n.node_type[0].node_type == "int"
#         assert n.node_type[1].node_type == "T1"

#     def test_flat_tuple_three_elements(self):
#         n = _node_from_spec("[T1, T2, int]")
#         assert len(n.node_type) == 3
#         assert n.node_type[0].node_type == "T1"
#         assert n.node_type[1].node_type == "T2"
#         assert n.node_type[2].node_type == "int"

#     def test_nested_tuple(self):
#         n = _node_from_spec("[[T1, float], T2]")
#         assert len(n.node_type) == 2
#         # First element is tuple [T1, float]
#         inner = n.node_type[0]
#         assert isinstance(inner.node_type, list)
#         assert inner.node_type[0].node_type == "T1"
#         assert inner.node_type[1].node_type == "float"
#         # Second element is T2
#         assert n.node_type[1].node_type == "T2"

#     def test_specs_from_examples(self):
#         """Exact specs used in get_return_type Example 1 and 2."""
#         # Example 1: [T1, T2], [int, str], etc.
#         t1_t2 = _node_from_spec("[T1, T2]")
#         assert len(t1_t2.node_type) == 2
#         assert t1_t2.node_type[0].node_type == "T1"
#         assert t1_t2.node_type[1].node_type == "T2"
#         # Example 2: [T1, float], [T3, T1]
#         t1_float = _node_from_spec("[T1, float]")
#         assert t1_float.node_type[0].node_type == "T1"
#         assert t1_float.node_type[1].node_type == "float"
#         t3_t1 = _node_from_spec("[T3, T1]")
#         assert t3_t1.node_type[0].node_type == "T3"
#         assert t3_t1.node_type[1].node_type == "T1"


# --- Part 2: get_return_type --------------------------------------------------


class TestGetReturnType:
    """get_return_type: substitute generics from arguments; return concrete return type as Node."""

    def test_example_1_basic_substitution(self):
        # Function: [T1, T2, int, T1] -> [T1, T2]
        # Arguments: [int, str, int, int]
        # Result: [int, str]
        func = Function(
            [
                _node_from_spec("T1"),
                _node_from_spec("T2"),
                _node_from_spec("int"),
                _node_from_spec("T1"),
            ],
            _node_from_spec("[T1, T2]"),
        )
        params = [
            _node_from_spec("int"),
            _node_from_spec("str"),
            _node_from_spec("int"),
            _node_from_spec("int"),
        ]
        result = get_return_type(params, func)
        assert result.to_str() == "[int, str]"

    def test_example_2_nested_tuples_complex_generics(self):
        # Function: [[T1, float], T2, T3] -> [T3, T1]
        # Arguments: [[str, float], [int, str], int]
        # Result: [int, str]
        func = Function(
            [
                _node_from_spec("[T1, float]"),
                _node_from_spec("T2"),
                _node_from_spec("T3"),
            ],
            _node_from_spec("[T3, T1]"),
        )
        params = [
            _node_from_spec("[str, float]"),
            _node_from_spec("[int, str]"),
            _node_from_spec("int"),
        ]
        result = get_return_type(params, func)
        assert result.to_str() == "[int, str]"

    def test_example_3_generic_conflict_raises(self):
        # Function: [T1, T1] -> T1
        # Arguments: [int, str]
        # Error: T1 cannot be both int and str.
        func = Function(
            [_node_from_spec("T1"), _node_from_spec("T1")],
            _node_from_spec("T1"),
        )
        params = [_node_from_spec("int"), _node_from_spec("str")]
        with pytest.raises(ValueError, match="T1 cannot be all of"):
            get_return_type(params, func)

    def test_argument_count_mismatch_raises(self):
        func = Function([Node("T1"), Node("T2")], Node("T1"))
        too_few = [Node("int")]
        too_many = [Node("int"), Node("str"), Node("bool")]
        with pytest.raises(ValueError):
            get_return_type(too_few, func)
        with pytest.raises(ValueError):
            get_return_type(too_many, func)

    def test_no_generics_primitive_return(self):
        func = Function([Node("int"), Node("str")], Node("bool"))
        params = [Node("int"), Node("str")]
        result = get_return_type(params, func)
        assert result.to_str() == "bool"

    def test_single_generic_identity(self):
        func = Function([Node("T1")], Node("T1"))
        params = [Node("float")]
        result = get_return_type(params, func)
        assert result.to_str() == "float"
