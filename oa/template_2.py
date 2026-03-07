class Node:
    def is_generic(self):
        return (
            self.is_singleton()
            and len(self.node_type) >= 2
            and self.node_type[0].isupper()
            and self.node_type[1:].isnumeric()
        )

    def is_concrete(self):
        return self.is_singleton() and not self.is_generic()

    def is_singleton(self):
        return isinstance(self.node_type, str)

    def is_tuple(self):
        return isinstance(self.node_type, list)

    def __init__(self, node_type):
        self.node_type = node_type

    def to_str(self):
        if self.is_singleton():
            return self.node_type
        else:
            return f"[{','.join(n.to_str() for n in self.node_type)}]"

    def __eq__(self, other):
        return self.to_str() == other.to_str()

    def __hash__(self):
        return hash(self.to_str())


class Function:
    def __init__(self, parameters: list[Node], output_type: Node):
        self.parameters = parameters
        self.output_type = output_type

    def to_str(self):

        first_arg = f"({','.join(n.to_str() for n in self.parameters)})"
        second_arg = f"{self.output_type.to_str()}"
        return f"{first_arg} -> {second_arg}"
        # Format: (param1,param2,...) -> returnType.

        # Example: (int,T1) -> [T1,str]

    def get_return_type(parameters: list[Node], function: Function) -> Node:
        assert len(parameters) == len(function.parameters)

        pmap: dict[Node, Node] = {}

        def helper(d, fp: Node, p: Node) -> None:
            if fp.is_singleton():
                if fp.is_concrete():
                    assert p.is_concrete()
                    assert fp.to_str() == p.to_str()
                else:
                    if fp in d:
                        assert d[fp] == p
                    else:
                        d[fp] = p
            else:
                assert isinstance(fp.node_type, list) and isinstance(p.node_type, list)
                for p1, p2 in zip(fp.node_type, p.node_type, strict=True):
                    helper(d, p1, p2)

        for fp, p in zip(function.parameters, parameters, strict=True):
            helper(pmap, fp, p)
        output_type = function.output_type

        def resolve(d, n: Node) -> Node:
            if n.is_singleton():
                if n.is_concrete():
                    return n
                else:
                    assert n in d
                    return d[n]
            else:
                return Node([resolve(d, inner_n) for inner_n in n.node_type])

        return resolve(pmap, output_type)


if __name__ == "__main__":
    n = Node([Node("int"), Node("str")])
    print(n.node_type)
    print(type(n.node_type))
    print(n.to_str())
