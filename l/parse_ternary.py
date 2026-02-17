from collections import deque


class Solution:
    def parseTernary(self, expression: str) -> str:
        stack = deque([])
        for i, s in enumerate(reversed(expression)):
            if (s == "T" or s == "F") and (stack and stack[0] == "?"):
                stack.popleft()
                left = ""
                while stack and stack[0] != ":":
                    left += stack.popleft()
                if stack and stack[0] == ":":
                    stack.popleft()
                right = ""
                while stack and stack[0] != ":":
                    right += stack.popleft()

                if s == "T":
                    stack.appendleft(left)
                else:
                    stack.appendleft(right)
            else:
                stack.appendleft(s)
        return stack[0]
