"""

# In order
Left This Right
# Pre Order
This Left Right
# Post Order
Left Right This

Preorder: 1 2 3 4 5
InOrder: 2 1 4 3 5

"""


class TreeNode:
    def __init__(self, x):
        self.val = x
        self.left = None
        self.right = None


from collections.abc import Iterator


class Codec:
    def serialize(self, root: TreeNode) -> str:
        """Encodes a tree to a single string.

        :type root: TreeNode
        :rtype: str
        """

        def preorder(node: TreeNode | None, arr: list[str]) -> None:
            if not node:
                arr.append(None)
            else:
                arr.append(node.val)
                preorder(node.left, arr)
                preorder(node.right, arr)

        arr = []
        preorder(root, arr)
        return ",".join(map(str, arr))

    def deserialize(self, data: str) -> TreeNode | None:
        """Decodes your encoded data to tree.

        :type data: str
        :rtype: TreeNode
        """
        arr = data.split(",")

        def construct_node(arr: Iterator[str]) -> TreeNode | None:
            val = next(arr)
            if val is None or val == "None":
                return None
            n = TreeNode(int(val))
            n.left = construct_node(arr)
            n.right = construct_node(arr)
            return n

        return construct_node(iter(arr))


# Your Codec object will be instantiated and called as such:
# ser = Codec()
# deser = Codec()
# ans = deser.deserialize(ser.serialize(root))
