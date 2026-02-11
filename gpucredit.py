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


class CreditLease:
    def __init__(self, start_timestamp, end_timestamp, credit):
        self.start_timestamp = start_timestamp
        self.end_timestamp = end_timestamp
        self.credit = credit

    def __repr__(self):
        return f"({self.start_timestamp}, {self.end_timestamp}, {self.credit})"


class Usage:
    def __init__(self, timestamp, amount):
        self.timestamp = timestamp
        self.amount = amount

    def __repr__(self):
        return f"(t={self.timestamp}, amount={self.amount})"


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
        # Get those credits that sandwich the timestamp
        """
        [----C=40----[------C=30--------[-------C=90----t'-----]----------]-----------]
        """
        relevant_credits = [
            CreditLease(credit.start_timestamp, credit.end_timestamp, credit.credit)
            for credit in self.credit_leases
            if credit.start_timestamp <= timestamp <= credit.end_timestamp
        ]
        # Get all usages that fall in between any available timestamp
        """
        [----C=40----[--u_1----C=30----u_2----[----u_3---C=90----t'-----]----------]----u_4-------]
        """
        relevant_usages = [
            usage
            for usage in self.usages
            if usage.timestamp <= timestamp
            and any(
                credit.start_timestamp <= usage.timestamp <= credit.end_timestamp
                for credit in relevant_credits
            )
        ]

        total_usage = sum([usage.amount for usage in relevant_usages])
        for usage in relevant_usages:
            for credit in relevant_credits:
                if credit.start_timestamp <= usage.timestamp <= credit.end_timestamp:
                    amount_to_subtract = min(credit.credit, total_usage)
                    credit.credit -= amount_to_subtract
                    total_usage -= amount_to_subtract

        total_credit = sum([credit.credit for credit in relevant_credits])
        return None if total_credit <= 0 else total_credit

    def useCredit(self, timestamp: int, amount: int) -> None:
        self.usages.append(Usage(timestamp, amount))
        self.usages.sort(key=lambda usage: usage.timestamp)

