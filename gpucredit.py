"""

addCredit(id, amount, timestamp, expiration)

addCredit('X', 10, 10, 30)
|--------|-----------10---------------|
        t=10                          t=40

addCredit('X', 5, 5, 50)

|--|---5--|-----------15---------------|--------5------|
    5     10                            40             55

addCredit('X', 5, 5, 20)

|--|---1---|----------20--|----15---------------|--------5------|
    5     10             25                      40              55


Keep track of all additions
Keep track of all uses

When get balance is called for a given timestamp,

For all usages that fall


Use(time =10, amount = 50)
Add(t=5, amount = 80, expiry=30)

Case (1)

Uses:
    - Use(t=10, amount=50)

Credits:
    - Credit(amount=80, start=5, end =35):

GetUsage(t=20)
________

Case (2)

Uses:
    - Use(t=10, amount=50)
    - Use(t=15, amount=50)

Credits:
    - Credit(amount=80, start=5, end=35):
    - Credit(amount=100, start=0, end=20):
    - Credit(amount=100, start=10, end=30):

GetUsage(t=20)

What are the credits that border t=20? All of them
What is the subset of uses such that the time of usage falls between at least one credit's range?
"""

from collections import defaultdict
from dataclasses import dataclass, replace


@dataclass
class CreditLease:
    start_timestamp: int
    end_timestamp: int
    credit: int

@dataclass
class Usage:
    timestamp: int
    amount: int


class GPUCredit:
    def __repr__(self) -> str:
        return f"GPUCredit(credit_leases={self.credit_leases},usages={self.usages})"

    def __init__(self):
        self.credit_leases: list[CreditLease] = []
        self.usages: list[Usage] = []

    def addCredit(self, credit_id: str, amount: int, timestamp: int, expiration: int) -> None:
        self.credit_leases.append(CreditLease(timestamp, timestamp + expiration, amount))
        self.credit_leases.sort(key=lambda lease: lease.end_timestamp)

    def getBalance(self, timestamp: int) -> int | None:
        # Usages at or before query time
        relevant_usages = [u for u in self.usages if u.timestamp <= timestamp]

        # Credits to consider: active at query time OR active at any relevant usage time
        # (so replay correctly uses "soonest-expiring first" for each usage)
        usage_timestamps = {u.timestamp for u in relevant_usages}

        def credit_relevant(c):
            if c.start_timestamp <= timestamp <= c.end_timestamp:
                return True
            return any(c.start_timestamp <= t <= c.end_timestamp for t in usage_timestamps)

        relevant_credits = [ replace(c) for c in self.credit_leases
            if credit_relevant(c)
        ]
        relevant_credits.sort(key=lambda c: c.end_timestamp)  # soonest-expiring first

        for usage in relevant_usages:
            remaining = usage.amount
            for credit in relevant_credits:
                if remaining <= 0:
                    break
                if credit.start_timestamp <= usage.timestamp <= credit.end_timestamp:
                    amount_to_subtract = min(credit.credit, remaining)
                    credit.credit -= amount_to_subtract
                    remaining -= amount_to_subtract

        total_credit = sum(
            c.credit for c in relevant_credits
            if c.start_timestamp <= timestamp <= c.end_timestamp
        )
        return None if total_credit <= 0 else total_credit

    def useCredit(self, timestamp: int, amount: int) -> None:
        self.usages.append(Usage(timestamp, amount))
        self.usages.sort(key=lambda usage: usage.timestamp)

