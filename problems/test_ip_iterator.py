"""
Tests for IPv4Iterator — iterates through IPv4 range inclusive of start and end.

Part 1: first next() returns start_ip; subsequent next() return successive IPs;
hasNext() reflects whether another IP is available; next() raises StopIteration when exhausted.
"""

import pytest

from problems.ip_iterator import IPv4Address, IPv4Iterator


class TestIPv4Address:
    """IPv4Address parse, stringify, and get_next_address."""

    def test_parse_valid_ip(self) -> None:
        """Parse '1.2.3.4' into IPv4Address(1, 2, 3, 4)."""
        addr = IPv4Address.parse("1.2.3.4")
        assert addr.first == 1 and addr.second == 2 and addr.third == 3 and addr.fourth == 4

    def test_stringify_returns_dot_separated_string(self) -> None:
        """stringify(addr) returns 'a.b.c.d' string."""
        addr = IPv4Address(1, 2, 3, 4)
        result = IPv4Address.stringify(addr)
        assert result == "1.2.3.4"

    def test_get_next_increments_fourth(self) -> None:
        """get_next_address(1.2.3.4) -> 1.2.3.5."""
        addr = IPv4Address(1, 2, 3, 4)
        next_addr = IPv4Address.get_next_address(addr)
        assert (next_addr.first, next_addr.second, next_addr.third, next_addr.fourth) == (1, 2, 3, 5)

    def test_get_next_carries_to_third(self) -> None:
        """255.255.14.255 -> 255.255.15.0."""
        addr = IPv4Address(255, 255, 14, 255)
        next_addr = IPv4Address.get_next_address(addr)
        assert (next_addr.first, next_addr.second, next_addr.third, next_addr.fourth) == (
            255,
            255,
            15,
            0,
        )


class TestIPv4IteratorPart1:
    """Part 1: first next() returns start_ip; hasNext/next semantics; StopIteration when exhausted."""

    def test_first_next_returns_start_ip(self) -> None:
        """First call to next() must return start_ip (as string)."""
        ipv4 = IPv4Iterator("255.255.14.255", "255.255.15.2")
        first = ipv4.next()
        assert first == "255.255.14.255"
        assert isinstance(first, str)

    def test_example_sequence(self) -> None:
        """Example: 255.255.14.255 -> 255.255.15.0 -> 255.255.15.1 -> 255.255.15.2 then exhausted."""
        ipv4 = IPv4Iterator("255.255.14.255", "255.255.15.2")
        assert ipv4.hasNext() is True
        assert ipv4.next() == "255.255.14.255"
        assert ipv4.next() == "255.255.15.0"
        assert ipv4.next() == "255.255.15.1"
        assert ipv4.next() == "255.255.15.2"
        assert ipv4.hasNext() is False
        with pytest.raises(StopIteration):
            ipv4.next()

    def test_hasNext_true_before_first_next(self) -> None:
        """hasNext() is True before any next() call."""
        ipv4 = IPv4Iterator("1.2.3.4", "1.2.3.5")
        assert ipv4.hasNext() is True

    def test_single_ip_range(self) -> None:
        """Range of one IP: one next() returns it, then hasNext False and next() raises."""
        ipv4 = IPv4Iterator("10.0.0.1", "10.0.0.1")
        assert ipv4.hasNext() is True
        assert ipv4.next() == "10.0.0.1"
        assert ipv4.hasNext() is False
        with pytest.raises(StopIteration):
            ipv4.next()

    def test_next_returns_string(self) -> None:
        """next() must return a string (e.g. 'a.b.c.d'), not an IPv4Address."""
        ipv4 = IPv4Iterator("0.0.0.0", "0.0.0.1")
        result = ipv4.next()
        assert result == "0.0.0.0"
        assert isinstance(result, str)


class TestIPv4IteratorPart2Reverse:
    """Part 2: increasing=False iterates from start_ip down to end_ip (inclusive)."""

    def test_reverse_first_next_returns_start_ip(self) -> None:
        """First next() in reverse mode returns start_ip (the higher address)."""
        ipv4 = IPv4Iterator("255.255.15.2", "255.255.14.255", increasing=False)
        first = ipv4.next()
        assert first == "255.255.15.2"

    def test_reverse_sequence(self) -> None:
        """Reverse: 255.255.15.2 -> 255.255.15.1 -> 255.255.15.0 -> 255.255.14.255 then exhausted."""
        ipv4 = IPv4Iterator("255.255.15.2", "255.255.14.255", increasing=False)
        assert ipv4.hasNext() is True
        assert ipv4.next() == "255.255.15.2"
        assert ipv4.next() == "255.255.15.1"
        assert ipv4.next() == "255.255.15.0"
        assert ipv4.next() == "255.255.14.255"
        assert ipv4.hasNext() is False
        with pytest.raises(StopIteration):
            ipv4.next()

    def test_reverse_single_ip_range(self) -> None:
        """Reverse range of one IP: one next() returns it, then exhausted."""
        ipv4 = IPv4Iterator("10.0.0.1", "10.0.0.1", increasing=False)
        assert ipv4.hasNext() is True
        assert ipv4.next() == "10.0.0.1"
        assert ipv4.hasNext() is False
        with pytest.raises(StopIteration):
            ipv4.next()

    def test_reverse_hasNext_true_before_first_next(self) -> None:
        """hasNext() is True before any next() in reverse mode."""
        ipv4 = IPv4Iterator("1.2.3.5", "1.2.3.4", increasing=False)
        assert ipv4.hasNext() is True


class TestIPv4IteratorPart2ConstructorValidation:
    """Part 2: constructor raises ValueError when constraints are violated."""


    def test_increasing_true_start_eq_end_ok(self) -> None:
        """increasing=True with start_ip == end_ip is valid (single IP range)."""
        ipv4 = IPv4Iterator("10.0.0.1", "10.0.0.1", increasing=True)
        assert ipv4.next() == "10.0.0.1"
        assert ipv4.hasNext() is False

    def test_increasing_false_start_eq_end_ok(self) -> None:
        """increasing=False with start_ip == end_ip is valid (single IP range)."""
        ipv4 = IPv4Iterator("10.0.0.1", "10.0.0.1", increasing=False)
        assert ipv4.next() == "10.0.0.1"
        assert ipv4.hasNext() is False
