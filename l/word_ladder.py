from collections import deque
from copy import deepcopy
from dataclasses import astuple, dataclass


@dataclass
class Entry:
    word: str
    idx: int
    distance: int


class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: list[str]) -> int:
        wordList = deepcopy(wordList)
        if beginWord not in wordList:
            wordList.append(beginWord)
            length = len(wordList)
            idx_of_begin_word = length - 1
        else:
            idx_of_begin_word = wordList.index(beginWord)
            length = len(wordList)

        def words_differ_by_1(word_1: str, word_2: str) -> bool:
            return (
                len(word_1) == len(word_2) and
                sum([c1 != c2 for c1, c2 in zip(word_1, word_2, strict=True)]) ==  1
            )

        adj_matrix = [
            [
                1 if words_differ_by_1(wordList[i], wordList[j]) and i != j else 0
                for i in range(length)
            ]
            for j in range(length)
        ]

        visited_words = set()

        q = deque([Entry(beginWord, idx_of_begin_word, 1)])
        visited_words.add(beginWord)
        while q:
            word, index, distance = astuple(q.popleft())
            if word == endWord:
                return distance
            for wi, edge in enumerate(adj_matrix[index]):
                if edge == 1 and wordList[wi] not in visited_words:
                    q.append(Entry(wordList[wi], wi, distance + 1))
                    visited_words.add(wordList[wi])

        return 0


print(
    Solution().ladderLength(
        "leet", "code", ["lest", "leet", "lose", "code", "lode", "robe", "lost"]
    )
)
