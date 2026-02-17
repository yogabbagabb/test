from collections import deque

class TextEditor:

    def __init__(self):
        self.left = []
        self.right = []
        self._print()
        
    def _print(self):
        # print(f"left: {self.left}, right: {self.right}")
        pass

    def addText(self, text: str) -> None:
        self.left.extend(text)
        self._print()
        

    def deleteText(self, k: int) -> int:
        num_to_delete: int = min(k, len(self.left))
        for _ in range(num_to_delete):
            self.left.pop()
        self._print()
        return num_to_delete

    def cursorLeft(self, k: int) -> str:
        num_to_crossover: int = min(k, len(self.left))
        arr = []
        for _ in range(num_to_crossover):
            arr.append(self.left.pop())
        self.right[:0] = reversed(arr)
        self._print()
        return "".join(self.left[-10:])

    def cursorRight(self, k: int) -> str:
        num_to_crossover: int = min(k, len(self.right))
        arr = []
        for _ in range(num_to_crossover):
            arr.append(self.right.pop(0))
        self.left.extend(arr)
        self._print()
        return "".join(self.left[-10:])
        


# Your TextEditor object will be instantiated and called as such:
# obj = TextEditor()
# obj.addText(text)
# param_2 = obj.deleteText(k)
# param_3 = obj.cursorLeft(k)
# param_4 = obj.cursorRight(k)