# Definition for a binary tree node.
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


from json import dumps, loads


class Codec:
    @classmethod
    def _get_traversals(cls, root: TreeNode) -> tuple[list[int], list[int]]:
        preorder = []
        inorder = []

        def traverse(node):
            if not node:
                return

            preorder.append(node.val)

            traverse(node.left)

            inorder.append(node.val)

            traverse(node.right)

        traverse(root)
        return preorder, inorder

    @classmethod
    def _build_tree(cls, preorder: list[int], inorder: list[int]) -> TreeNode:

        if not preorder or not inorder:
            return None

        root = TreeNode(preorder[0])

        mid_idx = inorder.index(root.val)

        root.left = cls._build_tree(preorder[1 : mid_idx + 1], inorder[:mid_idx])
        root.right = cls._build_tree(preorder[mid_idx + 1 :], inorder[mid_idx + 1 :])

        return root

    def serialize(self, root: TreeNode) -> str:
        """Encodes a tree to a single string.

        :type root: TreeNode
        :rtype: str
        """
        preorder, inorder = Codec._get_traversals(root)
        return dumps(
            {
                "preorder": preorder,
                "inorder": inorder,
            }
        )

    def deserialize(self, data: str) -> TreeNode:
        """Decodes your encoded data to tree.

        :type data: str
        :rtype: TreeNode
        """
        json_dict = loads(data)
        return Codec._build_tree(json_dict["preorder"], json_dict["inorder"])


# Your Codec object will be instantiated and called as such:
# ser = Codec()
# deser = Codec()
# ans = deser.deserialize(ser.serialize(root))
