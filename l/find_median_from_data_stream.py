from heapq import heappush, heappush_max, heappushpop, heappushpop_max


class MedianFinder:
    def __init__(self):
        self.lo = []
        self.max = []

    def addNum(self, num: int) -> None:
        lo, maxh = self.lo, self.max

        if len(lo) == len(maxh):
            heappush(lo, heappushpop_max(maxh, num))
        else:
            heappush_max(maxh, heappushpop(lo, num))

    def findMedian(self) -> float:
        lo, maxh = self.lo, self.max
        if len(lo) == len(maxh):
            return (lo[0] + maxh[0]) / 2
        else:
            return lo[0]


# Your MedianFinder object will be instantiated and called as such:
# obj = MedianFinder()
# obj.addNum(num)
# param_2 = obj.findMedian()
