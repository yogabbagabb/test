import pytest
from oa.memory_allocator import Malloc


def test_allocate_returns_start_address():
    m = Malloc(100)
    addr = m.allocate(10)
    assert addr == 0


def test_allocate_sequential():
    m = Malloc(100)
    a1 = m.allocate(10)
    a2 = m.allocate(20)
    assert a1 == 0
    assert a2 == 10


def test_allocate_exact_fit():
    m = Malloc(10)
    addr = m.allocate(10)
    assert addr == 0
    assert m.free_blocks == []


def test_allocate_no_space_raises():
    m = Malloc(10)
    m.allocate(10)
    with pytest.raises(ValueError):
        m.allocate(1)


def test_allocate_too_large_raises():
    m = Malloc(5)
    with pytest.raises(ValueError):
        m.allocate(10)


def test_free_restores_block():
    m = Malloc(100)
    addr = m.allocate(10)
    m.free(addr, 10)
    # [0,10] coalesces with remaining [10,90] → full [0,100]
    assert m.free_blocks == [[0, 100]]


def test_free_invalid_address_raises():
    m = Malloc(100)
    with pytest.raises(AssertionError):
        m.free(99, 10)


def test_free_wrong_size_raises():
    m = Malloc(100)
    addr = m.allocate(10)
    with pytest.raises(AssertionError):
        m.free(addr, 5)


def test_free_then_reallocate():
    m = Malloc(20)
    a1 = m.allocate(10)
    m.free(a1, 10)
    a2 = m.allocate(10)
    assert a2 == 0


def test_coalesce_adjacent_blocks():
    m = Malloc(30)
    a1 = m.allocate(10)
    a2 = m.allocate(10)
    m.free(a1, 10)
    m.free(a2, 10)
    # After coalescing, [0,10], [10,10], and [20,10] all merge into [0,30]
    assert m.free_blocks == [[0, 30]]


def test_coalesce_allows_large_realloc():
    m = Malloc(30)
    a1 = m.allocate(10)
    a2 = m.allocate(10)
    m.free(a1, 10)
    m.free(a2, 10)
    a3 = m.allocate(20)
    assert a3 == 0


def test_allocate_at_address_zero():
    m = Malloc(50)
    addr = m.allocate(1)
    assert addr == 0


def test_multiple_alloc_and_free():
    m = Malloc(100)
    a1 = m.allocate(10)
    a2 = m.allocate(10)
    a3 = m.allocate(10)
    m.free(a2, 10)
    a4 = m.allocate(5)
    assert a4 == 10  # reuses freed slot at 10


def test_fragmentation_no_coalesce():
    # Free non-adjacent blocks; neither merges with anything
    # Layout: [A=10][B=10][C=10][free=70]
    # Free A and C → gaps at 0 and 20, B still allocated at 10
    m = Malloc(100)
    a = m.allocate(10)
    _b = m.allocate(10)
    c = m.allocate(10)
    m.free(a, 10)
    m.free(c, 10)
    # [0,10] stays isolated; [20,10] coalesces with trailing [30,70] → [20,80]
    assert [0, 10] in m.free_blocks
    assert [20, 80] in m.free_blocks
    assert [10, 10] not in m.free_blocks  # _b still allocated


def test_fragmentation_too_large_for_any_single_fragment():
    # After fragmenting, a request that exceeds any individual fragment fails
    m = Malloc(30)
    a = m.allocate(10)
    _b = m.allocate(10)
    c = m.allocate(10)
    m.free(a, 10)
    m.free(c, 10)
    # free: [0,10] and [20,10]; largest contiguous = 10
    with pytest.raises(ValueError):
        m.allocate(15)


def test_first_fit_uses_earliest_block():
    # After freeing a middle block, next allocation uses the first available gap
    m = Malloc(50)
    a = m.allocate(10)
    b = m.allocate(10)
    _c = m.allocate(10)
    m.free(a, 10)   # free [0,10]
    m.free(b, 10)   # free [10,10], coalesces with [0,10] → [0,20]
    addr = m.allocate(5)
    assert addr == 0  # first fit picks start of [0,20]


def test_free_middle_then_coalesce_on_both_sides():
    # A=[0,10] B=[10,10] C=[20,10]; free all → [0,40] after frees
    m = Malloc(40)
    a = m.allocate(10)
    b = m.allocate(10)
    c = m.allocate(10)
    m.free(b, 10)
    m.free(a, 10)
    m.free(c, 10)
    assert m.free_blocks == [[0, 40]]


def test_full_cycle_restore():
    # Allocate everything, free everything in reverse order → back to original state
    m = Malloc(30)
    a = m.allocate(10)
    b = m.allocate(10)
    c = m.allocate(10)
    m.free(c, 10)
    m.free(b, 10)
    m.free(a, 10)
    assert m.free_blocks == [[0, 30]]
    assert m.allocated_blocks == {}


def test_double_free_raises():
    m = Malloc(100)
    addr = m.allocate(10)
    m.free(addr, 10)
    with pytest.raises(AssertionError):
        m.free(addr, 10)


def test_reuse_after_full_free():
    # After full free, memory should behave like fresh allocator
    m = Malloc(30)
    a = m.allocate(10)
    b = m.allocate(10)
    c = m.allocate(10)
    m.free(a, 10)
    m.free(b, 10)
    m.free(c, 10)
    a2 = m.allocate(30)
    assert a2 == 0
    assert m.free_blocks == []
