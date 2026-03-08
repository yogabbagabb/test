import pytest

from oa.offenders import Shard, find_overlap_violations

# Assuming your classes are defined in a file named shard_manager.py
# from shard_manager import Shard, Violation, find_overlap_violations

def test_no_violations():
    """Limit is 2, only 2 shards exist. Should return empty list."""
    shards = [
        Shard("A", 0, 100),
        Shard("B", 50, 150)
    ]
    assert find_overlap_violations(shards, 2) == []

def test_simple_overlap_violation():
    """Limit is 1, two shards overlap. Should return the intersection."""
    shards = [
        Shard("A", 0, 100),
        Shard("B", 80, 150)
    ]
    # Violation exists from 80 to 100 where both A and B are present
    violations = find_overlap_violations(shards, 1)
    assert len(violations) == 1
    assert violations[0].range_start == 80
    assert violations[0].range_end == 100
    assert set(violations[0].offending_shard_ids) == {"A", "B"}

def test_inclusive_boundaries():
    """Check if the algorithm handles shards that touch at a single point."""
    shards = [
        Shard("A", 0, 50),
        Shard("B", 50, 100)
    ]
    # If limit is 1, the point '50' is a violation because both are present.
    violations = find_overlap_violations(shards, 1)
    assert len(violations) > 0
    assert any(v.range_start == 50 and v.range_end == 50 for v in violations)

def test_nested_multiple_violations():
    """
    Limit is 2.
    A: [0, 200]
    B: [10, 190]
    C: [20, 50]  <-- First violation here {A, B, C}
    D: [60, 90]  <-- Second violation here {A, B, D}
    """
    shards = [
        Shard("A", 0, 200),
        Shard("B", 10, 190),
        Shard("C", 20, 50),
        Shard("D", 60, 90)
    ]
    violations = find_overlap_violations(shards, 2)
    
    assert len(violations) == 2
    # Check first violation
    assert violations[0].range_start == 20
    assert violations[0].range_end == 50
    assert set(violations[0].offending_shard_ids) == {"A", "B", "C"}
    # Check second violation
    assert violations[1].range_start == 60
    assert violations[1].range_end == 90
    assert set(violations[1].offending_shard_ids) == {"A", "B", "D"}

def test_successive_growth_of_violation():
    """
    Limit is 1. Shards enter one by one.
    A: [10, 100], B: [20, 100], C: [30, 100]
    Should show segments [20, 30] with {A, B} and [30, 100] with {A, B, C}.
    """
    shards = [
        Shard("A", 10, 100),
        Shard("B", 20, 100),
        Shard("C", 30, 100)
    ]
    violations = find_overlap_violations(shards, 1)
    
    # Segment 1: Only A and B are there
    assert violations[0].range_start == 20
    assert violations[0].range_end == 30
    assert set(violations[0].offending_shard_ids) == {"A", "B"}
    
    # Segment 2: A, B, and C are there
    assert violations[1].range_start == 30
    assert violations[1].range_end == 100
    assert set(violations[1].offending_shard_ids) == {"A", "B", "C"}

def test_identical_ranges():
    """Multiple shards with the exact same range."""
    shards = [
        Shard("A", 10, 10),
        Shard("B", 10, 10),
        Shard("C", 10, 10)
    ]
    violations = find_overlap_violations(shards, 1)
    assert len(violations) == 1
    assert violations[0].range_start == 10
    assert violations[0].range_end == 10
    assert set(violations[0].offending_shard_ids) == {"A", "B", "C"}