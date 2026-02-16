from collections import Counter
from copy import deepcopy
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    id: int


class GraphCache:
    def __init__(self):
        self.cache: dict[int, Graph] = {}
        self.counter = 0

    def add_graph(self, graph: "Graph") -> int:
        self.cache[self.counter] = deepcopy(graph)
        old_value = self.counter
        self.counter += 1
        return old_value

    def get_graph(self, snapshot_id) -> "Graph":
        return self.cache[snapshot_id]


class Graph:
    def __init__(self, user_ids: list[int]):
        self.user_ids = sorted(user_ids)
        self.adj_matrix = [[0] * len(user_ids) for i in user_ids]
        self.user_id_to_idx = {uid: idx for idx, uid in enumerate(self.user_ids)}
        self.graph_cache = GraphCache()

    def follow(self, a: int, b: int) -> None:
        self.adj_matrix[self.user_id_to_idx[a]][self.user_id_to_idx[b]] = 1

    def unfollow(self, a: int, b: int) -> None:
        self.adj_matrix[self.user_id_to_idx[a]][self.user_id_to_idx[b]] = 0

    def snapshot(self) -> int:
        hash_value = self.graph_cache.add_graph(self)
        return hash_value

    def is_following(self, a: int, b: int, snapshot_id: int) -> bool:
        g: Graph = self.graph_cache.get_graph(snapshot_id)
        return g.adj_matrix[g.user_id_to_idx[a]][g.user_id_to_idx[b]] == 1

    def get_followers(self, b: int, snapshot_id: int) -> list[int]:
        g: Graph = self.graph_cache.get_graph(snapshot_id)
        return [
            g.user_ids[i] for i, row in enumerate(g.adj_matrix) if row[g.user_id_to_idx[b]] == 1
        ]

    def get_followees(self, a: int, snapshot_id: int) -> list[int]:
        g: Graph = self.graph_cache.get_graph(snapshot_id)
        return [
            g.user_ids[idx] for idx, val in enumerate(g.adj_matrix[g.user_id_to_idx[a]]) if val == 1
        ]

    def recommend_new_follow(self, a: int, snapshot_id: int, k: int = 5) -> list[int]:
        already_follow = {a} | set(self.get_followees(a, snapshot_id))
        final_counter: Counter = sum(
            [
                Counter(self.get_followees(followee, snapshot_id))
                for followee in self.get_followees(a, snapshot_id)
            ],
            Counter()
        )
        for uid in already_follow:
            final_counter.pop(uid, None)
        return [idx for idx, _ in final_counter.most_common(k)]

    # def __hash__(self):
    #     return hash(self.adj_matrix)

    # def __eq__(self, other):
    #     return set(self.user_ids) == set(other.user_ids) and [
    #         i for arr in self.adj_matrix for i in arr
    #     ] == [i for arr in other.adj_matrix for i in arr]
