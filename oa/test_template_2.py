import pytest
from oa.template_2 import Node, Function


# --- Node.to_str tests ---

class TestNodeToStr:

    def test_primitive_int(self):
        node = Node("int")
        assert node.to_str() == "int"

    def test_primitive_str(self):
        node = Node("str")
        assert node.to_str() == "str"

    def test_generic(self):
        node = Node("T1")
        assert node.to_str() == "T1"

    def test_generic_T2(self):
        node = Node("T2")
        assert node.to_str() == "T2"

    def test_tuple_two_primitives(self):
        node = Node([Node("int"), Node("str")])
        assert node.to_str() == "[int,str]"

    def test_tuple_primitive_and_generic(self):
        node = Node([Node("T1"), Node("str")])
        assert node.to_str() == "[T1,str]"

    def test_tuple_single_element(self):
        node = Node([Node("int")])
        assert node.to_str() == "[int]"

    def test_nested_tuple(self):
        inner = Node([Node("T1"), Node("str")])
        outer = Node([Node("int"), inner])
        assert outer.to_str() == "[int,[T1,str]]"

    def test_deeply_nested_tuple(self):
        innermost = Node([Node("bool"), Node("float")])
        inner = Node([Node("T1"), innermost])
        outer = Node([Node("int"), inner])
        assert outer.to_str() == "[int,[T1,[bool,float]]]"

    def test_is_singleton_true(self):
        assert Node("int").is_singleton() is True

    def test_is_singleton_false(self):
        assert Node([Node("int")]).is_singleton() is False

    def test_is_tuple_true(self):
        assert Node([Node("int")]).is_tuple() is True

    def test_is_tuple_false(self):
        assert Node("int").is_tuple() is False


# --- Function.to_str tests ---

class TestFunctionToStr:

    def test_single_param_primitive_return_primitive(self):
        f = Function([Node("int")], Node("str"))
        assert f.to_str() == "(int) -> str"

    def test_two_params_primitive_return(self):
        f = Function([Node("int"), Node("T1")], Node("T1"))
        assert f.to_str() == "(int,T1) -> T1"

    def test_example_from_spec(self):
        # (int,T1) -> [T1,str]
        output = Node([Node("T1"), Node("str")])
        f = Function([Node("int"), Node("T1")], output)
        assert f.to_str() == "(int,T1) -> [T1,str]"

    def test_no_params(self):
        f = Function([], Node("int"))
        assert f.to_str() == "() -> int"

    def test_tuple_as_param(self):
        param = Node([Node("int"), Node("str")])
        f = Function([param], Node("bool"))
        assert f.to_str() == "([int,str]) -> bool"

    def test_nested_tuple_return(self):
        inner = Node([Node("T1"), Node("str")])
        output = Node([Node("int"), inner])
        f = Function([Node("T1")], output)
        assert f.to_str() == "(T1) -> [int,[T1,str]]"

    def test_multiple_generic_params(self):
        f = Function([Node("T1"), Node("T2"), Node("T3")], Node("T1"))
        assert f.to_str() == "(T1,T2,T3) -> T1"


# --- get_return_type tests ---

class TestGetReturnType:

    # --- Happy path ---

    def test_basic_substitution_spec_example1(self):
        # Function: [T1, T2, int, T1] -> [T1, T2]
        # Args:     [int, str, int, int]
        # Result:   [int, str]
        func = Function(
            [Node("T1"), Node("T2"), Node("int"), Node("T1")],
            Node([Node("T1"), Node("T2")])
        )
        args = [Node("int"), Node("str"), Node("int"), Node("int")]
        result = Function.get_return_type(args, func)
        assert result.to_str() == "[int,str]"

    def test_nested_tuple_params_spec_example2(self):
        # Function: [[T1, float], T2, T3] -> [T3, T1]
        # Args:     [[str, float], [int, str], int]
        # Result:   [int, str]
        func = Function(
            [Node([Node("T1"), Node("float")]), Node("T2"), Node("T3")],
            Node([Node("T3"), Node("T1")])
        )
        args = [
            Node([Node("str"), Node("float")]),
            Node([Node("int"), Node("str")]),
            Node("int"),
        ]
        result = Function.get_return_type(args, func)
        assert result.to_str() == "[int,str]"

    def test_generic_resolves_to_primitive(self):
        # Function: [T1] -> T1
        # Args:     [int]
        # Result:   int
        func = Function([Node("T1")], Node("T1"))
        result = Function.get_return_type([Node("int")], func)
        assert result.to_str() == "int"

    def test_generic_resolves_to_tuple(self):
        # Function: [T1] -> T1
        # Args:     [[int, str]]
        # Result:   [int, str]
        func = Function([Node("T1")], Node("T1"))
        result = Function.get_return_type([Node([Node("int"), Node("str")])], func)
        assert result.to_str() == "[int,str]"

    def test_concrete_only_params_returns_concrete(self):
        # Function: [int, str] -> bool
        # Args:     [int, str]
        # Result:   bool
        func = Function([Node("int"), Node("str")], Node("bool"))
        result = Function.get_return_type([Node("int"), Node("str")], func)
        assert result.to_str() == "bool"

    def test_same_generic_used_consistently(self):
        # Function: [T1, T1] -> T1
        # Args:     [int, int]
        # Result:   int
        func = Function([Node("T1"), Node("T1")], Node("T1"))
        result = Function.get_return_type([Node("int"), Node("int")], func)
        assert result.to_str() == "int"

    def test_multiple_generics_in_nested_return(self):
        # Function: [T1, T2] -> [T1, [T2, T1]]
        # Args:     [str, bool]
        # Result:   [str, [bool, str]]
        func = Function(
            [Node("T1"), Node("T2")],
            Node([Node("T1"), Node([Node("T2"), Node("T1")])])
        )
        result = Function.get_return_type([Node("str"), Node("bool")], func)
        assert result.to_str() == "[str,[bool,str]]"

    def test_generic_maps_to_tuple_in_return(self):
        # Function: [T1, T2] -> [T1, T2]
        # Args:     [int, [float, str]]
        # Result:   [int, [float, str]]
        func = Function(
            [Node("T1"), Node("T2")],
            Node([Node("T1"), Node("T2")])
        )
        args = [Node("int"), Node([Node("float"), Node("str")])]
        result = Function.get_return_type(args, func)
        assert result.to_str() == "[int,[float,str]]"

    # --- Error cases ---

    def test_conflict_error_spec_example3(self):
        # Function: [T1, T1] -> T1
        # Args:     [int, str]   — T1 bound to both int and str
        func = Function([Node("T1"), Node("T1")], Node("T1"))
        with pytest.raises((AssertionError, Exception)):
            Function.get_return_type([Node("int"), Node("str")], func)

    def test_argument_count_too_few(self):
        func = Function([Node("T1"), Node("T2")], Node("T1"))
        with pytest.raises((AssertionError, Exception)):
            Function.get_return_type([Node("int")], func)

    def test_argument_count_too_many(self):
        func = Function([Node("T1")], Node("T1"))
        with pytest.raises((AssertionError, Exception)):
            Function.get_return_type([Node("int"), Node("str")], func)

    def test_concrete_type_mismatch(self):
        # Function expects int but str is given
        func = Function([Node("int")], Node("int"))
        with pytest.raises((AssertionError, Exception)):
            Function.get_return_type([Node("str")], func)

    def test_concrete_type_mismatch_in_tuple(self):
        # Function: [[int, T1]] -> T1
        # Args:     [[str, bool]]   — concrete int vs provided str
        func = Function(
            [Node([Node("int"), Node("T1")])],
            Node("T1")
        )
        with pytest.raises((AssertionError, Exception)):
            Function.get_return_type([Node([Node("str"), Node("bool")])], func)

    def test_tuple_arity_mismatch(self):
        # Function expects [T1, T2] (2-tuple) but [int, str, bool] (3-tuple) given
        func = Function(
            [Node([Node("T1"), Node("T2")])],
            Node("T1")
        )
        with pytest.raises((AssertionError, Exception, ValueError)):
            Function.get_return_type([Node([Node("int"), Node("str"), Node("bool")])], func)
