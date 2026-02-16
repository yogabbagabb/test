from __future__ import annotations

from dataclasses import astuple, dataclass

max_int = 2**32 - 1


@dataclass(frozen=True, order=True)
class IPv4Address:
    first: int
    second: int
    third: int
    fourth: int

    @classmethod
    def convert_address_to_int(cls, ipv4_address: IPv4Address) -> int:
        first, second, third, fourth = astuple(ipv4_address)
        return first << 24 | second << 16 | third << 8 | fourth

    @classmethod
    def convert_int_to_address(cls, i: int) -> IPv4Address:
        return IPv4Address((i >> 24) & 255, (i >> 16) & 255, (i >> 8) & 255, i & 255)

    @classmethod
    def get_next_address(
        cls, address: IPv4Address, increasing: bool = True
    ) -> IPv4Address | ValueError:
        i: int = cls.convert_address_to_int(address)
        if increasing and i == max_int:
            raise ValueError("Invalid")
        if increasing:
            return cls.convert_int_to_address(i + 1)
        if not increasing and i == 0:
            raise ValueError("Invalid")
        return cls.convert_int_to_address(i - 1)

    @classmethod
    def parse(cls, ip_string: str) -> IPv4Address:
        return IPv4Address(*map(int, ip_string.split(".")))

    @classmethod
    def stringify(cls, ipv4_address: IPv4Address) -> str:
        return ".".join(
            map(
                str,
                astuple(ipv4_address),
            )
        )

    @classmethod
    def convert_int_to_str(cls, i: int) -> str:
        address = cls.convert_int_to_address(i)
        return cls.stringify(address)


class IPv4Iterator:
    def __init__(self, start_ip: str, end_ip: str, increasing: bool = True):
        """Initializes the iterator to start at start_ip and end at end_ip (inclusive)."""
        self.start_ip: IPv4Address = IPv4Address.parse(start_ip)
        self.end_ip: IPv4Address = IPv4Address.parse(end_ip)
        self.current_address: IPv4Address = self.start_ip
        self.increasing = increasing

    def hasNext(self) -> bool:
        """Returns True if there is another IP in the range, else False."""
        return self.current_address is not None

    @classmethod
    def from_cidr(cls, cidr_address: str, increasing: bool = True) -> IPv4Iterator:
        address, mask = cidr_address.split("/")
        mask = int(mask)
        network_bitmask = (2**mask - 1) << (32 - mask)
        host_bitmask = 2 ** (32 - mask) - 1
        ipv4_address = IPv4Address.parse(address)
        ipv4_int = IPv4Address.convert_address_to_int(ipv4_address)
        start_address = ipv4_int & network_bitmask
        end_address = (ipv4_int & network_bitmask) | host_bitmask

        if not increasing:
            start_address, end_address = end_address, start_address

        return IPv4Iterator(
            IPv4Address.convert_int_to_str(start_address),
            IPv4Address.convert_int_to_str(end_address),
            increasing,
        )

    def _past_end(self, addr: IPv4Address) -> bool:
        return (self.increasing and addr > self.end_ip) or (
            not self.increasing and addr < self.end_ip
        )

    def next(self) -> str:
        """Returns the next IP in the range. Raises StopIteration if no more IPs."""
        address_to_return = self.current_address

        if address_to_return is None:
            raise StopIteration

        try:
            next_address = IPv4Address.get_next_address(self.current_address, self.increasing)
        except ValueError as _:
            self.current_address = None
            return IPv4Address.stringify(address_to_return)
        if self._past_end(next_address):
            self.current_address = None
            return IPv4Address.stringify(address_to_return)

        self.current_address = next_address
        return IPv4Address.stringify(address_to_return)
