class Node:
    def __init__(self, node_type):
        self.node_type = node_type

    def __repr__(self):
        return self.to_str()

    def __eq__(self, other):
        return self.node_type == other.node_type

    def to_str(self):
        if isinstance(self.node_type, str):
            return self.node_type
        else:
            return "[" + ", ".join(n.to_str() for n in self.node_type) + "]"

    def resolve(self, mappings):
        if is_singleton_node(self):
            if is_generic(self.node_type):
                return mappings[self.node_type]
            else:
                return Node(self.node_type)
        else:
            return Node([n.resolve(mappings) for n in self.node_type])


class Function:
    def __init__(self, parameters, output_type):
        self.parameters = parameters
        self.output_type = output_type

    def to_str(self):
        return (
            "("
            + ",".join(p.to_str() for p in self.parameters)
            + f") -> {self.output_type.to_str()}"
        )


def is_generic(node_type):
    return len(node_type) == 2 and node_type[0].isupper() and node_type[1].isnumeric()


def is_generic_node(node: Node) -> bool:
    return isinstance(node.node_type, str) and is_generic(node.node_type)


def is_concrete_node(node: Node) -> bool:
    return isinstance(node.node_type, str) and not is_generic(node.node_type)


def is_singleton_node(node: Node) -> bool:
    return is_generic_node(node) or is_concrete_node(node)


def is_tuple_node(node: Node) -> bool:
    return not is_singleton_node(node)

def resolve_node(function_param_node: Node, param_node: Node, mappings: dict[str, Node]) -> None:
    if is_tuple_node(function_param_node) and is_singleton_node(param_node):
        raise ValueError("Cannot assign singleton to tuple")
    if is_singleton_node(function_param_node):
        if function_param_node.node_type not in mappings:
            mappings[function_param_node.node_type] = param_node
        elif mappings[function_param_node.node_type] != param_node:
            raise ValueError(
                f"{function_param_node} cannot be all of [{param_node}, {dict[function_param_node]}]"
            )
    else:
        for fpn, pn in zip(function_param_node.node_type, param_node.node_type, strict=True):
            resolve_node(fpn, pn, mappings)


def get_return_type(parameters: list[Node], function: Function) -> Node:
    mappings = {}
    for fpn, pn in zip(function.parameters, parameters, strict=True):
        resolve_node(fpn, pn, mappings)
    return function.output_type.resolve(mappings)
