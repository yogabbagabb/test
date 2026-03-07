import pytest
from oa.gpu_credit_2 import GPUCredit


# --- Spec examples ---

class TestSpecExamples:

    def test_example1_no_credits_before_start(self):
        g = GPUCredit()
        g.addCredit('microsoft', 10, 10, 30)
        assert g.getBalance(0) is None

    def test_example1_balance_at_start(self):
        g = GPUCredit()
        g.addCredit('microsoft', 10, 10, 30)
        assert g.getBalance(10) == 10

    def test_example1_balance_at_end(self):
        # end = timestamp + expiration = 10 + 30 = 40, inclusive
        g = GPUCredit()
        g.addCredit('microsoft', 10, 10, 30)
        assert g.getBalance(40) == 10

    def test_example1_none_after_expiry(self):
        g = GPUCredit()
        g.addCredit('microsoft', 10, 10, 30)
        assert g.getBalance(41) is None

    def test_example2_balance_after_use(self):
        g = GPUCredit()
        g.addCredit('amazon', 40, 10, 50)   # active [10, 60]
        g.useCredit(30, 30)
        assert g.getBalance(40) == 10

    def test_example2_two_active_credits(self):
        g = GPUCredit()
        g.addCredit('amazon', 40, 10, 50)   # active [10, 60]
        g.useCredit(30, 30)
        g.addCredit('google', 20, 60, 10)   # active [60, 70]
        # at t=60: amazon (10 left) + google (20) = 30
        assert g.getBalance(60) == 30

    def test_example2_only_google_active(self):
        g = GPUCredit()
        g.addCredit('amazon', 40, 10, 50)
        g.useCredit(30, 30)
        g.addCredit('google', 20, 60, 10)
        # at t=61: amazon expired, google untouched = 20
        assert g.getBalance(61) == 20

    def test_example2_google_at_end(self):
        g = GPUCredit()
        g.addCredit('amazon', 40, 10, 50)
        g.useCredit(30, 30)
        g.addCredit('google', 20, 60, 10)
        assert g.getBalance(70) == 20

    def test_example2_none_after_google_expires(self):
        g = GPUCredit()
        g.addCredit('amazon', 40, 10, 50)
        g.useCredit(30, 30)
        g.addCredit('google', 20, 60, 10)
        assert g.getBalance(71) is None


# --- Out-of-order requests ---

class TestOutOfOrder:

    def test_useCredit_arrives_before_addCredit(self):
        # useCredit call arrives first in code, but timestamp is within grant window
        g = GPUCredit()
        g.useCredit(20, 5)              # arrives first, timestamp=20
        g.addCredit('x', 10, 10, 20)   # active [10, 30], arrives second
        assert g.getBalance(25) == 5

    def test_addCredit_arrives_late_still_counted(self):
        g = GPUCredit()
        g.useCredit(15, 10)
        g.addCredit('x', 50, 10, 30)   # active [10, 40]
        assert g.getBalance(20) == 40

    def test_multiple_out_of_order_usages(self):
        g = GPUCredit()
        g.useCredit(25, 5)
        g.useCredit(15, 3)
        g.addCredit('x', 20, 10, 30)   # active [10, 40]
        # usages applied in timestamp order: t=15 (3), t=25 (5) → 20-3-5=12
        assert g.getBalance(30) == 12


# --- Expiry boundary (inclusive) ---

class TestBoundary:

    def test_active_at_exact_start(self):
        g = GPUCredit()
        g.addCredit('x', 15, 5, 10)    # active [5, 15]
        assert g.getBalance(5) == 15

    def test_active_at_exact_end(self):
        g = GPUCredit()
        g.addCredit('x', 15, 5, 10)    # active [5, 15]
        assert g.getBalance(15) == 15

    def test_not_active_one_before_start(self):
        g = GPUCredit()
        g.addCredit('x', 15, 5, 10)
        assert g.getBalance(4) is None

    def test_not_active_one_after_end(self):
        g = GPUCredit()
        g.addCredit('x', 15, 5, 10)
        assert g.getBalance(16) is None

    def test_useCredit_at_exact_boundary_start(self):
        g = GPUCredit()
        g.addCredit('x', 10, 5, 10)    # active [5, 15]
        g.useCredit(5, 4)
        assert g.getBalance(10) == 6

    def test_useCredit_at_exact_boundary_end(self):
        g = GPUCredit()
        g.addCredit('x', 10, 5, 10)    # active [5, 15]
        g.useCredit(15, 3)
        assert g.getBalance(15) == 7


# --- Subtract from soonest-expiring grant first ---

class TestDepletionOrder:

    def test_soonest_expiring_depleted_first(self):
        g = GPUCredit()
        g.addCredit('a', 10, 0, 20)    # active [0, 20], expires sooner
        g.addCredit('b', 10, 0, 40)    # active [0, 40], expires later
        g.useCredit(5, 8)
        # 'a' (expires at 20) should be drawn from first: a=2, b=10
        # at t=25: 'a' expired, only 'b' remains with full 10
        assert g.getBalance(25) == 10

    def test_soonest_expiring_fully_depleted_then_next(self):
        g = GPUCredit()
        g.addCredit('a', 5, 0, 10)     # active [0, 10], amount=5
        g.addCredit('b', 10, 0, 20)    # active [0, 20], amount=10
        g.useCredit(5, 8)
        # use 8: deplete 'a' (5), then take 3 from 'b' → b=7
        assert g.getBalance(5) == 7

    def test_two_overlapping_credits_correct_draw_order(self):
        g = GPUCredit()
        g.addCredit('early', 10, 0, 5)   # active [0, 5]
        g.addCredit('late', 20, 0, 15)   # active [0, 15]
        g.useCredit(2, 10)
        # at t=2 both active; use from 'early' (exp=5) first: early→0, late→20
        # at t=6: 'early' expired, late=20 still untouched
        assert g.getBalance(6) == 20


# --- Balance cannot be negative ---

class TestNonNegativeBalance:

    def test_use_more_than_available_clamps_to_zero(self):
        g = GPUCredit()
        g.addCredit('x', 10, 0, 20)
        g.useCredit(5, 15)
        assert g.getBalance(10) == 0

    def test_balance_never_goes_negative(self):
        g = GPUCredit()
        g.addCredit('x', 5, 0, 10)
        g.useCredit(3, 100)
        result = g.getBalance(5)
        assert result is not None and result >= 0


# --- Multiple credits, no overlap ---

class TestNoOverlap:

    def test_two_sequential_non_overlapping_credits(self):
        g = GPUCredit()
        g.addCredit('first', 10, 0, 10)    # active [0, 10]
        g.addCredit('second', 20, 20, 10)  # active [20, 30]
        assert g.getBalance(5) == 10
        assert g.getBalance(15) is None
        assert g.getBalance(25) == 20

    def test_usage_in_one_window_does_not_affect_other(self):
        g = GPUCredit()
        g.addCredit('first', 10, 0, 10)    # active [0, 10]
        g.addCredit('second', 20, 20, 10)  # active [20, 30]
        g.useCredit(5, 10)
        assert g.getBalance(25) == 20


# --- None semantics ---

class TestNoneSemantics:

    def test_empty_system_returns_none(self):
        g = GPUCredit()
        assert g.getBalance(0) is None

    def test_returns_none_not_zero_when_no_active_grants(self):
        g = GPUCredit()
        g.addCredit('x', 10, 5, 5)    # active [5, 10]
        result = g.getBalance(0)
        assert result is None, f"Expected None, got {result}"

    def test_returns_int_not_none_when_grants_active(self):
        g = GPUCredit()
        g.addCredit('x', 10, 0, 10)
        result = g.getBalance(5)
        assert result is not None
        assert isinstance(result, int)
