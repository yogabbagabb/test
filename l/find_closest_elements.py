from bisect import bisect_left
from heapq import heappush, heappop

class Solution:
    def findClosestElements(self, arr: List[int], k: int, x: int) -> List[int]:
        for i, _ in enumerate(arr):
            arr[i] -= x

        idx_to_use = bisect_left(arr, 0)
        if idx_to_use == len(arr):
            idx_to_use -= 1
        
        lower_heap = []
        lower = idx_to_use
        for _ in range(2*k):
            if lower >= 0:
                print(lower)
                heappush(lower_heap, (abs(arr[lower]), arr[lower]))
                lower -= 1
        
        upper_heap = []
        upper = idx_to_use + 1
        for _ in range(2*k):
            if upper < len(arr):
                heappush(upper_heap, (abs(arr[upper]), arr[upper]))
                upper += 1
        
        result = []
        for _ in range(k):
            if lower_heap and upper_heap:
                lower_abs, lower_actual = lower_heap[0]
                upper_abs, upper_actual = upper_heap[0]

                if lower_abs < upper_abs or ((lower_abs == upper_abs) and lower_actual < upper_actual):
                    heappop(lower_heap)
                    result.append(lower_actual)
                else:
                    heappop(upper_heap)
                    result.append(upper_actual)
            elif lower_heap:
                lower_abs, lower_actual = heappop(lower_heap)
                result.append(lower_actual)
            else:
                upper_abs, upper_actual = heappop(upper_heap)
                result.append(upper_actual)
        
        for i, _ in enumerate(result):
            result[i] += x

        return sorted(result)




        