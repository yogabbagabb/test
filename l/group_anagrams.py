from collections import Counter, defaultdict

class MyCounter(Counter):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def __hash__(self):
        s = ""
        for k, v in self.values():
            s.append(f"{k}:{v}")
        return hash(s)
    
    def __eq__(self, other):
        for k1, k2 in zip(self.keys(), other.keys(), strict=True):
            if self[k1] != other[k2]:
                return False

        return True


class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        d: dict[Counter, list[str]] = defaultdict(list)
        for s in strs:
            d[MyCounter(s)].append(s)

        return d.values()
        