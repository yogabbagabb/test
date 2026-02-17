from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Entry:
    idx: int
    k: int


class Solution:
    def subarraySum_firstIndexUsed(
        self, mappings: dict[Entry, int], nums: list[int], idx: int, k: int
    ) -> int:
        """
        return the nubmer of subarrays where the first index is used and
        the subarray contents sum to k
        """
        if Entry(idx, k) in mappings:
            return mappings[Entry(idx, k)]
        if idx == len(nums) - 1:
            if nums[idx] == k:
                mappings[Entry(idx, k)] = 1
            else:
                mappings[Entry(idx, k)] = 0
            return mappings[Entry(idx, k)]

        mappings[Entry(idx, k)] = (1 if nums[idx] == k else 0) + self.subarraySum_firstIndexUsed(
            mappings, nums, idx + 1, k - nums[idx]
        )
        return mappings[Entry(idx, k)]

    def subarraySum(self, nums: list[int], k: int) -> int:

        mappings: dict[Entry, int] = {}

        return sum(
            [
                self.subarraySum_firstIndexUsed(mappings, nums, i, k)
                for i in range(len(nums) - 1, -1, -1)
            ]
        )
