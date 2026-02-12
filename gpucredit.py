from bisect import insort
from dataclasses import dataclass, replace
from operator import attrgetter


@dataclass
class Credit:
    start_timestamp: int
    end_timestamp: int
    amount: int


@dataclass
class Usage:
    timestamp: int
    amount: int


class GPUCredit:
    def __init__(self):
        self.credits: list[Credit] = []
        self.usages: list[Usage] = []

    def addCredit(self, creditID: str, amount: int, timestamp: int, expiration: int) -> None:
        insort(
            self.credits,
            Credit(timestamp, timestamp + expiration, amount),
            key=attrgetter("end_timestamp"),
        )

    def useCredit(self, timestamp: int, amount: int) -> None:
        insort(self.usages, Usage(timestamp, amount), key=attrgetter("timestamp"))

    def getBalance(self, timestamp: int) -> int | None:
        relevant_usages = [u for u in self.usages if u.timestamp <= timestamp]
        relevant_timestamps = {u.timestamp for u in self.usages if u.timestamp <= timestamp}

        def credit_is_relevant(c: Credit) -> bool:
            return c.start_timestamp <= timestamp <= c.end_timestamp or any(
                c.start_timestamp <= t <= c.end_timestamp for t in relevant_timestamps
            )

        relevant_credits = sorted(
            [replace(c) for c in self.credits if credit_is_relevant(c)],
            key=attrgetter("end_timestamp"),
        )

        for u in relevant_usages:
            remaining = u.amount
            for c in relevant_credits:
                if remaining == 0:
                    break
                if c.start_timestamp <= u.timestamp <= c.end_timestamp:
                    amount_to_subtract = min(remaining, c.amount)
                    c.amount -= amount_to_subtract
                    remaining -= amount_to_subtract

        available = sum(
            [c.amount for c in relevant_credits if c.start_timestamp <= timestamp <= c.end_timestamp]
        )
        return None if available == 0 else available
