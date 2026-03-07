import unittest
import oa.social_graph_2 as sg
from oa.social_graph_2 import Graph


class TestFollowSystem(unittest.TestCase):

    def setUp(self):
        sg.snapshots.clear()
        self.g = Graph()

    # --- follow / unfollow ---

    def test_follow_reflected_in_snapshot(self):
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        self.assertTrue(self.g.is_following(1, 2, snap))

    def test_follow_is_idempotent(self):
        self.g.follow(1, 2)
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        self.assertTrue(self.g.is_following(1, 2, snap))

    def test_follow_is_not_bidirectional(self):
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        self.assertFalse(self.g.is_following(2, 1, snap))

    def test_unfollow_snapshot_still_reflects_old_state(self):
        # Take snapshot with relationship present, then verify it's captured
        self.g.follow(1, 2)
        self.g.follow(2, 3)
        snap1 = self.g.snapshot()          # keys: {1, 2}
        self.g.unfollow(1, 2)
        # snap1 should still reflect the relationship at snapshot time
        self.assertTrue(self.g.is_following(1, 2, snap1))

    def test_unfollow_non_existing_relationship_does_not_raise(self):
        self.g.unfollow(1, 99)             # Should not raise any exception

    def test_relationship_not_in_snapshot_before_follow(self):
        snap_empty = self.g.snapshot()     # hash of frozenset({})
        self.g.follow(1, 2)
        self.assertFalse(self.g.is_following(1, 2, snap_empty))

    # --- snapshot ---

    def test_snapshot_returns_a_value(self):
        snap = self.g.snapshot()
        self.assertIsNotNone(snap)

    def test_two_different_states_produce_different_snapshot_ids(self):
        self.g.follow(1, 2)
        snap1 = self.g.snapshot()          # keys: {1}
        self.g.follow(2, 3)
        snap2 = self.g.snapshot()          # keys: {1, 2}
        self.assertNotEqual(snap1, snap2)

    def test_snapshot_captures_state_independently(self):
        self.g.follow(1, 2)
        snap1 = self.g.snapshot()          # keys: {1}
        self.g.follow(2, 3)
        snap2 = self.g.snapshot()          # keys: {1, 2}
        # snap1 should NOT show 2->3 relationship
        self.assertFalse(self.g.is_following(2, 3, snap1))
        # snap2 should show 2->3 relationship
        self.assertTrue(self.g.is_following(2, 3, snap2))

    # --- is_following ---

    def test_is_following_true_at_snapshot(self):
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        self.assertTrue(self.g.is_following(1, 2, snap))

    def test_is_following_false_for_non_follower(self):
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        self.assertFalse(self.g.is_following(3, 2, snap))

    def test_is_following_false_for_invalid_snapshot(self):
        self.g.follow(1, 2)
        self.assertFalse(self.g.is_following(1, 2, -999))

    def test_is_following_returns_bool(self):
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        result = self.g.is_following(1, 2, snap)
        self.assertIsInstance(result, bool)

    def test_is_following_state_preserved_after_later_changes(self):
        self.g.follow(1, 2)
        self.g.follow(2, 3)
        snap1 = self.g.snapshot()          # keys: {1, 2}
        self.g.follow(3, 4)
        snap2 = self.g.snapshot()          # keys: {1, 2, 3}
        # snap1: 1->2 and 2->3 exist, 3->4 does not
        self.assertTrue(self.g.is_following(1, 2, snap1))
        self.assertTrue(self.g.is_following(2, 3, snap1))
        self.assertFalse(self.g.is_following(3, 4, snap1))
        # snap2: 3->4 also exists
        self.assertTrue(self.g.is_following(3, 4, snap2))


class TestGetFollowersAndFollowees(unittest.TestCase):

    def setUp(self):
        sg.snapshots.clear()
        self.g = Graph()

    def test_get_followees_basic(self):
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        result = self.g.get_followees(1, snap)
        self.assertIn(2, result)

    def test_get_followees_multiple(self):
        self.g.follow(1, 2)
        self.g.follow(1, 3)
        self.g.follow(1, 4)
        snap = self.g.snapshot()
        result = self.g.get_followees(1, snap)
        self.assertIn(2, result)
        self.assertIn(3, result)
        self.assertIn(4, result)

    def test_get_followees_excludes_non_followees(self):
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        result = self.g.get_followees(1, snap)
        self.assertNotIn(99, result)

    def test_get_followees_empty_for_user_with_no_follows(self):
        self.g.follow(2, 3)
        snap = self.g.snapshot()
        result = self.g.get_followees(1, snap)
        self.assertEqual(len(result), 0)

    def test_get_followers_basic(self):
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        result = self.g.get_followers(2, snap)
        self.assertIn(1, result)

    def test_get_followers_multiple(self):
        self.g.follow(1, 3)
        self.g.follow(2, 3)
        self.g.follow(4, 3)
        snap = self.g.snapshot()
        result = self.g.get_followers(3, snap)
        self.assertIn(1, result)
        self.assertIn(2, result)
        self.assertIn(4, result)

    def test_get_followers_excludes_non_followers(self):
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        result = self.g.get_followers(2, snap)
        self.assertNotIn(99, result)

    def test_get_followers_empty_for_user_with_no_followers(self):
        self.g.follow(1, 2)
        snap = self.g.snapshot()
        result = self.g.get_followers(99, snap)
        self.assertEqual(len(result), 0)

    def test_get_followees_reflects_snapshot_not_current_state(self):
        self.g.follow(1, 2)
        self.g.follow(2, 3)
        snap1 = self.g.snapshot()          # keys: {1, 2}
        self.g.follow(3, 4)
        snap2 = self.g.snapshot()          # keys: {1, 2, 3}
        result_snap1 = self.g.get_followees(3, snap1)
        self.assertNotIn(4, result_snap1)
        result_snap2 = self.g.get_followees(3, snap2)
        self.assertIn(4, result_snap2)

    def test_get_followers_reflects_snapshot_not_current_state(self):
        self.g.follow(1, 2)
        self.g.follow(2, 3)
        snap1 = self.g.snapshot()          # keys: {1, 2}
        self.g.follow(3, 4)
        snap2 = self.g.snapshot()          # keys: {1, 2, 3}
        # At snap1, user 4 had no followers
        self.assertNotIn(3, self.g.get_followers(4, snap1))
        # At snap2, user 4 is followed by 3
        self.assertIn(3, self.g.get_followers(4, snap2))


class TestRecommendNewFollow(unittest.TestCase):

    def setUp(self):
        sg.snapshots.clear()
        self.g = Graph()

    def test_recommend_basic(self):
        # 1 follows 2; 2 follows 3 and 4 -> recommend 3, 4 to 1
        self.g.follow(1, 2)
        self.g.follow(2, 3)
        self.g.follow(2, 4)
        snap = self.g.snapshot()
        result = self.g.recommend_new_follow(1, snap, k=5)
        self.assertIn(3, result)
        self.assertIn(4, result)

    def test_recommend_returns_list(self):
        self.g.follow(1, 2)
        self.g.follow(2, 3)
        snap = self.g.snapshot()
        result = self.g.recommend_new_follow(1, snap, k=5)
        self.assertIsInstance(result, list)

    def test_recommend_top_k_by_count(self):
        # 1 follows 2 and 3
        # 2 follows 10, 11, 12 / 3 follows 10, 11, 13
        # 10 and 11 each appear in 2 followees' lists (count=2)
        # 12 and 13 appear in only 1 followee's list (count=1)
        self.g.follow(1, 2)
        self.g.follow(1, 3)
        self.g.follow(2, 10)
        self.g.follow(2, 11)
        self.g.follow(2, 12)
        self.g.follow(3, 10)
        self.g.follow(3, 11)
        self.g.follow(3, 13)
        snap = self.g.snapshot()
        result = self.g.recommend_new_follow(1, snap, k=2)
        self.assertEqual(len(result), 2)
        self.assertIn(10, result)
        self.assertIn(11, result)

    def test_recommend_k_limits_results(self):
        self.g.follow(1, 2)
        self.g.follow(2, 3)
        self.g.follow(2, 4)
        self.g.follow(2, 5)
        self.g.follow(2, 6)
        self.g.follow(2, 7)
        snap = self.g.snapshot()
        result = self.g.recommend_new_follow(1, snap, k=3)
        self.assertEqual(len(result), 3)

    def test_recommend_default_k_is_5(self):
        self.g.follow(1, 2)
        for target in range(10, 17):
            self.g.follow(2, target)
        snap = self.g.snapshot()
        result = self.g.recommend_new_follow(1, snap)
        self.assertEqual(len(result), 5)

    def test_recommend_no_followees_returns_empty(self):
        self.g.follow(2, 3)
        snap = self.g.snapshot()
        result = self.g.recommend_new_follow(1, snap, k=5)
        self.assertEqual(result, [])

    def test_recommend_uses_snapshot_state(self):
        self.g.follow(1, 2)
        self.g.follow(2, 3)
        self.g.follow(3, 4)
        snap1 = self.g.snapshot()          # keys: {1, 2, 3}
        self.g.follow(4, 5)
        snap2 = self.g.snapshot()          # keys: {1, 2, 3, 4}
        # At snap1, 4->5 doesn't exist; 5 should not appear for user 1
        result1 = self.g.recommend_new_follow(1, snap1, k=5)
        self.assertNotIn(5, result1)
        # At snap2, 4->5 exists but 5 is 4 hops from 1; friends-of-friends only reaches 3
        result2 = self.g.recommend_new_follow(1, snap2, k=5)
        self.assertIn(3, result2)
        self.assertNotIn(5, result2)

    def test_recommend_matches_provided_example(self):
        # Mirrors the __main__ block: 1->2, 2->3, 2->4; recommend for 1 with k=2
        self.g.follow(1, 2)
        self.g.follow(2, 3)
        self.g.follow(2, 4)
        snap = self.g.snapshot()
        result = self.g.recommend_new_follow(1, snap, k=2)
        self.assertIn(3, result)
        self.assertIn(4, result)

    def test_recommend_higher_count_ranked_first(self):
        # 1 follows 2, 3, 4
        # all three follow 100 (count=3), 2 and 3 follow 101 (count=2), only 2 follows 102 (count=1)
        self.g.follow(1, 2)
        self.g.follow(1, 3)
        self.g.follow(1, 4)
        self.g.follow(2, 100)
        self.g.follow(3, 100)
        self.g.follow(4, 100)
        self.g.follow(2, 101)
        self.g.follow(3, 101)
        self.g.follow(2, 102)
        snap = self.g.snapshot()
        result = self.g.recommend_new_follow(1, snap, k=3)
        self.assertEqual(result[0], 100)
        self.assertEqual(result[1], 101)
        self.assertEqual(result[2], 102)


if __name__ == "__main__":
    unittest.main()
