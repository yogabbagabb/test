
from gpucredit import GPUCredit


class TestGpuCredit:

    # def test_credit(self):
    #     gpuCredit = GPUCredit()
    #     gpuCredit.addCredit('microsoft', 10, 10, 30)
    #     assert gpuCredit.getBalance(0) == 0
    #     assert gpuCredit.getBalance(10) == 10
    #     assert gpuCredit.getBalance(40) == 10
    #     assert gpuCredit.getBalance(41) == 0

    # def test_credit_2(self):
    #     gpuCredit = GPUCredit()
    #     gpuCredit.addCredit('amazon', 40, 10, 50)
    #     gpuCredit.useCredit(30, 30)
    #     assert gpuCredit.getBalance(40) == 10
    #     gpuCredit.addCredit('google', 20, 60, 10)
    #     assert gpuCredit.getBalance(60) == 30
    #     assert gpuCredit.getBalance(61) == 20
    #     assert gpuCredit.getBalance(70) == 20
    #     assert gpuCredit.getBalance(71) == 0

    def test_credit_3(self):
        gpuCredit = GPUCredit()
        gpuCredit.addCredit('google', 15, 13, 30)
        gpuCredit.addCredit('amazon', 5, 10, 15)
        gpuCredit.useCredit(15, 10)
        # assert gpuCredit.getBalance(16) == 10
        assert gpuCredit.getBalance(26) == 10


'''
[--50---[----100---]------50----------]
0        5         10                 30

At t=6,

What is the right approach:

For each usage before the query timestamp,
take it and subtract the usage from the earliest expiring possible grant

What is my approach:

Look at all usages before the query timestamp
Furnish these usages from grants, by iterating over the grants in order

The reason this is wrong:

You assume that grants before the query timestamp will be used to fully furnish the total usage. This creates the risk that you make use of a grant when the grant has expired.
'''