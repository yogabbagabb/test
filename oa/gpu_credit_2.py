from copy import deepcopy
from dataclasses import dataclass
from operator import attrgetter


@dataclass(frozen=False)
class Usage:
    amount: int
    timestamp: int


@dataclass(frozen=False)
class Credit:
    amount: int
    start: int
    end: int


class GPUCredit:
    def __init__(self):
        self.credits = []
        self.usages = []

    def addCredit(self, creditID: str, amount: int, timestamp: int, expiration: int) -> None:
        self.credits.append(Credit(amount, timestamp, timestamp + expiration))

    def getBalance(self, timestamp: int) -> int | None:
        sorted_usages = sorted(deepcopy(self.usages), key=attrgetter('timestamp'))
        sorted_credits = sorted(deepcopy(self.credits), key=attrgetter('end'))

        for u in sorted_usages:
            u_amount = u.amount
            for c in sorted_credits:
                if c.start <= u.timestamp <= c.end:
                    removable_amount = min(c.amount, u_amount)
                    c.amount -= removable_amount
                    u_amount -= removable_amount

        credits_to_sum = [c.amount for c in sorted_credits if c.start <= timestamp <= c.end]
        return sum(credits_to_sum) if credits_to_sum else None

    def useCredit(self, timestamp: int, amount: int) -> None:
        self.usages.append(Usage(amount, timestamp))
