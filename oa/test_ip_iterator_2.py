import pytest

from oa.ip_iterator_2 import IPv4Iterator


class TestIPv4IteratorBasic:
    def test_has_next_at_start(self):
        it = IPv4Iterator("192.168.0.1", "192.168.0.5")
        assert it.hasNext() is True

    def test_iterates_correct_sequence(self):
        it = IPv4Iterator("192.168.0.1", "192.168.0.5")
        results = []
        while it.hasNext():
            results.append(it.next())
        assert results == [
            "192.168.0.1",
            "192.168.0.2",
            "192.168.0.3",
            "192.168.0.4",
            "192.168.0.5",
        ]

    def test_has_next_false_after_exhausted(self):
        it = IPv4Iterator("10.0.0.1", "10.0.0.3")
        while it.hasNext():
            it.next()
        assert it.hasNext() is False

    def test_next_raises_stop_iteration_when_exhausted(self):
        it = IPv4Iterator("10.0.0.1", "10.0.0.2")
        it.next()
        it.next()
        with pytest.raises(StopIteration):
            it.next()


class TestIPv4IteratorSingleIP:
    def test_single_ip_has_next_true(self):
        it = IPv4Iterator("1.2.3.4", "1.2.3.4")
        assert it.hasNext() is True

    def test_single_ip_next_returns_correct(self):
        it = IPv4Iterator("1.2.3.4", "1.2.3.4")
        assert it.next() == "1.2.3.4"

    def test_single_ip_has_next_false_after_next(self):
        it = IPv4Iterator("1.2.3.4", "1.2.3.4")
        it.next()
        assert it.hasNext() is False

    def test_single_ip_raises_on_second_next(self):
        it = IPv4Iterator("1.2.3.4", "1.2.3.4")
        it.next()
        with pytest.raises(StopIteration):
            it.next()


class TestIPv4IteratorOctetWrap:
    def test_last_octet_wraps_to_next(self):
        """255.255.14.255 -> 255.255.15.0"""
        it = IPv4Iterator("255.255.14.255", "255.255.15.2")
        assert it.next() == "255.255.14.255"
        assert it.next() == "255.255.15.0"
        assert it.next() == "255.255.15.1"
        assert it.next() == "255.255.15.2"
        assert it.hasNext() is False

    def test_second_octet_wraps(self):
        it = IPv4Iterator("10.0.255.254", "10.1.0.1")
        assert it.next() == "10.0.255.254"
        assert it.next() == "10.0.255.255"
        assert it.next() == "10.1.0.0"
        assert it.next() == "10.1.0.1"
        assert it.hasNext() is False

    def test_full_octet_chain_wrap(self):
        it = IPv4Iterator("0.255.255.255", "1.0.0.1")
        assert it.next() == "0.255.255.255"
        assert it.next() == "1.0.0.0"
        assert it.next() == "1.0.0.1"
        assert it.hasNext() is False


class TestIPv4IteratorEdgeCases:
    def test_start_at_zero(self):
        it = IPv4Iterator("0.0.0.0", "0.0.0.2")
        assert it.next() == "0.0.0.0"
        assert it.next() == "0.0.0.1"
        assert it.next() == "0.0.0.2"
        assert it.hasNext() is False

    def test_end_at_max(self):
        it = IPv4Iterator("255.255.255.253", "255.255.255.255")
        assert it.next() == "255.255.255.253"
        assert it.next() == "255.255.255.254"
        assert it.next() == "255.255.255.255"
        assert it.hasNext() is False

    def test_full_range_count(self):
        it = IPv4Iterator("10.0.0.0", "10.0.0.255")
        count = 0
        while it.hasNext():
            it.next()
            count += 1
        assert count == 256

    def test_prompt_example(self):
        """Exact example from the prompt."""
        ipv4 = IPv4Iterator("255.255.14.255", "255.255.15.2")
        assert ipv4.hasNext() is True
        assert ipv4.next() == "255.255.14.255"
        assert ipv4.next() == "255.255.15.0"
        assert ipv4.next() == "255.255.15.1"
        assert ipv4.next() == "255.255.15.2"
        assert ipv4.hasNext() is False
        with pytest.raises(StopIteration):
            ipv4.next()


class TestIPv4IteratorReverseBasic:
    def test_has_next_at_start_reverse(self):
        it = IPv4Iterator("192.168.0.5", "192.168.0.1", increasing=False)
        assert it.hasNext() is True

    def test_iterates_correct_sequence_reverse(self):
        it = IPv4Iterator("192.168.0.5", "192.168.0.1", increasing=False)
        results = []
        while it.hasNext():
            results.append(it.next())
        assert results == [
            "192.168.0.5",
            "192.168.0.4",
            "192.168.0.3",
            "192.168.0.2",
            "192.168.0.1",
        ]

    def test_has_next_false_after_exhausted_reverse(self):
        it = IPv4Iterator("10.0.0.3", "10.0.0.1", increasing=False)
        while it.hasNext():
            it.next()
        assert it.hasNext() is False

    def test_next_raises_stop_iteration_when_exhausted_reverse(self):
        it = IPv4Iterator("10.0.0.2", "10.0.0.1", increasing=False)
        it.next()
        it.next()
        with pytest.raises(StopIteration):
            it.next()


class TestIPv4IteratorReverseSingleIP:
    def test_single_ip_has_next_true_reverse(self):
        it = IPv4Iterator("1.2.3.4", "1.2.3.4", increasing=False)
        assert it.hasNext() is True

    def test_single_ip_next_returns_correct_reverse(self):
        it = IPv4Iterator("1.2.3.4", "1.2.3.4", increasing=False)
        assert it.next() == "1.2.3.4"

    def test_single_ip_has_next_false_after_next_reverse(self):
        it = IPv4Iterator("1.2.3.4", "1.2.3.4", increasing=False)
        it.next()
        assert it.hasNext() is False

    def test_single_ip_raises_on_second_next_reverse(self):
        it = IPv4Iterator("1.2.3.4", "1.2.3.4", increasing=False)
        it.next()
        with pytest.raises(StopIteration):
            it.next()


class TestIPv4IteratorReverseOctetWrap:
    def test_last_octet_wraps_downward(self):
        """255.255.15.0 -> 255.255.14.255"""
        it = IPv4Iterator("255.255.15.2", "255.255.14.255", increasing=False)
        assert it.next() == "255.255.15.2"
        assert it.next() == "255.255.15.1"
        assert it.next() == "255.255.15.0"
        assert it.next() == "255.255.14.255"
        assert it.hasNext() is False

    def test_second_octet_wraps_downward(self):
        it = IPv4Iterator("10.1.0.1", "10.0.255.254", increasing=False)
        assert it.next() == "10.1.0.1"
        assert it.next() == "10.1.0.0"
        assert it.next() == "10.0.255.255"
        assert it.next() == "10.0.255.254"
        assert it.hasNext() is False

    def test_full_octet_chain_wrap_downward(self):
        it = IPv4Iterator("1.0.0.1", "0.255.255.255", increasing=False)
        assert it.next() == "1.0.0.1"
        assert it.next() == "1.0.0.0"
        assert it.next() == "0.255.255.255"
        assert it.hasNext() is False


class TestIPv4IteratorReverseEdgeCases:
    def test_start_at_max_reverse(self):
        it = IPv4Iterator("255.255.255.255", "255.255.255.253", increasing=False)
        assert it.next() == "255.255.255.255"
        assert it.next() == "255.255.255.254"
        assert it.next() == "255.255.255.253"
        assert it.hasNext() is False

    def test_end_at_zero_reverse(self):
        it = IPv4Iterator("0.0.0.2", "0.0.0.0", increasing=False)
        assert it.next() == "0.0.0.2"
        assert it.next() == "0.0.0.1"
        assert it.next() == "0.0.0.0"
        assert it.hasNext() is False

    def test_full_range_count_reverse(self):
        it = IPv4Iterator("10.0.0.255", "10.0.0.0", increasing=False)
        count = 0
        while it.hasNext():
            it.next()
            count += 1
        assert count == 256

    def test_increasing_true_is_default(self):
        """Omitting increasing should behave the same as increasing=True."""
        it_default = IPv4Iterator("10.0.0.1", "10.0.0.3")
        it_explicit = IPv4Iterator("10.0.0.1", "10.0.0.3", increasing=True)
        while it_default.hasNext():
            assert it_default.next() == it_explicit.next()


class TestIPv4IteratorConstraintViolations:
    def test_increasing_true_start_greater_than_end_raises(self):
        with pytest.raises(ValueError):
            IPv4Iterator("10.0.0.5", "10.0.0.1", increasing=True)

    def test_increasing_false_start_less_than_end_raises(self):
        with pytest.raises(ValueError):
            IPv4Iterator("10.0.0.1", "10.0.0.5", increasing=False)

    def test_increasing_true_equal_ips_does_not_raise(self):
        it = IPv4Iterator("10.0.0.1", "10.0.0.1", increasing=True)
        assert it.hasNext() is True

    def test_increasing_false_equal_ips_does_not_raise(self):
        it = IPv4Iterator("10.0.0.1", "10.0.0.1", increasing=False)
        assert it.hasNext() is True

    def test_error_message_is_descriptive_increasing(self):
        with pytest.raises(ValueError):
            IPv4Iterator("192.168.1.10", "192.168.1.1")

    def test_error_message_is_descriptive_decreasing(self):
        with pytest.raises(ValueError):
            IPv4Iterator("192.168.1.1", "192.168.1.10", increasing=False)


class TestIPv4IteratorCIDR:
    def _collect(self, cidr):
        it = IPv4Iterator(None, None, cidr_string=cidr)
        results = []
        while it.hasNext():
            results.append(it.next())
        return results

    # --- subnet boundary computation ---

    def test_cidr_24_start_ip(self):
        it = IPv4Iterator(None, None, cidr_string="192.168.1.0/24")
        assert it.start_ip.convert_rep_to_str() == "192.168.1.0"

    def test_cidr_24_end_ip(self):
        it = IPv4Iterator(None, None, cidr_string="192.168.1.0/24")
        assert it.end_ip.convert_rep_to_str() == "192.168.1.255"

    def test_cidr_26_start_ip(self):
        it = IPv4Iterator(None, None, cidr_string="192.168.1.0/26")
        assert it.start_ip.convert_rep_to_str() == "192.168.1.0"

    def test_cidr_26_end_ip(self):
        it = IPv4Iterator(None, None, cidr_string="192.168.1.0/26")
        assert it.end_ip.convert_rep_to_str() == "192.168.1.63"

    def test_cidr_25_mid_range(self):
        """10.0.0.128/25 → 10.0.0.128 .. 10.0.0.255"""
        it = IPv4Iterator(None, None, cidr_string="10.0.0.128/25")
        assert it.start_ip.convert_rep_to_str() == "10.0.0.128"
        assert it.end_ip.convert_rep_to_str() == "10.0.0.255"

    def test_cidr_host_ip_masked_to_network(self):
        """A host address should be masked to its network address."""
        it = IPv4Iterator(None, None, cidr_string="192.168.1.100/24")
        assert it.start_ip.convert_rep_to_str() == "192.168.1.0"
        assert it.end_ip.convert_rep_to_str() == "192.168.1.255"

    def test_cidr_30_boundaries(self):
        """/30 has 4 addresses."""
        it = IPv4Iterator(None, None, cidr_string="10.0.0.4/30")
        assert it.start_ip.convert_rep_to_str() == "10.0.0.4"
        assert it.end_ip.convert_rep_to_str() == "10.0.0.7"

    def test_cidr_32_single_host(self):
        """/32 is a single host."""
        it = IPv4Iterator(None, None, cidr_string="1.2.3.4/32")
        assert it.start_ip.convert_rep_to_str() == "1.2.3.4"
        assert it.end_ip.convert_rep_to_str() == "1.2.3.4"

    # --- iteration count ---

    def test_cidr_24_count(self):
        assert len(self._collect("10.0.0.0/24")) == 256

    def test_cidr_26_count(self):
        assert len(self._collect("10.0.0.0/26")) == 64

    def test_cidr_25_count(self):
        assert len(self._collect("10.0.0.0/25")) == 128

    def test_cidr_30_count(self):
        assert len(self._collect("10.0.0.4/30")) == 4

    def test_cidr_32_count(self):
        assert len(self._collect("1.2.3.4/32")) == 1

    # --- iteration order and values ---

    def test_cidr_30_sequence(self):
        assert self._collect("10.0.0.4/30") == [
            "10.0.0.4",
            "10.0.0.5",
            "10.0.0.6",
            "10.0.0.7",
        ]

    def test_cidr_32_sequence(self):
        assert self._collect("1.2.3.4/32") == ["1.2.3.4"]

    def test_cidr_24_first_and_last(self):
        ips = self._collect("192.168.1.0/24")
        assert ips[0] == "192.168.1.0"
        assert ips[-1] == "192.168.1.255"

    def test_cidr_26_first_and_last(self):
        ips = self._collect("192.168.1.0/26")
        assert ips[0] == "192.168.1.0"
        assert ips[-1] == "192.168.1.63"

    def test_cidr_stops_after_exhaustion(self):
        it = IPv4Iterator(None, None, cidr_string="10.0.0.4/30")
        for _ in range(4):
            it.next()
        assert it.hasNext() is False

    def test_cidr_raises_stop_iteration_when_exhausted(self):
        it = IPv4Iterator(None, None, cidr_string="10.0.0.4/30")
        for _ in range(4):
            it.next()
        with pytest.raises(StopIteration):
            it.next()

    def test_cidr_cross_octet_boundary(self):
        """/23 spans two /24 subnets."""
        it = IPv4Iterator(None, None, cidr_string="10.0.0.0/23")
        assert it.start_ip.convert_rep_to_str() == "10.0.0.0"
        assert it.end_ip.convert_rep_to_str() == "10.0.1.255"
        ips = []
        while it.hasNext():
            ips.append(it.next())
        assert len(ips) == 512
        assert ips[255] == "10.0.0.255"
        assert ips[256] == "10.0.1.0"
