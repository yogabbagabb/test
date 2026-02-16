from __future__ import annotations

from dataclasses import dataclass

max_sub_address = 255
max_int = 2**32 - 1


@dataclass(frozen=True)
class IPv4Address:

    first: int
    second: int
    third: int
    fourth: int

    @classmethod
    def convert_address_to_int(cls, ipv4_address: IPv4Address) -> int:
        first, second, third, fourth = (
            ipv4_address.first,
            ipv4_address.second,
            ipv4_address.third,
            ipv4_address.fourth,
        )
        return first << 24 | second << 16 | third << 8 | fourth

    @classmethod
    def convert_int_to_address(cls, i: int) -> IPv4Address:
        return IPv4Address((i >> 24) & 255, (i >> 16) & 255, (i >> 8) & 255, i & 255)

    @classmethod
    def get_next_address(
        cls, address: IPv4Address, increasing: bool = True
    ) -> IPv4Address | ValueError:
        i: int = cls.convert_address_to_int(address)
        if increasing and i == max_sub_address:
            raise ValueError("Invalid")
        if increasing:
            return cls.convert_int_to_address(i + 1)
        if not increasing and i == 0:
            raise ValueError("Invalid")
        return cls.convert_int_to_address(i - 1)

    def __eq__(self, other):
        if not isinstance(other, IPv4Address):
            return NotImplemented
        return (self.first, self.second, self.third, self.fourth) == (
            other.first,
            other.second,
            other.third,
            other.fourth,
        )

    def __lt__(self, other):
        if not isinstance(other, IPv4Address):
            return NotImplemented
        return (self.first, self.second, self.third, self.fourth) < (
            other.first,
            other.second,
            other.third,
            other.fourth,
        )

    @classmethod
    def parse(cls, ip_string: str) -> IPv4Address:
        components = ip_string.split(".")
        return IPv4Address(*[int(c) for c in components])

    @classmethod
    def stringify(cls, ipv4_address: IPv4Address) -> str:
        return ".".join(
            [
                str(i)
                for i in (
                    ipv4_address.first,
                    ipv4_address.second,
                    ipv4_address.third,
                    ipv4_address.fourth,
                )
            ]
        )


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
        if (self.increasing and next_address > self.end_ip) or (
            not self.increasing and next_address < self.end_ip
        ):
            self.current_address = None
            return IPv4Address.stringify(address_to_return)

        self.current_address = next_address
        return IPv4Address.stringify(address_to_return)
