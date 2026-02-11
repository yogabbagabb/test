
'''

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
'''


from collections import defaultdict


class CreditLease:
    def __init__(self, start_timestamp, end_timestamp, credit):
        self.start_timestamp = start_timestamp
        self.end_timestamp = end_timestamp
        self.credit = credit

    def __repr__(self):
        return f"({self.start_timestamp}, {self.end_timestamp}, {self.credit})"

class GPUCredit:
    def __repr__(self) -> str:
        return f"GPUCredit(credit_db={dict(self.credit_db)})"
    def __init__(self):
        self.credit_db : defaultdict[int, list[CreditLease]] = defaultdict(list)

    def addCredit(self, credit_id: str, amount: int, timestamp: int, expiration: int) -> None:
        lease = CreditLease(timestamp, timestamp + expiration, amount)
        for t in range(timestamp, timestamp + expiration + 1):
            self.credit_db[t].append(lease)

    def getBalance(self, timestamp: int) -> int | None: 
        credit_leases: list[CreditLease] = self.credit_db[timestamp]
        total_credits = sum([lease.credit for lease in credit_leases])
        return total_credits

    def useCredit(self, timestamp: int, amount: int) -> None:
        credit_leases: list[CreditLease] = self.credit_db[timestamp]
        credit_leases.sort(key=lambda l: l.end_timestamp)
        for lease in credit_leases:
            if amount == 0:
                return
            else:
                amount_to_subtract = min(amount, lease.credit)
                lease.credit -= amount_to_subtract
                amount -= amount_to_subtract