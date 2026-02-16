import logging


logging.basicConfig(level=logging.DEBUG, format="%(funcName)s, %(message)s", force=True)


class Node:
    def __init__(self, node_type: str | list):
        self.node_type = node_type

    def __eq__(self, other):
        return self.to_str() == other.to_str()

    def __hash__(self):
        return hash(self.to_str())

    def is_singleton(self):
        if isinstance(self.node_type, str):
            return True

    def is_tuple(self):
        return not self.is_singleton()

    def is_generic(self):
        return (
            self.is_singleton() and self.node_type[0].isupper() and self.node_type[1:].isnumeric()
        )

    def is_concrete(self):
        return self.is_singleton() and not self.is_generic()

    def to_str(self):
        if self.is_singleton():
            return self.node_type

        else:
            return "[" + ", ".join(n.to_str() for n in self.node_type) + "]"


class Function:

    def __init__(self, parameters: list[Node], output_type: Node):
        self.parameters = parameters
        self.output_type = output_type

    def to_str(self):
        return (
            "("
            + ", ".join([p.to_str() for p in self.parameters])
            + ")"
            + f" -> {self.output_type.to_str()}"
        )


def assign_mapping(mappings: dict[Node, Node], fp: Node, p: Node) -> None:
    if fp.is_concrete() or fp.is_generic():
        if fp not in mappings:
            mappings[fp] = p
        else:
            if mappings[fp] != p:
                raise ValueError(
                    f"{fp.to_str()} cannot be all of {mappings[fp].to_str()} and {p.to_str()}"
                )
    else:
        for inner_node_fp, inner_node_p in zip(fp.node_type, p.node_type, strict=True):
            assign_mapping(mappings, inner_node_fp, inner_node_p)


def compute_mapping(mappings: dict[Node, Node], output_type: Node) -> Node:
    if output_type.is_singleton():
        if output_type.is_concrete():
            return output_type
        else:
            return mappings[output_type]
    else:
        return Node([compute_mapping(mappings, n) for n in output_type.node_type])


def get_return_type(params: list[Node], function: Function) -> Node:
    mappings : dict[Node, Node] = {}
    function_params: list[Node] = function.parameters
    for fp, p in zip(function_params, params, strict=True):
        assign_mapping(mappings, fp, p)

    return compute_mapping(mappings, function.output_type)
