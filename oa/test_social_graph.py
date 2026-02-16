"""
Tests for follow system with snapshot support (problems/social_graph.py).
Designed to expose:
Part 1:
- Graph.__hash__ uses hash(self.adj_matrix); lists are unhashable → TypeError in snapshot().
- is_following uses self.graph_cache[snapshot_id] but GraphCache has no __getitem__; cache is at .cache.
- Using hash(graph) as snapshot ID causes collisions when two snapshots have the same state (same ID, overwrite).
Part 2 (get_followers / get_followees):
- get_followers uses user_id_to_idx[i] to map row index i to user ID; that dict maps user_id→index, so use user_ids[i].
- get_followees uses parameter b (undefined) instead of a in the row index, and same index→user_id confusion in the return.
"""

import pytest

from problems.social_graph import Graph, GraphCache


class TestFollowUnfollow:
    """Basic follow/unfollow behavior."""

    def test_follow_then_is_following_current_state(self):
        g = Graph([1, 2, 3])
        g.follow(1, 2)
        sid = g.snapshot()
        assert g.is_following(1, 2, sid) is True

    def test_unfollow_then_not_following_at_snapshot(self):
        g = Graph([1, 2])
        g.follow(1, 2)
        sid = g.snapshot()
        g.unfollow(1, 2)
        assert g.is_following(1, 2, sid) is True  # was following at snapshot time
        assert g.is_following(1, 2, sid) is True  # snapshot unchanged by later unfollow

    def test_no_follow_then_not_following(self):
        g = Graph([1, 2])
        sid = g.snapshot()
        assert g.is_following(1, 2, sid) is False


class TestSnapshotIdStability:
    """Snapshot IDs must be unique and stable."""

    def test_snapshot_returns_id(self):
        g = Graph([1, 2])
        sid = g.snapshot()
        assert isinstance(sid, int)

    def test_two_snapshots_same_state_different_ids(self):
        """Two snapshot() calls must return different IDs even if graph state is identical (hash collision bug)."""
        g = Graph([1, 2, 3])
        s0 = g.snapshot()
        g.follow(1, 2)
        s1 = g.snapshot()
        g.unfollow(1, 2)  # back to same state as s0
        s2 = g.snapshot()
        assert s0 != s2, "Snapshot IDs must be unique; same graph state must still get a new ID"

    def test_snapshot_id_lookup(self):
        """is_following must look up by snapshot_id using the cache dict (GraphCache.cache), not __getitem__ on GraphCache."""
        g = Graph([1, 2])
        g.follow(1, 2)
        sid = g.snapshot()
        assert g.is_following(1, 2, sid) is True
        assert g.is_following(2, 1, sid) is False


class TestSnapshotIsolation:
    """Each snapshot must reflect the state at the time it was taken."""

    def test_earlier_snapshot_unchanged_by_later_follow(self):
        g = Graph([1, 2])
        s_before = g.snapshot()
        g.follow(1, 2)
        s_after = g.snapshot()
        assert g.is_following(1, 2, s_before) is False
        assert g.is_following(1, 2, s_after) is True

    def test_earlier_snapshot_unchanged_by_later_unfollow(self):
        g = Graph([1, 2])
        g.follow(1, 2)
        s_before = g.snapshot()
        g.unfollow(1, 2)
        s_after = g.snapshot()
        assert g.is_following(1, 2, s_before) is True
        assert g.is_following(1, 2, s_after) is False


class TestGetFollowers:
    """get_followers(b, snapshot_id) -> user IDs who were following b at that snapshot."""

    def test_no_followers(self):
        g = Graph([1, 2, 3])
        sid = g.snapshot()
        assert g.get_followers(2, sid) == []

    def test_one_follower(self):
        g = Graph([1, 2, 3])
        g.follow(1, 2)
        sid = g.snapshot()
        assert g.get_followers(2, sid) == [1]

    def test_multiple_followers_returns_user_ids(self):
        g = Graph([10, 20, 30])
        g.follow(10, 20)
        g.follow(30, 20)
        sid = g.snapshot()
        result = g.get_followers(20, sid)
        assert sorted(result) == [10, 30]

    def test_followers_snapshot_isolation(self):
        g = Graph([1, 2, 3])
        g.follow(1, 2)
        sid = g.snapshot()
        g.follow(3, 2)
        assert g.get_followers(2, sid) == [1]


class TestGetFollowees:
    """get_followees(a, snapshot_id) -> user IDs that a was following at that snapshot."""

    def test_no_followees(self):
        g = Graph([1, 2, 3])
        sid = g.snapshot()
        assert g.get_followees(1, sid) == []

    def test_one_followee(self):
        g = Graph([1, 2, 3])
        g.follow(1, 2)
        sid = g.snapshot()
        assert g.get_followees(1, sid) == [2]

    def test_multiple_followees_returns_user_ids(self):
        g = Graph([10, 20, 30])
        g.follow(10, 20)
        g.follow(10, 30)
        sid = g.snapshot()
        result = g.get_followees(10, sid)
        assert sorted(result) == [20, 30]

    def test_followees_snapshot_isolation(self):
        g = Graph([1, 2, 3])
        g.follow(1, 2)
        sid = g.snapshot()
        g.follow(1, 3)
        assert g.get_followees(1, sid) == [2]
