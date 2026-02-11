class Node:
    def __init__(self, node_type):
        # If node_type is a string: It is a primitive or generic.
        # If node_type is a list: It is a tuple containing other Node objects.
        self.node_type = node_type

    def to_str(self):
        # Primitives/Generics: Return the string name (e.g., "int").

        # Tuples: Return bracketed, comma-separated types (e.g., "[int,T1]").
        if isinstance(self.node_type, str):
            return self.node_type
        else:
            return "[" + ", ".join(n.to_str() for n in self.node_type) + "]"

    def resolve(self, master_dict: dict):
        if isinstance(self.node_type, str):
            if is_generic(self.node_type):
                return master_dict[self.node_type]
            else:
                return Node(self.node_type)
        else:
            return Node([n.resolve(master_dict) for n in self.node_type])

class Function:
    def __init__(self, parameters, output_type):
        # Represents a function signature.
        # parameters: A List[Node] objects.
        self.parameters = parameters
        self.output_type = output_type

        # output_type: A single Node object.

    def to_str(self):
        return (
            "("
            + ",".join(p.to_str() for p in self.parameters)
            + f") -> {self.output_type.to_str()}"
        )

        # Format: (param1,param2,...) -> returnType.

        # Example: (int,T1) -> [T1,str]


def is_generic(node_type):
    return len(node_type) == 2 and node_type[0].isupper() and node_type[1].isnumeric()


def get_discrepancies(dict_list):
    if not dict_list:
        return {}

    # 1. Find keys present in ALL dictionaries
    common_keys = set(dict_list[0].keys())
    for d in dict_list[1:]:
        common_keys &= set(d.keys())

    discrepancies = {}

    # 2. Check each common key for variety
    for key in common_keys:
        # Collect values for this key from every dictionary
        all_values = [d[key] for d in dict_list]
        # Check if there is more than one unique value
        # (Note: this assumes values are hashable, like strings/ints)
        unique_vals = list({v.to_str() if hasattr(v, 'to_str') else v for v in all_values})
        if len(unique_vals) > 1:
            discrepancies[key] = unique_vals

    return discrepancies


def union_dicts(dict_list):
    union_result = {}
    for d in dict_list:
        union_result |= d  # Merge operator
    return union_result



def resolve_node(ambiguous_node: Node, exact_node: Node) -> dict:
    """
    This function determines the exact type of the parameters in ambiguous_node
    """
    if isinstance(ambiguous_node.node_type, str):
        if is_generic(ambiguous_node.node_type):
            return {ambiguous_node.node_type: exact_node}
        else:
            if ambiguous_node.to_str() != exact_node.to_str():
                raise ValueError("Ambiguous node does not match")
            return {ambiguous_node.to_str(): exact_node.to_str()}
    else:
        resolved_dicts = [
            resolve_node(an, en)
            for (an, en) in zip(ambiguous_node.node_type, exact_node.node_type, strict=True)
        ]

        discrepancies = get_discrepancies(resolved_dicts)
        if not discrepancies:
            return union_dicts(resolved_dicts)
        else:
            raise ValueError(
                "; ".join(
                    f"{key} cannot be all of {values}" for key, values in discrepancies.items()
                )
            )


def get_return_type(parameters: list[Node], function: Function) -> Node:
    """
    Example 1: Basic Substitution

    Function: [T1, T2, int, T1] -> [T1, T2]
    Arguments: [int, str, int, int]
    Logic: T1 maps to int, T2 maps to str.
    Result: [int, str]

    Example 2: Nested Tuples & Complex Generics
    Function: [[T1, float], T2, T3] -> [T3, T1]
    Arguments: [[str, float], [int, str], int]
    Logic: * T1 is extracted from the first tuple as str.
        T2 maps to the tuple [int, str].
        T3 maps to int.

    Result: [int, str]

    Example 3: Conflict Error
    Function: [T1, T1] -> T1
    Arguments: [int, str]
    Error: T1 cannot be both int and str.
    """
    param_dicts = [
        resolve_node(function_param, param)
        for param, function_param in zip(parameters, function.parameters, strict=True)
    ]
    discrepancies = get_discrepancies(param_dicts)
    if not discrepancies:
        master_dict = union_dicts(param_dicts)
        return function.output_type.resolve(master_dict)
    else:
        raise ValueError(
            "; ".join(
                f"{key} cannot be all of {values}" for key, values in discrepancies.items()
            )
        )
