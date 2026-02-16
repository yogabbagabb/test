from collections import deque
from dataclasses import astuple, dataclass
from string import ascii_lowercase


@dataclass
class Entry:
    word: str
    distance: int


class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: list[str]) -> int:
        wordList = set(wordList)
        if beginWord not in wordList:
            wordList.add(beginWord)

        q = deque([Entry(beginWord, 1)])
        wordList.remove(beginWord)
        while q:
            word, distance = astuple(q.popleft())
            if word == endWord:
                return distance

            for idx, _ in enumerate(word):
                for c in ascii_lowercase:
                    candidate = word[:idx] + c + word[idx + 1:]
                    if candidate in wordList:
                        q.append(Entry(candidate, distance + 1))
                        wordList.remove(candidate)
        return 0


print(
    Solution().ladderLength(
        "leet", "code", ["lest", "leet", "lose", "code", "lode", "robe", "lost"]
    )
)
