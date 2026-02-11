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
        relevant_usages = [
            u for u in self.usages if u.timestamp <= timestamp
        ]

        def is_relevant_grant(c: CreditLease) -> bool:
            return c.start_timestamp <= timestamp <= c.end_timestamp or any(
                c.start_timestamp <= u.timestamp <= c.end_timestamp for u in relevant_usages
            )

        relevant_grants = [replace(c) for c in self.credit_leases if is_relevant_grant(c)]
        relevant_grants.sort(key=lambda c: c.end_timestamp)

        for usage in relevant_usages:
            remaining = usage.amount
            for grant in relevant_grants:
                if remaining == 0:
                    break
                if grant.start_timestamp <= usage.timestamp <= grant.end_timestamp:
                    amount_to_subtract = min(remaining, grant.credit)
                    remaining -= amount_to_subtract
                    grant.credit -= amount_to_subtract

        total_credit = sum(
            grant.credit
            for grant in relevant_grants
            if grant.start_timestamp <= timestamp <= grant.end_timestamp
        )

        return None if total_credit == 0 else total_credit

    def useCredit(self, timestamp: int, amount: int) -> None:
        self.usages.append(Usage(timestamp, amount))
        self.usages.sort(key=lambda usage: usage.timestamp)
