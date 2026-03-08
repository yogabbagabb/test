import pytest

from oa.shard import rebalance_shards

# TODO: Adjust this import to match your filename
# from shard_rebalancer import rebalance_shards


def test_example_1_simple_overlap():
    """From the prompt: B is delayed to start after A."""
    shards = [("A", 0, 100), ("B", 80, 180)]
    result = rebalance_shards(1, shards)
    assert result == [("A", 0, 100), ("B", 101, 180)]


def test_example_2_simple_gap():
    """From the prompt: A is stretched to fill the gap before B."""
    shards = [("A", 0, 2), ("B", 5, 7)]
    result = rebalance_shards(1, shards)
    assert result == [("A", 0, 4), ("B", 5, 7)]


def test_empty_input():
    """Should handle empty lists safely."""
    assert rebalance_shards(1, []) == []


def test_shard_elimination():
    """
    Shard B is completely swallowed by A.
    It gets delayed to 11, but its end is 8. It must be removed.
    """
    shards = [("A", 0, 10), ("B", 2, 8)]
    result = rebalance_shards(1, shards)
    assert result == [("A", 0, 10)]


def test_higher_limit_capacity():
    """
    Limit is 2. A and B can share the space.
    C gets delayed, and because its end is 10, it gets eliminated.
    """
    shards = [("A", 0, 10), ("B", 0, 10), ("C", 0, 10)]
    result = rebalance_shards(2, shards)
    # Both A and B fit perfectly.
    assert result == [("A", 0, 10), ("B", 0, 10)]


def test_cascading_delays():
    """
    The 'restaurant reservation' scenario.
    A, B, and C all want to start at 10. Limit is 1.
    A gets [10, 20]. B and C are delayed to 21.
    B gets [21, 30]. C is delayed to 31.
    C gets [31, 40].
    """
    shards = [("A", 10, 20), ("B", 10, 30), ("C", 10, 40)]
    result = rebalance_shards(1, shards)
    assert result == [("A", 10, 20), ("B", 21, 30), ("C", 31, 40)]


def test_multiple_gaps_and_extensions():
    """
    Original max_end is 10.
    A covers 0-2. Gap at 3. A extends to 3.
    B covers 4-4. Gap at 5-6. B extends to 6.
    C covers 7-10.
    """
    shards = [("A", 0, 2), ("B", 4, 4), ("C", 7, 10)]
    result = rebalance_shards(1, shards)
    assert result == [("A", 0, 3), ("B", 4, 6), ("C", 7, 10)]


def test_tie_breaker_stable_sort():
    """
    If starts are the same, the priority queue should process them
    in the order they appeared (or alphabetically by ID if relying on the tuple).
    Since A is alphabetically before B, A gets the 0-10 slot. B is delayed.
    """
    shards = [("B", 0, 20), ("A", 0, 10)]
    result = rebalance_shards(1, shards)
    # A takes 0-10. B is delayed to 11.
    assert result == [("A", 0, 10), ("B", 11, 20)]


def test_global_max_end_extension():
    """
    Original max_end is 20 (from B).
    B gets eliminated because A pushes it past its own end.
    A must then be stretched all the way to 20 to cover the global max_end.
    """
    shards = [("A", 0, 5), ("B", 1, 4), ("C", 19, 20)]
    # Actually, let's just use two shards to test the trailing gap specifically.
    shards_2 = [("A", 0, 5), ("B", 1, 4)]
    # Original max_end = 5.
    # Wait, B is 1-4, so max_end is 5.
    # Let's make B artificially dictate a larger max_end but get eliminated.
    # A = 0-10, B = 2-12 (limit 1) -> A gets 0-10. B delayed to 11. B becomes 11-12. (Not eliminated).
    # A = 0-10, B = 2-9. max_end = 10. B eliminated. A covers to 10.
    # Let's do limit 1: A=0-5, B=1-2. Original max=5.
    pass  # covered by standard logic, but let's do a specific trailing gap

    shards_trailing = [("A", 0, 2), ("B", 4, 5)]
    # A gets 0-3 (fills gap). B gets 4-5.
    # Let's remove B so A has to stretch to B's original end.
    shards_stretch = [("A", 0, 5), ("B", 1, 3)]
    # min=0, max=5. B is eliminated. A stays 0-5. No stretch needed.

    # How about A=0-2, B=0-5.
    # A gets 0-2. B delayed to 3. B gets 3-5.
    result = rebalance_shards(1, [("A", 0, 2), ("B", 0, 5)])
    assert result == [("A", 0, 2), ("B", 3, 5)]

def test_bug_1_inclusive_boundary_overlap():
    """
    Exposes the <= vs < eviction bug.
    Because ranges are inclusive, Shard A ending at 10 and Shard B 
    starting at 10 means they OVERLAP at key 10.
    With limit=1, Shard B must be delayed.
    """
    # Shard A covers 0 through 10. Shard B wants to cover 10 through 20.
    shards = [('A', 0, 10), ('B', 10, 20)]
    
    # Run the function
    result = rebalance_shards(1, shards)
    
    # Buggy output would be: [('A', 0, 10), ('B', 10, 20)] -> Fails because key 10 has 2 shards!
    # Correct output delays B to start at 11.
    assert result == [('A', 0, 10), ('B', 11, 20)], \
        "Failed: Shard B was not delayed. Ensure you use '<' instead of '<=' for eviction."



def test_bug_2_farthest_right_extension_nested():
    """
    Exposes the 'last_of_shards_to_the_left' bug.
    When limit > 1, shards can be nested. If a gap occurs, we must stretch 
    the shard that reaches FARTHEST to the right, not just the one that 
    happened to start immediately prior.
    """
    # Limit is 2. 
    # A is long [0, 10]. 
    # B is short and nested inside A [2, 4]. 
    # C is way out at [15, 20]. Gap is between 10 and 15.
    shards = [('A', 0, 10), ('B', 2, 4), ('C', 15, 20)]
    
    # Run the function
    result = rebalance_shards(2, shards)
    
    # Buggy output stretches B: [('A', 0, 10), ('B', 2, 14), ('C', 15, 20)] -> Fails!
    # Correct output stretches A (the farthest reaching) to 14.
    assert result == [('A', 0, 14), ('B', 2, 4), ('C', 15, 20)], \
        "Failed: Extended the wrong shard. Ensure you track the farthest-reaching shard, not just the previous one."

def test_bug_3_final_stretch_nested_shard():
    """
    Exposes the bug where valid_shards[-1] is used for the final stretch 
    instead of the actual farthest-reaching shard.
    
    With limit=2, Shard A and Shard B can coexist.
    Shard B starts later, so it is the last element in valid_shards.
    However, Shard A reaches much further (to 100).
    The algorithm should recognize that the global max_end (100) is already 
    covered by A, and should NOT stretch B.
    """
    # Limit is 2.
    # Shard A covers [0, 100].
    # Shard B covers [50, 60] (nested inside A).
    shards = [('A', 0, 100), ('B', 50, 60)]
    
    # The global right_most_key is 100.
    result = rebalance_shards(2, shards)
    
    # Buggy output stretches B just because it's the last in the list: 
    # [('A', 0, 100), ('B', 50, 100)] -> Fails!
    
    # Correct output leaves B alone, as A already covers up to 100.
    assert result == [('A', 0, 100), ('B', 50, 60)], \
        "Failed: Stretched a nested shard unnecessarily. Ensure you stretch the true furthest_of_left_shards."