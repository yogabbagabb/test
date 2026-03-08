import pytest
from oa.biological_hazards_2 import get_vulnerable_bacteria


def test_example_one_pair():
    # From the prompt: n=3, toxic=2 poisons vulnerable=1
    # Valid intervals: {1},{2},{3},{2,3} → 4
    assert get_vulnerable_bacteria(3, 1, [1], [2]) == 4


def test_no_pairs_all_valid():
    # No poisonous relationships → all n*(n+1)/2 intervals valid
    assert get_vulnerable_bacteria(3, 0, [], []) == 6


def test_single_bacterium():
    # n=1, no interval can contain a pair of distinct bacteria
    assert get_vulnerable_bacteria(1, 1, [1], [1]) == 0


def test_pair_at_ends():
    # n=4, pair (1,4): only {1,2,3,4} contains both → 1 invalid
    # Total = 10, valid = 9
    assert get_vulnerable_bacteria(4, 1, [1], [4]) == 9


def test_adjacent_pair():
    # n=4, pair (2,3): invalid intervals containing both: {2,3},{1,2,3},{2,3,4},{1,2,3,4} → 4
    # Total = 10, valid = 6
    assert get_vulnerable_bacteria(4, 1, [2], [3]) == 6


def test_two_pairs():
    # n=3, pairs (1,2) and (2,3)
    # {1,2} invalid (pair1); {2,3} invalid (pair2); {1,2,3} invalid (both)
    # Valid: {1},{2},{3} → 3
    assert get_vulnerable_bacteria(3, 2, [1, 2], [2, 3]) == 3


def test_n1_no_pairs():
    # n=1, m=0 → only one interval {1}, no pairs → valid
    assert get_vulnerable_bacteria(1, 0, [], []) == 1


def test_all_pairs_cover_everything():
    # n=2, pair (1,2): {1,2} is invalid; {1} and {2} are valid → 2
    assert get_vulnerable_bacteria(2, 1, [1], [2]) == 2
