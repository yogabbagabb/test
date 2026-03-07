from collections import Counter, defaultdict
from copy import deepcopy

snapshots = {}


class Graph:
    def __init__(self):
        self.followees_list = defaultdict(set)
        self.followers_list = defaultdict(set)

    def follow(self, a: int, b: int) -> None:
        if b not in self.followees_list[a]:
            self.followees_list[a].add(b)

        if a not in self.followers_list[b]:
            self.followers_list[b].add(a)

    def unfollow(self, a: int, b: int) -> None:
        if b in self.followees_list[a]:
            self.followees_list[a].remove(b)

        if a in self.followers_list[b]:
            self.followers_list[b].remove(a)

    def snapshot(self) -> int:
        snapshot_hash = hash(frozenset(
            (u, v) for u, vs in self.followees_list.items()
            for v in vs
        ))
        if snapshot_hash not in snapshots:
            snapshots[snapshot_hash] = (
                deepcopy(self.followees_list),
                deepcopy(self.followers_list),
            )
        return snapshot_hash

    def is_following(self, a: int, b: int, snapshot_id: int) -> bool:
        if snapshot_id in snapshots:
            followees_list, _ = snapshots[snapshot_id]
            if b in followees_list[a]:
                return True
            return False

        return False

    def get_followers(self, b: int, snapshot_id: int) -> list[int]:
        _, followers_list = snapshots.get(snapshot_id)
        return followers_list[b]

    def get_followees(self, a: int, snapshot_id: int) -> list[int]:
        followees_list, _ = snapshots.get(snapshot_id)
        return followees_list[a]

    def recommend_new_follow(self, a: int, snapshot_id: int, k: int = 5) -> list[int]:
        followees = self.get_followees(a, snapshot_id)
        c = Counter()

        for f in followees:
            for f2 in self.get_followees(f, snapshot_id):
                if f2 != a and f2 not in followees:
                    c[f2] += 1

        return [idx for idx, _ in c.most_common(k)]


if __name__ == "__main__":
    g = Graph()
    g.follow(1, 2)
    g.follow(2, 3)
    g.follow(2, 4)
    snapshot_hash = g.snapshot()
    g.unfollow(2, 3)
    assert g.is_following(2, 3, snapshot_hash) is True
    print(g.recommend_new_follow(1, snapshot_hash, 2))
