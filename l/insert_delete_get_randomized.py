from random import randint
from math import floor

class RandomizedSet:

    def __init__(self):
        self.s = set()
        self.dict: dict[int, int] = {} # Dict from element to index in list
        self.list = []
        

    def insert(self, val: int) -> bool:
        if val in self.s:
            return False
        self.s.add(val)
        self.list.append(val)
        self.dict[val] = len(self.list) - 1
        return True
        

    def remove(self, val: int) -> bool:
        if val in self.s:
            self.s.remove(val)
            idx_to_remove = self.dict[val]
            self.list[idx_to_remove], self.list[-1] = self.list[-1], self.list[idx_to_remove]
            value_to_update_idx = self.list[idx_to_remove]
            self.dict[value_to_update_idx] = idx_to_remove
            self.list.pop(-1)
            del self.dict[val]
            return True
        else:
            return False
        

    def getRandom(self) -> int:
        return self.list[random.randint(0, len(self.list) - 1)]
        


# Your RandomizedSet object will be instantiated and called as such:
# obj = RandomizedSet()
# param_1 = obj.insert(val)
# param_2 = obj.remove(val)
# param_3 = obj.getRandom()