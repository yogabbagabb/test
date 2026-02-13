from problems.gpucredit import GPUCredit


class TestGpuCredit:
    """Spec: credit valid [timestamp, timestamp+expiration] inclusive; deduct soonest-expiring first; return None when no credit."""

    def test_single_grant_no_usage(self):
        """Balance is grant amount in range, None before start and after end."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('microsoft', 10, 10, 30)
        assert gpuCredit.getBalance(0) is None
        assert gpuCredit.getBalance(9) is None
        assert gpuCredit.getBalance(10) == 10
        assert gpuCredit.getBalance(20) == 10
        assert gpuCredit.getBalance(40) == 10
        assert gpuCredit.getBalance(41) is None

    def test_single_grant_one_usage(self):
        """One usage deducts from the only grant."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('amazon', 40, 10, 50)
        gpuCredit.useCredit(30, 30)
        assert gpuCredit.getBalance(40) == 10
        assert gpuCredit.getBalance(60) == 10
        assert gpuCredit.getBalance(61) is None

    def test_spec_example_2_multiple_grants_and_usages(self):
        """Example from spec: multiple adds, uses, and balance queries."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('amazon', 40, 10, 50)
        gpuCredit.useCredit(30, 30)
        assert gpuCredit.getBalance(40) == 10
        gpuCredit.addCredit('google', 20, 60, 10)
        assert gpuCredit.getBalance(60) == 30
        assert gpuCredit.getBalance(61) == 20
        assert gpuCredit.getBalance(70) == 20
        assert gpuCredit.getBalance(71) is None

    def test_credit_3_soonest_expiring_first(self):
        """Usage at t=15 consumes from soonest-expiring grant first (amazon ends 25, google 43)."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('google', 15, 13, 30)
        gpuCredit.addCredit('amazon', 5, 10, 15)
        gpuCredit.useCredit(15, 10)
        assert gpuCredit.getBalance(16) == 10
        assert gpuCredit.getBalance(26) == 10
        assert gpuCredit.getBalance(44) is None

    def test_balance_before_any_grant(self):
        """Query time before any grant starts returns None."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('x', 100, 50, 10)
        assert gpuCredit.getBalance(0) is None
        assert gpuCredit.getBalance(49) is None

    def test_balance_after_all_expired(self):
        """Query time after all grants expired returns None."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('x', 100, 0, 10)
        gpuCredit.useCredit(5, 100)
        assert gpuCredit.getBalance(11) is None

    def test_multiple_usages_in_order(self):
        """Several usages applied in timestamp order; balance decreases correctly."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('a', 100, 0, 100)
        gpuCredit.useCredit(10, 20)
        gpuCredit.useCredit(20, 30)
        gpuCredit.useCredit(30, 25)
        assert gpuCredit.getBalance(0) == 100
        assert gpuCredit.getBalance(15) == 80
        assert gpuCredit.getBalance(25) == 50
        assert gpuCredit.getBalance(35) == 25
        assert gpuCredit.getBalance(100) == 25
        assert gpuCredit.getBalance(101) is None

    def test_usage_spans_two_grants_soonest_first(self):
        """One usage larger than first grant; consumes soonest-expiring then next."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('short', 10, 0, 10)   # ends 10
        gpuCredit.addCredit('long', 50, 0, 30)    # ends 30
        gpuCredit.useCredit(5, 30)
        # At t=5 both active; take 10 from short, 20 from long
        assert gpuCredit.getBalance(10) == 30
        assert gpuCredit.getBalance(30) == 30
        assert gpuCredit.getBalance(31) is None

    def test_use_exactly_exhausts_grant(self):
        """Usage amount equals one grant; that grant goes to zero, rest unchanged."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('a', 25, 0, 20)
        gpuCredit.addCredit('b', 25, 10, 20)
        gpuCredit.useCredit(15, 25)
        assert gpuCredit.getBalance(20) == 25
        assert gpuCredit.getBalance(30) == 25

    def test_no_usage_balance_is_sum_of_active_grants(self):
        """With overlapping grants and no usage, balance at t is sum of grants active at t."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('a', 10, 0, 10)
        gpuCredit.addCredit('b', 20, 5, 15)
        gpuCredit.addCredit('c', 5, 12, 8)
        assert gpuCredit.getBalance(3) == 10
        assert gpuCredit.getBalance(7) == 30
        assert gpuCredit.getBalance(14) == 25
        assert gpuCredit.getBalance(21) is None

    def test_out_of_order_replay(self):
        """getBalance replays by logical time; order of add/use calls doesn't change balance."""
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('a', 50, 10, 40)
        gpuCredit.useCredit(20, 20)
        gpuCredit.useCredit(30, 15)
        assert gpuCredit.getBalance(50) == 15
        # Same scenario built differently still gives same balance at same query time
        gpuCredit2 = GPUCredit()
        gpuCredit2.useCredit(20, 20)
        gpuCredit2.useCredit(30, 15)
        gpuCredit2.addCredit('a', 50, 10, 40)
        assert gpuCredit2.getBalance(50) == 15
